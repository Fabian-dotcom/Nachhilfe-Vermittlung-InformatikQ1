"""
Dateiname: nachhilfesuchender.py
Autor: Fabian Bormeister
Version: 1.0

Enthaelt die Fachklasse Nachhilfesuchender. Erbt von Person.
Die Registrierung ist kostenlos, die Vermittlung kostet 10 EUR.
"""

from fachklassen.person import Person
from fachklassen.suchprofil import Suchprofil
from fachklassen.zahlung import Zahlung

class Nachhilfesuchender(Person):

    def __init__(
        self,
        id: str,
        name: str,
        vorname: str,
        geburtsdatum: str,
        geschlecht: str,
        adresse,
        telefonnummer: str,
        email: str,
        benachrichtigungsart: str,
        suchprofil: Suchprofil
    ):
        """
        Initialisiert einen Nachhilfesuchenden.

        Die personenbezogenen Daten werden an die
        Elternklasse Person weitergegeben.
        """

        super().__init__(
            id, name, vorname, geburtsdatum, geschlecht,
            adresse, telefonnummer, email
        )

        self.benachrichtigungsart = benachrichtigungsart
        self.suchprofil = suchprofil
        self.vermittlungBezahlt = Zahlung(10.00)
        self.ergebnisliste = []

    def holeKontaktart(self) -> str:
        """
        Liefert die gewaehlte Benachrichtigungsart zurueck.

        Rueckgabewert:
            str: "Telefon", "E-Mail" oder "Post"
        """

        return self.benachrichtigungsart

    def holeSuchprofil(self) -> Suchprofil:
        """
        Liefert das Suchprofil des Nachhilfesuchenden.

        Rueckgabewert:
            Suchprofil: das Suchprofil
        """

        return self.suchprofil

    def zahleVermittlung(self) -> bool:
        """
        Fuehrt die Vermittlungsgebuehr von 10 EUR durch.

        Rueckgabewert:
            bool: True, wenn die Zahlung erfolgreich war
        """

        return self.vermittlungBezahlt.zahlungDurchfuehren(10.00)

    def vermittlungBezahltZustand(self) -> bool:
        """
        Prueft, ob die Vermittlungsgebuehr bezahlt wurde.
        Erst danach darf die Ergebnisliste abgerufen werden.

        Rueckgabewert:
            bool: True, wenn bezahlt
        """

        return self.vermittlungBezahlt.zahlungPruefen()

    def speichereErgebnisliste(self, liste: list):
        """
        Speichert die Ergebnisliste der Vermittlung.

        Parameter:
            liste (list): Liste mit passenden Lehrkraft-Eintraegen
        """

        self.ergebnisliste = liste

    def holeErgebnisliste(self) -> list:
        """
        Liefert die Ergebnisliste der Vermittlung. Liefert eine
        leere Liste zurueck, wenn noch nicht bezahlt wurde.

        Rueckgabewert:
            list: Liste mit potenziellen Lehrkraeften
        """

        if not self.vermittlungBezahltZustand():
            return []
        return self.ergebnisliste
