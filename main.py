"""
Dateiname: main.py
Autor: Anton Kruppa
Version: 1.0

Startdatei der Anwendung SORGENLOS.

Start: python main.py
"""

import os
import sys

# Projektordner zum Python-Pfad hinzufügen
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.app import app
from gui.logik.daten_logik import preloading

if __name__ == "__main__":
    # Daten laden und prüfen, bevor die Startseite geöffnet wird
    preloading()
    print("Daten geladen. SORGENLOS startet ... http://127.0.0.1:5000")
    app.run(debug=True)
