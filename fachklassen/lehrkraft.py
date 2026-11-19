"""
Dateiname: nachhilfesuchender.py
Autor: Fabian Bormeister
Version: 1.0

Enthält das Lehrkraft Objekt.
"""
from fachklassen.person import Person


class Lehrkraft(Person):

    def __init__(
        self,
        name: str,
        vorname: str,
        geburtsdatum: str,
        geschlecht: str,
        adresse,
        telefonnummer: str,
        email: str,
        kontaktart: int, #0 nicht festgelegt, 1 email, 2 telefon, 3 brief/post
        # TODO hier ein dropdown in der auswahl
        status: str
    ):
        """
        Initialisiert eine Lehrkraft.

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

        self.kontaktart = kontaktart
        self.status = status
        self.angebotsprofile = []
        self.registrierungBezahlt = False
