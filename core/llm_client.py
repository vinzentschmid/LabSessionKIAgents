import requests
import time

# API KEY HIER REIN
API_KEY = "AIzaSyAXgkA2MNgj-IyTZjo_WeEu664YUOKuVN0"


class LLM:
    @staticmethod
    def generate(prompt: str, system_context: str = "") -> str:
        # Fallback / Simulation, wenn Key fehlt
        if "DEIN_API" in API_KEY:
            return f"[SIMULATION] Ich würde basierend auf '{system_context}' antworten: {prompt}"

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

        # PROMPT ENGINEERING: Wir bauen einen strukturierten Prompt
        full_prompt = f"SYSTEM ROLE: {system_context}\nUSER REQUEST: {prompt}"

        payload = {"contents": [{"parts": [{"text": full_prompt}]}]}

        try:
            res = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=10)
            if res.status_code == 200:
                return res.json()['candidates'][0]['content']['parts'][0]['text']
        except:
            pass

        return "[FALLBACK] Verbindung zu Google AI fehlgeschlagen."