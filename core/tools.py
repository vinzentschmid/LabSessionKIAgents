import json
import os
import requests

# Pfad zur Datenbank
DB_PATH = "data/flights.json"


class TravelTools:

    # --- HELPER: DATENBANK MANAGEMENT ---
    @staticmethod
    def _load_db():
        """Liest die JSON Datenbank."""
        if not os.path.exists(DB_PATH):
            return {}
        with open(DB_PATH, 'r') as f:
            return json.load(f)

    @staticmethod
    def _save_db(data):
        """Schreibt Änderungen zurück in die Datei."""
        with open(DB_PATH, 'w') as f:
            json.dump(data, f, indent=2)

    # --- DIE ECHTEN TOOLS ---

    @staticmethod
    def check_availability(city: str = "all") -> str:
        """
        Prüft Verfügbarkeit.
        Wenn city='all', werden alle verfügbaren Flüge gelistet.
        """
        db = TravelTools._load_db()

        # Fall 1: User fragt "Welche Flüge gibt es?"
        if not city or city.lower() == "all" or "verfügbar" in city.lower():
            report = "✈️ VERFÜGBARE FLÜGE:\n"
            found_any = False
            for name, data in db.items():
                if data['seats'] > 0:
                    report += f"- {name.title()}: {data['seats']} Plätze ({data['price']}€)\n"
                    found_any = True
            return report if found_any else "Alles ausgebucht!"

        # Fall 2: User fragt nach spezifischer Stadt
        city_key = city.lower()
        if city_key in db:
            flight = db[city_key]
            if flight['seats'] > 0:
                return f"✅ {city.title()}: {flight['seats']} Plätze frei (Preis: {flight['price']}€)."
            else:
                return f"❌ {city.title()} ist LEIDER AUSGEBUCHT."

        return f"Zu '{city}' habe ich keine Flüge im System."

    @staticmethod
    def book_flight(city: str, persons: int) -> str:
        """
        Bucht Flüge und reduziert den Lagerbestand in der JSON.
        """
        try:
            persons = int(persons)
            city_key = city.lower()
            db = TravelTools._load_db()

            # 1. Existiert der Flug?
            if city_key not in db:
                return f"Fehler: Flug nach {city} existiert nicht."

            flight = db[city_key]

            # 2. Sind genug Plätze da?
            if flight['seats'] < persons:
                return f"⚠️ FEHLGESCHLAGEN: Nur noch {flight['seats']} Plätze für {city} verfügbar!"

            # 3. BUCHUNG DURCHFÜHREN (Datenbank Update)
            flight['seats'] -= persons

            # Status update wenn leer
            if flight['seats'] == 0:
                flight['available'] = False

            # Speichern
            TravelTools._save_db(db)

            total_price = persons * flight['price']
            return f"🎉 ERFOLG! {persons} Tickets nach {city.title()} gebucht.\nGesamtpreis: {total_price}€.\n(Verbleibende Plätze: {flight['seats']})"

        except Exception as e:
            return f"Systemfehler bei Buchung: {e}"

    @staticmethod
    def get_real_weather(city: str) -> str:
        """Wetter API (bleibt gleich wie vorher)"""
        try:
            # Einfacher Wrapper für Open-Meteo
            url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=de&format=json"
            res = requests.get(url).json()
            if not res.get("results"): return "Wetter-Daten nicht gefunden."
            lat = res["results"][0]["latitude"]
            lon = res["results"][0]["longitude"]
            w_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            w_res = requests.get(w_url).json()
            return f"Wetter in {city}: {w_res['current_weather']['temperature']}°C"
        except:
            return "Wetter-Dienst nicht erreichbar."

    @staticmethod
    def calculate_price(p, bp):
        return 0  # Wird durch DB-Logik ersetzt, kann aber bleiben