"""
Dateiname: angebotsprofil.py
Autor: Fabian Bormeister
Version: 1.0

Enthält die Fachklasse Angebotsprofil (Profil einer Lehrkraft für ein Fach).
"""


class Angebotsprofil:

    def __init__(
        self,
        fach: str = "",
        klassenstufe: list = None,
        schultyp: str = "",
        honorarVon: int = 0,
        honorarBis: int = 0
    ):
        """
        Initialisiert ein Angebotsprofil.
        """

        self.fach = fach
        self.klassenstufe = klassenstufe or []
        self.schultyp = schultyp
        self.honorarVon = honorarVon
        self.honorarBis = honorarBis

    def passtKlassenstufe(self, klassenstufe: int) -> bool:
        """
        Prüft, ob eine gesuchte Klassenstufe angeboten wird.
        """

        return klassenstufe in self.klassenstufe

    def inPreisspanne(self, preis: int) -> bool:
        """
        Prüft, ob ein Preis zwischen honorarVon und honorarBis liegt.
        """

        return self.honorarVon <= preis <= self.honorarBis

    def alsDict(self) -> dict:
        """
        Wandelt das Angebotsprofil in ein Dictionary um
        (gleiche Struktur wie in users.json).
        """

        return {
            "fach": self.fach,
            "klassenstufe": self.klassenstufe,
            "schultyp": self.schultyp,
            "honorarVon": self.honorarVon,
            "honorarBis": self.honorarBis
        }

    @classmethod
    def ausDict(cls, daten: dict) -> "Angebotsprofil":
        """
        Erstellt ein Angebotsprofil aus einem Dictionary.
        """

        daten = daten or {}
        return cls(
            fach=daten.get("fach", ""),
            klassenstufe=daten.get("klassenstufe", []),
            schultyp=daten.get("schultyp", ""),
            honorarVon=daten.get("honorarVon", 0),
            honorarBis=daten.get("honorarBis", 0)
        )
