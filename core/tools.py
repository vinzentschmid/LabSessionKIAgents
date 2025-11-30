import json
import os
import requests
import random

DB_PATH = "data/flights.json"


class TravelTools:

    # --- HELPER: DATENBANK MANAGEMENT ---
    @staticmethod
    def _load_db():
        if not os.path.exists(DB_PATH): return {}
        with open(DB_PATH, 'r') as f: return json.load(f)

    @staticmethod
    def _save_db(data):
        with open(DB_PATH, 'w') as f: json.dump(data, f, indent=2)

    # --- DIE BUSINESS LOGIC TOOLS ---

    @staticmethod
    def check_availability(city: str = "all") -> str:
        """Prüft Verfügbarkeit (Read-Only)."""
        db = TravelTools._load_db()

        # Fall: User fragt allgemein
        if not city or city == "all" or "verfügbar" in str(city).lower():
            report = "✈️ VERFÜGBARE FLÜGE:\n"
            found = False
            for name, data in db.items():
                if data['seats'] > 0:
                    report += f"- {name.title()}: {data['seats']} Plätze ({data['price']}€)\n"
                    found = True
            return report if found else "Alles ausgebucht!"

        # Fall: Spezifische Stadt
        c = str(city).lower()
        if c in db:
            flight = db[c]
            if flight['seats'] > 0:
                return f"✅ {city}: {flight['seats']} Plätze frei ({flight['price']}€)."
            else:
                return f"❌ {city} ist leider ausgebucht."
        return f"Zu '{city}' habe ich keine Flüge."

    @staticmethod
    def get_flight_quote(city: str, persons: int) -> str:
        """
        SAFE TOOL: Prüft nur Preis und Verfügbarkeit (Keine Buchung!).
        Wird für Human-in-the-Loop genutzt.
        """
        try:
            p = int(persons)
            c = str(city).lower()
            db = TravelTools._load_db()

            if c not in db: return f"Fehler: Wir fliegen nicht nach {city}."
            if db[c]['seats'] < p: return f"Fehler: Nicht genug Plätze für {city}."

            total = p * db[c]['price']
            return f"📋 ANGEBOT: Flug nach {c.title()} für {p} Personen kostet gesamt {total}€. Möchten Sie das verbindlich buchen?"
        except:
            return "Fehler bei der Preisanfrage."

    @staticmethod
    def book_flight(city: str, persons: int) -> str:
        """
        DANGEROUS TOOL: Führt Buchung durch und verändert DB (Write).
        """
        try:
            p = int(persons)
            c = str(city).lower()
            db = TravelTools._load_db()

            if c not in db: return "Fehler: Flug existiert nicht."
            if db[c]['seats'] < p: return "Fehler: Nicht genug Plätze."

            # DB Update: Bestand senken
            db[c]['seats'] -= p
            TravelTools._save_db(db)

            tid = random.randint(10000, 99999)
            return f"🎉 GEBUCHT! {p} Tickets nach {c.title()}. ID: #{tid}"
        except:
            return "Buchungsfehler."

    @staticmethod
    def cancel_flight(city: str, persons: int) -> str:
        """
        REVERSE TOOL: Storniert und gibt Plätze frei.
        """
        try:
            p = int(persons)
            c = str(city).lower()
            db = TravelTools._load_db()

            if c not in db: return "Fehler: Flug existiert nicht."

            # DB Update: Bestand erhöhen
            db[c]['seats'] += p
            TravelTools._save_db(db)

            return f"🔄 STORNO ERFOLGREICH: {p} Tickets für {c.title()} erstattet. Bestand aktualisiert."
        except:
            return "Stornofehler."

    @staticmethod
    def get_real_weather(city: str) -> str:
        """External API Call."""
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