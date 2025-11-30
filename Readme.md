# ✈️ AI Travel Agent Lab

Willkommen zum Workshop **"Building Autonomous AI Agents"**.
In diesem Lab bauen wir das Backend eines Reisebüros, das nicht nur chattet, sondern **handelt**. Wir nutzen Python, Google Gemini und eine Agenten-Architektur, um echte Buchungen und Wetterabfragen durchzuführen.

---

## 🛠️ Installation & Setup

Damit der Code auf deinem Computer läuft, brauchst du **Python**. Folge der Anleitung für dein Betriebssystem.

### 1. Python installieren

#### 🍏 Für Mac User
1.  Öffne das **Terminal** (Drücke `Cmd + Leertaste`, tippe "Terminal").
2.  Prüfe, ob du Python schon hast:
    ```bash
    python3 --version
    ```
3.  Falls nicht installiert (oder Version < 3.10):
    * Lade den Installer hier herunter: [python.org/downloads](https://www.python.org/downloads/)
    * **WICHTIG:** Nach der Installation im Finder zu `Programme` -> `Python 3.x` gehen und auf **`Install Certificates.command`** doppelklicken (sonst gibt es SSL-Fehler!).

#### 🪟 Für Windows User
1.  Lade den Installer hier herunter: [python.org/downloads](https://www.python.org/downloads/)
2.  Starte den Installer.
3.  ⚠️ **SEHR WICHTIG:** Setze im ersten Fenster unten den Haken bei **"Add Python to PATH"**. Ohne diesen Haken wird es später im Terminal nicht funktionieren!
4.  Klicke auf "Install Now".

---

### 2. API Key besorgen

Unser Agent braucht ein Gehirn (Google Gemini).
1.  Gehe auf [aistudio.google.com](https://aistudio.google.com/).
2.  Melde dich mit deinem Google-Konto an.
3.  Klicke links oben auf **"Get API key"** -> **"Create API key"**.
4.  Kopiere den Schlüssel (beginnt mit `AIza...`).
5.  Öffne im Projektordner die Datei `core/llm_client.py` und füge den Key ein:
    ```python
    API_KEY = "AIzaSyD......"
    ```

---

### 3. Abhängigkeiten installieren

Wir müssen die Python-Bibliotheken (FastAPI, Uvicorn, Requests) installieren.

**Im Terminal (im Projektordner):**

```bash
# Windows:
pip install -r requirements.txt

# Mac / Linux:
pip3 install -r requirements.txt