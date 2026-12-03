"""
Dateiname: person.py
Autor: Fabian Bormeister
Version: 2.0

Enthaelt die Basisklasse Person. Schueler und Lehrkraft
erben von dieser Klasse (Vererbung).
"""

from fachklassen.adresse import Adresse

class Person:

    def __init__(
        self,
        id: str,
        name: str,
        vorname: str,
        geburtsdatum: str,
        geschlecht: str,
        adresse: Adresse,
        telefonnummer: str,
        email: str
    ):
        """
        Initialisiert eine Person mit ihren personenbezogenen Daten.

        Parameter:
            id (str): Eindeutige Benutzernummer
            name (str): Nachname
            vorname (str): Vorname
            geburtsdatum (str): Geburtsdatum als Text (JJJJ-MM-TT)
            geschlecht (str): "m", "w" oder "d"
            adresse (Adresse): Wohnadresse
            telefonnummer (str): Telefonnummer
            email (str): E-Mail-Adresse
        """

        self.id = id
        self.name = name
        self.vorname = vorname
        self.geburtsdatum = geburtsdatum
        self.geschlecht = geschlecht
        self.adresse = adresse
        self.telefonnummer = telefonnummer
        self.email = email

    def holeVollstaendigenNamen(self) -> str:
        """
        Liefert den vollstaendigen Namen zur Anzeige zurueck.

        Rueckgabewert:
            str: "Vorname Nachname"
        """

        return self.vorname + " " + self.name

    def holeKontaktInformationen(self) -> str:
        """
        Liefert die Kontaktdaten je nach gewaehlter Benachrichtigungsart.

        Rueckgabewert:
            str: E-Mail-Adresse oder Telefonnummer
        """

        if self.benachrichtigungsart == "Telefon":
            return self.telefonnummer
        return self.email

    def alsDict(self) -> dict:
        """
        Wandelt die Person in ein Dictionary um, damit sie
        in einer JSON-Datei gespeichert werden kann.

        Rueckgabewert:
            dict: Personenbezogene Daten
        """

        return {
            "id": self.id,
            "name": self.name,
            "vorname": self.vorname,
            "geburtsdatum": self.geburtsdatum,
            "geschlecht": self.geschlecht,
            "adresse": self.adresse.alsDict(),
            "telefonnummer": self.telefonnummer,
            "email": self.email
        }
