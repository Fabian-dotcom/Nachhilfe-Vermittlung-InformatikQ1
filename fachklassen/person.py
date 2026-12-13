"""
Dateiname: person.py
Autor: Anton Kruppa
Version: 1.0

EnthÃ¤lt die Basisklasse Person.
"""

from fachklassen.adresse import Adresse

class Person:

    def __init__(
        self,
        name: str,
        vorname: str,
        geburtsdatum: str,
        geschlecht: str,
        adresse: Adresse,
        telefonnummer: str,
        email: str
    ):
        """
        Initialisiert eine Person mit ihren
        personenbezogenen Daten.
        """

        self.name = name
        self.vorname = vorname
        self.geburtsdatum = geburtsdatum
        self.geschlecht = geschlecht
        self.adresse = adresse
        self.telefonnummer = telefonnummer
        self.email = email

    def holeVollstaendigenNamen(self) -> str:
        """
        Gibt den vollstÃ¤ndigen Namen zurÃ¼ck.

        RÃ¼ckgabewert:
            str: Vorname und Nachname
        """

        return self.vorname + " " + self.name

    def alsDict(self) -> dict:
        """
        Wandelt die Person in ein Dictionary um.

        RÃ¼ckgabewert:
            dict: Personenbezogene Daten
        """

        return {
            "name": self.name,
            "vorname": self.vorname,
            "geburtsdatum": self.geburtsdatum,
            "geschlecht": self.geschlecht,
            "adresse": self.adresse.alsDict(),
            "telefonnummer": self.telefonnummer,
            "email": self.email
        }
