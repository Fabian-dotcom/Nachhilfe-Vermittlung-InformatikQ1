"""
Dateiname: lehrkraft.py
Autor: Fabian Bormeister
Version: 1.0

Enthält das Lehrkraft Objekt.
"""
from fachklassen.person import Person
from fachklassen.angebotsprofil import Angebotsprofil
from fachklassen.zahlung import Zahlung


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
        self.zahlung = Zahlung()

    def fuegeAngebotsprofilHinzu(self, profil: Angebotsprofil):
        """
        Fügt ein Angebotsprofil hinzu.
        """

        self.angebotsprofile.append(profil)

    def entferneAngebotsprofil(self, index: int) -> bool:
        """
        Entfernt das Angebotsprofil am gegebenen Index.

        Rückgabewert:
            bool: True wenn gelöscht, sonst False
        """

        if 0 <= index < len(self.angebotsprofile):
            del self.angebotsprofile[index]
            return True
        return False

    def bezahleRegistrierung(self, betrag: float):
        """
        Bezahlte die Registrierung und setzt registrierungBezahlt.
        """

        self.zahlung.betrag = betrag
        self.zahlung.bezahlen()
        self.registrierungBezahlt = True

    def alsDict(self) -> dict:
        """
        Wandelt die Lehrkraft in ein Dictionary um
        (gleiche Struktur wie in users.json).
        """

        daten = super().alsDict()
        daten["kontaktart"] = self.kontaktart
        daten["status"] = self.status
        daten["angebotsprofile"] = [p.alsDict() for p in self.angebotsprofile]
        daten["registrierungBezahlt"] = self.registrierungBezahlt
        return daten

    @classmethod
    def ausDict(cls, daten: dict) -> "Lehrkraft":
        """
        Erstellt eine Lehrkraft aus einem Dictionary
        (Struktur wie in users.json).
        """

        from fachklassen.adresse import Adresse

        person = daten.get("person", daten)
        lehrkraft = cls(
            name=person.get("name", ""),
            vorname=person.get("vorname", ""),
            geburtsdatum=person.get("geburtsdatum", ""),
            geschlecht=person.get("geschlecht", ""),
            adresse=Adresse.ausDict(person.get("adresse", {})),
            telefonnummer=person.get("telefonnummer", ""),
            email=person.get("email", ""),
            kontaktart=daten.get("kontaktart", 0),
            status=daten.get("status", "")
        )
        for profil in daten.get("angebotsprofile", []):
            lehrkraft.fuegeAngebotsprofilHinzu(Angebotsprofil.ausDict(profil))
        return lehrkraft
