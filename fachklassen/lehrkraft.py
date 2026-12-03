"""
Dateiname: lehrkraft.py
Autor: Fabian Bormeister
Version: 2.0

Enthaelt die Fachklasse Lehrkraft. Erbt von Person.
Die Registrierung kostet 10 EUR. Nach einem Jahr ohne
Zahlungseingang wird die Lehrkraft automatisch deaktiviert
(jaehrliche Zahlung, Erweiterung der Aufgabe).
"""

from fachklassen.person import Person
from fachklassen.zahlung import Zahlung
import datetime

class Lehrkraft(Person):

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
        kontaktart: str,
        status: str,
        angebotsprofile: list
    ):
        """
        Initialisiert eine Lehrkraft.

        Die personenbezogenen Daten werden an die
        Elternklasse Person weitergegeben.

        Parameter:
            kontaktart (str): "Telefon" oder "E-Mail"
            status (str): "Schueler", "Student", "Lehrkraft" oder "Andere"
            angebotsprofile (list): Liste von Angebotsprofil-Objekten
        """

        super().__init__(
            id, name, vorname, geburtsdatum, geschlecht,
            adresse, telefonnummer, email
        )

        self.kontaktart = kontaktart
        self.status = status
        self.angebotsprofile = angebotsprofile

        # Registrierungsgebuehr von 10 EUR (noch nicht bezahlt)
        self.registrierungsgebuehr = Zahlung(10.00)

        # Datum der letzten Zahlung (fuer jaehrliche Zahlung)
        self.datumLetzteZahlung = None

    def registrierungBezahltZustand(self) -> bool:
        """
        Prueft, ob die Registrierungsgebuehr bezahlt wurde.
        Nur bezahlte Lehrkraefte werden bei Suchanfragen gefunden.

        Rueckgabewert:
            bool: True, wenn bezahlt
        """

        return self.registrierungsgebuehr.zahlungPruefen()

    def zahleRegistrierung(self) -> bool:
        """
        Fuehrt die Registrierungsgebuehr von 10 EUR durch
        und speichert das heutige Datum als letzten Zahlungseingang.

        Rueckgabewert:
            bool: True, wenn die Zahlung erfolgreich war
        """

        erfolg = self.registrierungsgebuehr.zahlungDurchfuehren(10.00)
        if erfolg:
            self.datumLetzteZahlung = datetime.date.today().isoformat()
        return erfolg

    def istAktiv(self) -> bool:
        """
        Prueft, ob die Lehrkraft aktiv ist. Eine Lehrkraft ist
        aktiv, wenn bezahlt wurde und die letzte Zahlung nicht
        laenger als ein Jahr zurueckliegt. Liegt die letzte Zahlung
        laenger zurueck, wird die Lehrkraft automatisch deaktiviert.

        Rueckgabewert:
            bool: True, wenn die Lehrkraft gefunden werden darf
        """

        if not self.registrierungBezahltZustand():
            return False

        if self.datumLetzteZahlung is None:
            return False

        letztesDatum = datetime.date.fromisoformat(self.datumLetzteZahlung)
        jahrSpaeter = letztesDatum + datetime.timedelta(days=365)
        return datetime.date.today() <= jahrSpaeter

    def holeKontaktart(self) -> str:
        """
        Liefert die gewuenschte Kontaktart zurueck.

        Rueckgabewert:
            str: "Telefon" oder "E-Mail"
        """

        return self.kontaktart

    def holeStatus(self) -> str:
        """
        Liefert den Status der Lehrkraft.

        Rueckgabewert:
            str: Status (Schueler, Student, Lehrkraft, Andere)
        """

        return self.status

    def holeAngebotsprofile(self) -> list:
        """
        Liefert alle Angebotsprofile der Lehrkraft.

        Rueckgabewert:
            list: Liste von Angebotsprofil-Objekten
        """

        return self.angebotsprofile
