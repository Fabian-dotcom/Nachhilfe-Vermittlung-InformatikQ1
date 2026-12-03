"""
Dateiname: main.py
Autor: Fabian Bormeister
Version: 2.0
Zentrale Startdatei der Anwendung SORGENLOS.

Start:  python main.py
"""

import os
import sys

# Stellt sicher, dass der Projektordner im Pfad liegt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.app import app

if __name__ == "__main__":
    # Beim Import der Logik-Schicht laedt die NutzerVerwaltung alle
    # Nutzer aus der benutzer.json in den Arbeitsspeicher.
    print("Daten geladen. SORGENLOS startet ... http://127.0.0.1:5000")

    app.run(debug=True)
