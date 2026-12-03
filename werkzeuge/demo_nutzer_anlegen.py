"""
Dateiname: demo_nutzer_anlegen.py
Autor: Fabian Bormeister
Version: 1.0

Erzeugt ein grosses Angebot an Demo-Personen (Schueler und Lehrkraefte),
damit die Anwendung mit vielen Nutzern simuliert werden kann.

Konvention:
    Benutzername = erster Buchstabe des Vornamens + Nachname, kleingeschrieben
    Passwort     = Nachname, komplett kleingeschrieben

Start:  python werkzeuge/demo_nutzer_anlegen.py
"""

import sys
import os

PROJEKT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJEKT_ROOT not in sys.path:
    sys.path.insert(0, PROJEKT_ROOT)

from fachklassen.nutzer_verwaltung import NutzerVerwaltung

verwaltung = NutzerVerwaltung()

SCHULTYPEN = ["Grundschule", "Gymnasium", "Sekundarschule", "Andere"]
STADT = [
    ("Koeln", "50667"), ("Dortmund", "44135"), ("Hannover", "30159"),
    ("Stuttgart", "70173"), ("Essen", "45127"), ("Bochum", "44787")
]

# (vorname, nachname, geschlecht, geburtsdatum, telefon)
PERSONEN = [
    ("Lena", "Mueller", "w", "2009-03-14", "0221 111001"),
    ("Tim", "Schmidt", "m", "2008-11-02", "0231 111002"),
    ("Julia", "Weber", "w", "2011-06-21", "0511 111003"),
    ("Nico", "Fischer", "m", "2009-07-07", "040 111004"),
    ("Sarah", "Wagner", "w", "2010-01-19", "0711 111005"),
    ("Jonas", "Becker", "m", "2008-09-30", "0201 111006"),
    ("Marie", "Hoffmann", "w", "2011-02-11", "0234 111007"),
    ("Felix", "Schulz", "m", "2009-12-05", "0208 111008"),
    ("Emma", "Krause", "w", "2010-05-23", "0231 111009"),
    ("Luca", "Braun", "m", "2008-08-08", "0511 111010"),
    ("Anna", "Krueger", "w", "1995-01-30", "0221 222001"),
    ("Mark", "Fisher", "m", "1980-09-12", "0231 222002"),
    ("Sophie", "Wagner", "w", "1998-04-05", "0511 222003"),
    ("Daniel", "Becker", "m", "1990-12-01", "0711 222004"),
    ("Katrin", "Lehmann", "w", "1992-03-17", "0201 222005"),
    ("Tobias", "Richter", "m", "1988-06-26", "0234 222006"),
    ("Miriam", "Neumann", "w", "2001-10-09", "0208 222007"),
    ("Patrick", "Wolf", "m", "1996-02-14", "0231 222008"),
    ("Christina", "Sommer", "w", "1994-07-28", "040 222009"),
    ("Heiko", "Zimmermann", "m", "1975-11-11", "0511 222010"),
    ("Vanessa", "Lange", "w", "2000-05-02", "0221 222011"),
    ("Robert", "Fuchs", "m", "1985-08-19", "0231 222012")
]

FAECHER = ["Mathematik", "Englisch", "Physik", "Deutsch", "Chemie"]


def schuelerFormular(vorname, nachname, geschlecht, geburtsdatum, telefon,
                     index):
    """Erzeugt ein Registrierungs-Formular fuer einen Schueler."""

    stadt, plz = STADT[index % len(STADT)]
    klassenstufe = 5 + (index % 8)
    preisVon = 10 + (index % 3) * 2
    return {
        "rolle": "schueler",
        "name": nachname,
        "vorname": vorname,
        "geburtsdatum": geburtsdatum,
        "geschlecht": geschlecht,
        "strasse": "Musterstrasse",
        "hausnummer": str(1 + index),
        "plz": plz,
        "ort": stadt,
        "telefonnummer": telefon,
        "email": f"{vorname.lower()}.{nachname.lower()}@demo.de",
        "benachrichtigungsart": ["E-Mail", "Telefon", "Post"][index % 3],
        "klassenstufe": str(klassenstufe),
        "schultyp": SCHULTYPEN[index % len(SCHULTYPEN)],
        "schulname": f"{stadt} Gesamtschule {index + 1}",
        "faecher": FAECHER[index % 2] + ", " + FAECHER[(index + 1) % 2],
        "preisVon": str(preisVon),
        "preisBis": str(preisVon + 12),
        "wunschStatus": ["beliebig", "Student", "Lehrkraft", "beliebig"][index % 4],
        "wunschGeschlecht": ["beliebig", "beliebig", "w", "m"][index % 4]
    }


def lehrkraftFormular(vorname, nachname, geschlecht, geburtsdatum, telefon,
                      index):
    """Erzeugt ein Registrierungs-Formular fuer eine Lehrkraft."""

    stadt, plz = STADT[index % len(STADT)]
    honorarVon = 12 + (index % 5) * 2
    return {
        "rolle": "lehrkraft",
        "name": nachname,
        "vorname": vorname,
        "geburtsdatum": geburtsdatum,
        "geschlecht": geschlecht,
        "strasse": "Lehrweg",
        "hausnummer": str(1 + index),
        "plz": plz,
        "ort": stadt,
        "telefonnummer": telefon,
        "email": f"{vorname.lower()}.{nachname.lower()}@demo.de",
        "kontaktart": ["E-Mail", "Telefon"][index % 2],
        "status": ["Schueler", "Student", "Lehrkraft", "Andere"][index % 4],
        "fach": FAECHER[index % len(FAECHER)],
        "klassenstufen": str(5 + (index % 3)) + ", "
                         + str(6 + (index % 3)) + ", "
                         + str(7 + (index % 3)) + ", "
                         + str(8 + (index % 3)),
        "schultypen": SCHULTYPEN[index % len(SCHULTYPEN)],
        "honorarVon": str(honorarVon),
        "honorarBis": str(honorarVon + 10)
    }


def main():
    neu = 0
    for index, person in enumerate(PERSONEN):
        vorname, nachname, geschlecht, geburtsdatum, telefon = person

        # Benutzername: 1. Buchstabe Vorname + Nachname, alles klein
        benutzername = (vorname[0] + nachname).lower()
        formularBase = {
            "benutzername": benutzername,
            "passwort": nachname.lower()
        }

        # Erste 10 Personen = Schueler, Rest = Lehrkraefte
        if index < 10:
            formular = schuelerFormular(*person, index)
        else:
            formular = lehrkraftFormular(*person, index)
        formular = {**formularBase, **formular}

        if verwaltung.istBenutzernameFrei(benutzername):
            erfolg, nachricht = verwaltung.registrieren(formular)
            if erfolg:
                neu += 1
                print(benutzername, "->", nachricht,
                      "(Passwort:", nachname.lower() + ")")
            else:
                print(benutzername, "->", nachricht)
        else:
            print(benutzername, "existiert bereits, uebersprungen.")

    print(f"\nFertig. {neu} neue Demo-Nutzer angelegt.")


if __name__ == "__main__":
    main()
