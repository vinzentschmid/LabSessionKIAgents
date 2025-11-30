from core.llm_client import LLM
from core.tools import TravelTools
import json


class BaseAgent:
    def __init__(self, name): self.name = name

    def log(self, t): print(f"[{self.name}] {t}")


# --- AGENT 1: SALES AGENT (MIT GEDÄCHTNIS) ---
class SalesAgent(BaseAgent):
    def __init__(self):
        super().__init__("💰 Sales-Bot")
        self.tools = TravelTools()
        # DAS KURZZEIT-GEDÄCHTNIS
        self.last_proposal = None

    def process(self, request):
        self.log(f"Bearbeite Verkaufsanfrage: {request}")

        # MEMORY INJECTION:
        # Wenn der User "ja" sagt UND wir ein Angebot im Kopf haben,
        # tun wir so, als hätte der User den vollen Satz gesagt.
        if self.last_proposal and any(w in request.lower() for w in ["ja", "ok", "mach", "bestätige"]):
            city, persons = self.last_proposal
            # Wir schreiben den User-Input im Hintergrund um!
            request = f"User sagt JA zum Angebot: Buche {city} für {persons} Personen."
            self.log(f"🧠 Memory Recall: {request}")

        system_prompt = """
        Du bist ein vorsichtiger Sales-Agent.

        TOOLS:
        1. check(city) -> Prüft Verfügbarkeit.
        2. quote(city, persons) -> Erstellt Preisangebot (Safe Tool).
        3. book(city, persons) -> Bucht Tickets (Dangerous Tool).

        SICHERHEITS-REGELN:
        - Wenn der User "buchen" will, benutze NIEMALS sofort 'book'.
        - Benutze IMMER erst 'quote', um dem User den Preis zu zeigen.
        - Benutze 'book' NUR, wenn der User explizit "Ja" NACH dem Angebot sagt.

        FORMAT: {"tool": "name", "args": [arg1, arg2]}
        """

        return self._execute_tool(request, system_prompt)

    def _execute_tool(self, request, prompt):
        resp = LLM.generate(request, prompt)

        # ERROR HANDLING (Gegen den Crash, wenn er Text statt JSON sendet)
        if resp.startswith("[FALLBACK]") or resp.startswith("[FEHLER]"):
            return f"⚠️ System-Fehler: {resp}"

        try:
            clean = resp.replace("```json", "").replace("```", "").strip()
            # Finde JSON Start/Ende falls Text dabei ist
            s = clean.find("{")
            e = clean.rfind("}") + 1
            if s != -1 and e != -1: clean = clean[s:e]

            cmd = json.loads(clean)
            tool = cmd.get("tool")
            args = cmd.get("args")

            if tool == "check":
                arg = args[0] if isinstance(args, list) else args
                return self.tools.check_availability(arg)

            elif tool == "quote":
                # WICHTIG: Hier speichern wir das Angebot im Gedächtnis!
                if isinstance(args, list) and len(args) >= 2:
                    self.last_proposal = args  # [Stadt, Anzahl] merken
                    return self.tools.get_flight_quote(args[0], args[1])
                return "Fehler: Daten fehlen."

            elif tool == "book":
                if isinstance(args, list) and len(args) >= 2:
                    # Nach Buchung Gedächtnis löschen
                    self.last_proposal = None
                    return self.tools.book_flight(args[0], args[1])
                return "Fehler: Daten fehlen."

            elif tool == "chat":
                return str(args)
            return "Fehler: Unbekanntes Tool."

        except json.JSONDecodeError:
            # Fallback, falls die KI doch mal plappert
            return f"💬 {resp}"
        except Exception as e:
            return f"Fehler im Prozess: {e}"


# --- AGENT 2: SUPPORT AGENT (MIT STORNO) ---
class SupportAgent(BaseAgent):
    def __init__(self):
        super().__init__("🆘 Support-Bot")
        self.tools = TravelTools()

    def process(self, request):
        self.log(f"Bearbeite Supportfall: {request}")

        system_prompt = """
        Du bist der Kundensupport.
        TOOLS:
        1. weather(city) -> Wetter.
        2. cancel(city, persons) -> Stornieren / Rückgängig machen.
        FORMAT: {"tool": "name", "args": [arg1, arg2]}
        """

        resp = LLM.generate(request, system_prompt)
        try:
            clean = resp.replace("```json", "").replace("```", "").strip()
            cmd = json.loads(clean)
            tool = cmd.get("tool")
            args = cmd.get("args")

            if tool == "weather":
                arg = args[0] if isinstance(args, list) else args
                return self.tools.get_real_weather(arg)

            elif tool == "cancel":
                if isinstance(args, list) and len(args) >= 2:
                    return self.tools.cancel_flight(args[0], args[1])
                return "Fehler: Für Storno brauche ich Stadt und Anzahl."

            return "Support kann das nicht."
        except:
            return f"Fehler. Raw: {resp}"


# --- MANAGER (MIT ROBUSTEM ROUTING) ---
class ManagerAgent(BaseAgent):
    def __init__(self):
        self.name = "👔 Manager"
        self.sales = SalesAgent()
        self.support = SupportAgent()

    def route_request(self, msg):
        self.log(f"Analysiere: {msg}")

        routing_prompt = """
        Entscheide: SALES oder SUPPORT.
        - SALES: Buchen, Preise, Verfügbarkeit, Angebote.
        - SUPPORT: Wetter, Stornieren, Probleme, Rückerstattung.
        Antworte NUR mit dem Wort.
        """

        full_prompt = routing_prompt + f'\n"Wetter in Rom?" -> SUPPORT\n"Buche Berlin" -> SALES\n"Storniere Flug" -> SUPPORT\n"{msg}" ->'

        decision = LLM.generate(msg, full_prompt).strip().upper()
        self.log(f"Entscheidung: {decision}")

        if "SUPPORT" in decision:
            return {"agent": self.support.name, "response": self.support.process(msg), "type": "expert"}
        else:
            return {"agent": self.sales.name, "response": self.sales.process(msg), "type": "booking"}


system = ManagerAgent()