"""
Dateiname: testnutzer_anlegen.py
Autor: Fabian Bormeister
Version: 1.0

Erzeugt mehrere Testnutzer (Schueler und Lehrkraefte), damit ein
vollstaendiger Ablauf mit mehreren Personen simuliert werden kann.

Passwort-Regel fuer alle Testnutzer: Nachname, komplett
kleingeschrieben (z. B. "mueller").

Start:  python werkzeuge/testnutzer_anlegen.py
"""

import sys
import os

PROJEKT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJEKT_ROOT not in sys.path:
    sys.path.insert(0, PROJEKT_ROOT)

from fachklassen.nutzer_verwaltung import NutzerVerwaltung

verwaltung = NutzerVerwaltung()

TESTNUTZER = [
    # --- Nachhilfesuchende (Schueler) ---
    {
        "benutzername": "lmueller", "passwort": "mueller", "rolle": "schueler",
        "name": "Mueller", "vorname": "Lena", "geburtsdatum": "2009-03-14",
        "geschlecht": "w", "strasse": "Ahornweg", "hausnummer": "7",
        "plz": "50667", "ort": "Koeln", "telefonnummer": "0221 123456",
        "email": "lena.mueller@test.de", "benachrichtigungsart": "E-Mail",
        "klassenstufe": "9", "schultyp": "Gymnasium",
        "schulname": "Gymnasium Kreuzgasse",
        "faecher": "Mathematik, Englisch", "preisVon": "10", "preisBis": "25",
        "wunschStatus": "beliebig", "wunschGeschlecht": "beliebig"
    },
    {
        "benutzername": "tschmidt", "passwort": "schmidt", "rolle": "schueler",
        "name": "Schmidt", "vorname": "Tim", "geburtsdatum": "2008-11-02",
        "geschlecht": "m", "strasse": "Ringstrasse", "hausnummer": "42",
        "plz": "44135", "ort": "Dortmund", "telefonnummer": "0231 987654",
        "email": "tim.schmidt@test.de", "benachrichtigungsart": "Telefon",
        "klassenstufe": "7", "schultyp": "Gymnasium",
        "schulname": "Stadtgymnasium",
        "faecher": "Mathematik", "preisVon": "10", "preisBis": "18",
        "wunschStatus": "Student", "wunschGeschlecht": "beliebig"
    },
    {
        "benutzername": "jweber", "passwort": "weber", "rolle": "schueler",
        "name": "Weber", "vorname": "Julia", "geburtsdatum": "2011-06-21",
        "geschlecht": "w", "strasse": "Lindenallee", "hausnummer": "3",
        "plz": "30159", "ort": "Hannover", "telefonnummer": "0511 555123",
        "email": "julia.weber@test.de", "benachrichtigungsart": "Post",
        "klassenstufe": "5", "schultyp": "Gymnasium",
        "schulname": "Ratsgymnasium",
        "faecher": "Englisch", "preisVon": "10", "preisBis": "20",
        "wunschStatus": "beliebig", "wunschGeschlecht": "w"
    },

    # --- Lehrkraefte ---
    {
        "benutzername": "akrueger", "passwort": "krueger", "rolle": "lehrkraft",
        "name": "Krueger", "vorname": "Anna", "geburtsdatum": "1995-01-30",
        "geschlecht": "w", "strasse": "Bahnhofstrasse", "hausnummer": "15",
        "plz": "50667", "ort": "Koeln", "telefonnummer": "0221 888777",
        "email": "anna.krueger@test.de", "kontaktart": "E-Mail",
        "status": "Student", "fach": "Mathematik",
        "klassenstufen": "5, 6, 7, 8, 9", "schultypen": "Gymnasium",
        "honorarVon": "12", "honorarBis": "20"
    },
    {
        "benutzername": "mfisher", "passwort": "fisher", "rolle": "lehrkraft",
        "name": "Fisher", "vorname": "Mark", "geburtsdatum": "1980-09-12",
        "geschlecht": "m", "strasse": "Gartenstrasse", "hausnummer": "22",
        "plz": "44135", "ort": "Dortmund", "telefonnummer": "0231 444555",
        "email": "mark.fisher@test.de", "kontaktart": "Telefon",
        "status": "Lehrkraft", "fach": "Mathematik",
        "klassenstufen": "7, 8, 9, 10", "schultypen": "Gymnasium",
        "honorarVon": "15", "honorarBis": "30"
    },
    {
        "benutzername": "swagner", "passwort": "wagner", "rolle": "lehrkraft",
        "name": "Wagner", "vorname": "Sophie", "geburtsdatum": "1998-04-05",
        "geschlecht": "w", "strasse": "Kirchplatz", "hausnummer": "1",
        "plz": "30159", "ort": "Hannover", "telefonnummer": "0511 222333",
        "email": "sophie.wagner@test.de", "kontaktart": "E-Mail",
        "status": "Schueler", "fach": "Englisch",
        "klassenstufen": "1, 2, 3, 4, 5, 6", "schultypen": "Gymnasium",
        "honorarVon": "10", "honorarBis": "15"
    },
    {
        "benutzername": "dbecker", "passwort": "becker", "rolle": "lehrkraft",
        "name": "Becker", "vorname": "Daniel", "geburtsdatum": "1990-12-01",
        "geschlecht": "m", "strasse": "Wiesenpfad", "hausnummer": "9",
        "plz": "70173", "ort": "Stuttgart", "telefonnummer": "0711 101010",
        "email": "daniel.becker@test.de", "kontaktart": "E-Mail",
        "status": "Andere", "fach": "Englisch",
        "klassenstufen": "7, 8, 9, 10", "schultypen": "Gymnasium",
        "honorarVon": "18", "honorarBis": "35"
    }
]


def main():
    neu = 0
    for formular in TESTNUTZER:
        if verwaltung.istBenutzernameFrei(formular["benutzername"]):
            erfolg, nachricht = verwaltung.registrieren(formular)
            print(f"{formular['benutzername']}: {nachricht}")
            if erfolg:
                neu += 1
        else:
            print(f"{formular['benutzername']}: existiert bereits, uebersprungen.")
    print(f"\nFertig. {neu} neue Testnutzer angelegt.")
    print("Passwoerter sind immer der Nachname, kleingeschrieben.")
    print("Hinweis: Die Lehrkraefte muessen im Dashboard zunaechst die")
    print("Registrierungsgebuehr von 10 EUR bezahlen, sonst werden sie")
    print("bei Suchanfragen nicht gefunden.")


if __name__ == "__main__":
    main()
