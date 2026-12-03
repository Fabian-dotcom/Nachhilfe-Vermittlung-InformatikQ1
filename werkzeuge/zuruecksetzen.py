"""
Dateiname: zuruecksetzen.py
Autor: Fabian Bormeister
Version: 1.0

Setzt die Zahlungs- und Such-Status der Testnutzer zurueck
(Demo-/Testzweck). Die Nutzer selbst bleiben erhalten.

Start:  python werkzeuge/zuruecksetzen.py
"""

import sys
import os

PROJEKT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJEKT_ROOT not in sys.path:
    sys.path.insert(0, PROJEKT_ROOT)

from fachklassen.nutzer_verwaltung import NutzerVerwaltung

verwaltung = NutzerVerwaltung()

for benutzername in verwaltung.nutzer:
    eintrag = verwaltung.nutzer[benutzername]
    eintrag.pop("vermittlungBezahlt", None)
    eintrag.pop("registrierungBezahlt", None)
    eintrag.pop("datumLetzteZahlung", None)
    eintrag.pop("ergebnisliste", None)

verwaltung.sichere()
print("Zahlungs- und Suchstatus aller Nutzer zurueckgesetzt.")
