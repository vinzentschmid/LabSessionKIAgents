import json
import os
import requests
import random

DB_PATH = "data/flights.json"


class TravelTools:

    @staticmethod
    def _load_db():
        if not os.path.exists(DB_PATH): return {}
        with open(DB_PATH, 'r') as f: return json.load(f)

    @staticmethod
    def _save_db(data):
        with open(DB_PATH, 'w') as f: json.dump(data, f, indent=2)

    @staticmethod
    def check_availability(city: str = "all") -> str:
        db = TravelTools._load_db()
        if not city or city == "all" or "verfügbar" in str(city).lower():
            report = "✈️ VERFÜGBARE FLÜGE:\n"
            found = False
            for name, data in db.items():
                if data['seats'] > 0:
                    report += f"- {name.title()}: {data['seats']} Plätze ({data['price']}€)\n"
                    found = True
            return report if found else "Alles ausgebucht!"

        city_key = str(city).lower()
        if city_key in db:
            flight = db[city_key]
            return f"✅ {city}: {flight['seats']} Plätze frei (Preis: {flight['price']}€)."
        return f"Zu '{city}' habe ich keine Flüge."

    @staticmethod
    def book_flight(city: str, persons: int) -> str:
        try:
            p = int(persons)
            c = str(city).lower()
            db = TravelTools._load_db()

            if c not in db: return "Fehler: Flug existiert nicht."
            if db[c]['seats'] < p: return f"⚠️ Zu wenig Plätze! Nur noch {db[c]['seats']} da."

            # Buchen (Bestand senken)
            db[c]['seats'] -= p
            TravelTools._save_db(db)

            tid = random.randint(10000, 99999)
            return f"🎉 GEBUCHT! {p} Tickets nach {c.title()}. ID: #{tid}"
        except:
            return "Fehler bei Buchung."

    @staticmethod
    def get_real_weather(city: str) -> str:
        try:
            url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=de&format=json"
            res = requests.get(url).json()
            if not res.get("results"): return "Ort nicht gefunden."
            lat = res["results"][0]["latitude"]
            lon = res["results"][0]["longitude"]
            w_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            w_res = requests.get(w_url).json()
            return f"Wetter in {city}: {w_res['current_weather']['temperature']}°C"
        except:
            return "Wetter-Dienst nicht erreichbar."

    # ---------------------------------------------------------
    # TODO (Challenge): Implementiere hier 'cancel_flight(city, persons)'
    # 1. Lade DB
    # 2. Erhöhe die 'seats' um 'persons'
    # 3. Speichere DB
    # ---------------------------------------------------------

    # ---------------------------------------------------------
    # TODO (Challenge): Implementiere 'get_flight_quote' (Human-in-the-Loop)
    # Diese Funktion soll NUR den Preis berechnen und zurückgeben, aber NICHTS buchen.
    # ---------------------------------------------------------

    # 1. Lade DB
    # 2. Prüfe ob Stadt existiert
    # 3. Berechne: total = flight['price'] * persons
    # 4. Return: "Angebot: ... Euro. Bestätigen Sie mit Ja."
    # return "TODO: Implementiere die Preisanfrage!"