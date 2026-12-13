"""
Dateiname: suchprofil.py
Autor: Fabian Bormeister (Umkreis-Erweiterung: Anton Kruppa)
Version: 1.0

Enthält die Fachklasse Suchprofil (Profil eines Nachhilfesuchenden).
"""


class Suchprofil:

    def __init__(
        self,
        klassenstufe: int = 0,
        schultyp: str = "",
        schulname: str = "",
        faecher: list = None,
        preisVon: int = 0,
        preisBis: int = 0,
        umkreisKm: int = 0,
        plz: str = ""
    ):
        """
        Initialisiert ein Suchprofil.

        umkreisKm: gewünschter Umkreis in km (0 = keine Einschränkung)
        plz: eigene PLZ des Suchenden als Mittelpunkt der Umkreissuche
        """

        self.klassenstufe = klassenstufe
        self.schultyp = schultyp
        self.schulname = schulname
        self.faecher = faecher or []
        self.preisVon = preisVon
        self.preisBis = preisBis
        self.umkreisKm = umkreisKm
        self.plz = plz

    def passtFach(self, fach: str) -> bool:
        """
        Prüft, ob ein gesuchtes Fach im Profil enthalten ist.
        """

        return fach in self.faecher

    def enthaeltPreis(self, honorar: int) -> bool:
        """
        Prüft, ob ein Honorar in der Preisspanne liegt.
        """

        return self.preisVon <= honorar <= self.preisBis

    def alsDict(self) -> dict:
        """
        Wandelt das Suchprofil in ein Dictionary um
        (gleiche Struktur wie in users.json).
        """

        return {
            "klassenstufe": self.klassenstufe,
            "schultyp": self.schultyp,
            "schulname": self.schulname,
            "faecher": self.faecher,
            "preisVon": self.preisVon,
            "preisBis": self.preisBis,
            "umkreisKm": self.umkreisKm,
            "plz": self.plz
        }

    @classmethod
    def ausDict(cls, daten: dict) -> "Suchprofil":
        """
        Erstellt ein Suchprofil aus einem Dictionary.
        """

        daten = daten or {}
        return cls(
            klassenstufe=daten.get("klassenstufe", 0),
            schultyp=daten.get("schultyp", ""),
            schulname=daten.get("schulname", ""),
            faecher=daten.get("faecher", []),
            preisVon=daten.get("preisVon", 0),
            preisBis=daten.get("preisBis", 0),
            umkreisKm=daten.get("umkreisKm", 0),
            plz=daten.get("plz", "")
        )
