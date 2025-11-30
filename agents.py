from core.llm_client import LLM
from core.tools import TravelTools
import json


class BaseAgent:
    def __init__(self, name): self.name = name

    def log(self, t): print(f"[{self.name}] {t}")


class ActionAgent(BaseAgent):
    def __init__(self):
        super().__init__("🤖 Action-Bot")
        self.tools = TravelTools()

    def process(self, request):
        self.log(f"Denke nach über: {request}")

        # SYSTEM PROMPT UPDATE
        system_prompt = """
                Du bist ein autonomer Reise-Agent mit Zugriff auf eine Live-Datenbank.

                TOOLS:
                1. check(city) -> Prüft Verfügbarkeit. 
                   WICHTIG: Wenn der User fragt "Welche Flüge gibt es?" oder "Was ist verfügbar?", rufe check("all") auf!
                2. book(city, persons) -> Bucht Flug und reduziert Sitzplätze.
                3. weather(city) -> Prüft Wetter.

                REGELN:
                - Antworte NUR im JSON Format: {"tool": "name", "args": [arg1, arg2]}
                - Bei 'check("all")' ist das Argument der String "all".
                """

        # LLM Fragen (Code bleibt gleich...)
        response_text = LLM.generate(request, system_prompt)

        try:
            # ... JSON Parsing (bleibt gleich) ...
            clean_json = response_text.replace("```json", "").replace("```", "").strip()
            command = json.loads(clean_json)

            tool = command.get("tool")
            args = command.get("args")  # Achtung: args kann String oder Liste sein

            self.log(f"🛠️ WERKZEUG-EINSATZ: {tool} mit {args}")

            # ECHTE LOGIK
            if tool == "weather":
                city = args[0] if isinstance(args, list) else args
                result = self.tools.get_real_weather(city)
                return f"📡 {result}"

            if tool == "check":
                # Nimm das erste Element, falls es eine Liste ist
                city = args[0] if isinstance(args, list) else args
                result = self.tools.check_availability(city)
                return f"System-Check: {result}"

            elif tool == "calc":
                # Hier brauchen wir 2 Argumente
                if isinstance(args, list) and len(args) >= 2:
                    res = self.tools.calculate_price(args[0], args[1])
                    return f"Berechneter Gesamtpreis: {res}€"
                return "Fehler: Fehlende Zahlen für Berechnung."

            elif tool == "book":
                if isinstance(args, list) and len(args) >= 2:
                    res = self.tools.book_flight(args[0], args[1])
                    return f"✈️ {res}"
                return "Fehler: Fehlende Daten für Buchung."

            elif tool == "chat":
                # Chat-Antwort ist oft ein String oder eine Liste mit einem String
                text = args[0] if isinstance(args, list) else args
                return f"💬 {text}"

            else:
                return "Fehler: Unbekanntes Tool."

        except Exception as e:
            self.log(f"Parsing Fehler: {e}")
            # Gib den Raw-Text aus, damit wir debuggen können
            return f"Fehler im Gedankenprozess. Raw: {response_text}"


# --- DER MANAGER (Router) ---
class ManagerAgent(BaseAgent):
    def __init__(self):
        self.name = "👔 Manager"
        self.worker = ActionAgent()

    def route_request(self, msg):
        return {
            "agent": self.worker.name,
            "response": self.worker.process(msg),
            "type": "booking"
        }


# Globale Instanz
system = ManagerAgent()