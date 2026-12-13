"""
Dateiname: main.py
Autor: Anton Kruppa
Version: 1.0

Zentrale Startdatei der Anwendung SORGENLOS.

Start:  python main.py
"""

import os
import sys

# Stellt sicher, dass der Projektordner im Pfad liegt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.app import app
from gui.logik.daten_logik import preloading

if __name__ == "__main__":
    # SCREEN 0: Preloading – users.json pruefen und komplett in den
    # Arbeitsspeicher laden, danach geht es zu Screen 1 (Startseite)
    preloading()
    print("Daten geladen. SORGENLOS startet ... http://127.0.0.1:5000")
    app.run(debug=True)
