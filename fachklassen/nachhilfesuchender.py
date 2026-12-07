"""
Dateiname: nachhilfesuchender.py
Autor: Fabian Bormeister
Version: 1.0

Enthält das Nachhilfesuchender-Objekt.
"""
from fachklassen.person import Person
from fachklassen.suchprofil import Suchprofil


class Nachhilfesuchender(Person):

    def __init__(
        self,
        name: str,
        vorname: str,
        geburtsdatum: str,
        geschlecht: str,
        adresse,
        telefonnummer: str,
        email: str,
        suchprofil: Suchprofil,
        benachrichtigungsart: str = "E-Mail"
    ):
        """
        Initialisiert einen Nachhilfesuchenden.

        Die personenbezogenen Daten werden an die
        Elternklasse Person übergeben.
        """

        super().__init__(
            name,
            vorname,
            geburtsdatum,
            geschlecht,
            adresse,
            telefonnummer,
            email
        )

        self.suchprofil = suchprofil
        self.benachrichtigungsart = benachrichtigungsart

    def holeSuchprofil(self) -> Suchprofil:
        """
        Gibt das Suchprofil zurück.
        """

        return self.suchprofil

    def alsDict(self) -> dict:
        """
        Wandelt den Nachhilfesuchenden in ein Dictionary um.
        """

        daten = super().alsDict()
        daten["suchprofil"] = self.suchprofil.alsDict()
        daten["benachrichtigungsart"] = self.benachrichtigungsart
        return daten
