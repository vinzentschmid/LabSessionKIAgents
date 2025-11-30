from core.llm_client import LLM
from core.tools import TravelTools
import json


class BaseAgent:
    def __init__(self, name): self.name = name

    def log(self, t): print(f"[{self.name}] {t}")


# --- AGENT 1: SALES AGENT (Darf sofort buchen) ---
class SalesAgent(BaseAgent):
    def __init__(self):
        super().__init__("💰 Sales-Bot")
        self.tools = TravelTools()

    def process(self, request):
        self.log(f"Bearbeite Verkaufsanfrage: {request}")

        # Hier ist kein Quote mehr nötig. Er darf direkt buchen.
        system_prompt = """
        Du bist der Sales-Agent. Dein Ziel ist es, Reisen zu verkaufen.

        TOOLS:
        1. check(city) -> Prüft Preise und Verfügbarkeit.
        2. book(city, persons) -> Bucht Tickets (Nutze dies, wenn der User buchen will).

        REGELN:
        - Antworte NUR im JSON: {"tool": "name", "args": [arg1, arg2]}
        - Wenn keine Aktion: {"tool": "chat", "args": "Antwort"}
        """

        return self._execute_tool(request, system_prompt)

    def _execute_tool(self, request, prompt):
        resp = LLM.generate(request, prompt)
        try:
            clean = resp.replace("```json", "").replace("```", "").strip()
            cmd = json.loads(clean)
            tool = cmd.get("tool")
            args = cmd.get("args")

            if tool == "check":
                arg = args[0] if isinstance(args, list) else args
                return self.tools.check_availability(arg)
            elif tool == "book":
                # args ist [city, persons]
                return self.tools.book_flight(args[0], args[1])
            elif tool == "chat":
                return str(args)
            return "Fehler: Unbekanntes Tool."
        except:
            return f"Fehler im Sales-Prozess. Raw: {resp}"


# --- AGENT 2: SUPPORT AGENT (Hier fehlen die Features!) ---
class SupportAgent(BaseAgent):
    def __init__(self):
        super().__init__("🆘 Support-Bot")
        self.tools = TravelTools()

    def process(self, request):
        self.log(f"Bearbeite Supportfall: {request}")

        system_prompt = """
        Du bist der Kundensupport. Du hilfst bei Wetterinfos.

        TOOLS:
        1. weather(city) -> Prüft das Wetter am Zielort.

        # TODO (Challenge): Füge hier das 'cancel' Tool zur Liste hinzu!
        # Sag dem LLM, wann es 'cancel' benutzen soll (bei 'stornieren', 'rückgängig').

        REGELN:
        - Antworte NUR im JSON: {"tool": "name", "args": [arg1, arg2]}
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

            # TODO (Challenge): Fange hier 'tool == cancel' ab
            # und rufe self.tools.cancel_flight(...) auf.

            return "Das kann ich als Support leider nicht tun (Tool fehlt)."
        except:
            return f"Fehler im Support-Prozess. Raw: {resp}"


# --- MANAGER ---
class ManagerAgent(BaseAgent):
    def __init__(self):
        self.name = "👔 Manager"
        self.sales = SalesAgent()
        self.support = SupportAgent()

    def route_request(self, msg):
        # Few-Shot Prompting für stabiles Routing
        routing_prompt = """
        ROUTER: Entscheide zwischen SALES und SUPPORT.

        Beispiele:
        "Buche Berlin" -> SALES
        "Was kostet Paris?" -> SALES
        "Wetter in Rom?" -> SUPPORT
        "Storniere Flug" -> SUPPORT
        "Hilfe, Fehler gemacht" -> SUPPORT

        Nachricht: "{input}"
        Antworte NUR: SALES oder SUPPORT.
        """

        final_prompt = routing_prompt.replace("{input}", msg)
        decision = LLM.generate(msg, final_prompt).strip().upper()
        self.log(f"Entscheidung: {decision}")

        if "SUPPORT" in decision:
            return {"agent": self.support.name, "response": self.support.process(msg), "type": "expert"}
        else:
            return {"agent": self.sales.name, "response": self.sales.process(msg), "type": "booking"}


system = ManagerAgent()