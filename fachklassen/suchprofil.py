"""
Dateiname: suchprofil.py
Autor: Fabian Bormeister
Version: 1.0

Enthaelt die Fachklasse Suchprofil. Ein Schueler beschreibt
damit, welche Nachhilfe er sucht und was er zahlen moechte.
"""

class Suchprofil:

    def __init__(
        self,
        klassenstufe: int,
        schultyp: str,
        schulname: str,
        faecher: list,
        preisVon: float,
        preisBis: float,
        wunschStatus: str,
        wunschGeschlecht: str
    ):
        """
        Initialisiert ein Suchprofil.

        Parameter:
            klassenstufe (int): Klassenstufe des Schuelers
            schultyp (str): Schultyp (Gymnasium, Realschule, ...)
            schulname (str): Name der Schule
            faecher (list): Liste der gesuchten Faecher
            preisVon (float): Untergrenze des Preises (EUR/h)
            preisBis (float): Obergrenze des Preises (EUR/h)
            wunschStatus (str): gewuenschter Status der Lehrkraft
                ("beliebig", "Schueler", "Student", "Lehrkraft", "Andere")
            wunschGeschlecht (str): gewuenschtes Geschlecht
                ("beliebig", "m", "w")
        """

        self.klassenstufe = klassenstufe
        self.schultyp = schultyp
        self.schulname = schulname
        self.faecher = faecher
        self.preisVon = preisVon
        self.preisBis = preisBis
        self.wunschStatus = wunschStatus
        self.wunschGeschlecht = wunschGeschlecht

    def enthaeltFach(self, fach: str) -> bool:
        """
        Prueft, ob ein Fach im Suchprofil gesucht wird.

        Parameter:
            fach (str): zu pruefendes Fach

        Rueckgabewert:
            bool: True, wenn das Fach gesucht wird
        """

        return fach in self.faecher

    def preisBereichPasst(self, honorar: float) -> bool:
        """
        Prueft, ob ein Honorar im gewuenschten Preisbereich liegt.

        Parameter:
            honorar (float): zu pruefendes Honorar (EUR/h)

        Rueckgabewert:
            bool: True, wenn das Honorar zwischen preisVon
                  und preisBis liegt
        """

        return self.preisVon <= honorar <= self.preisBis

    def alsDict(self) -> dict:
        """
        Wandelt das Suchprofil in ein Dictionary um.

        Rueckgabewert:
            dict: Suchprofildaten
        """

        return {
            "klassenstufe": self.klassenstufe,
            "schultyp": self.schultyp,
            "schulname": self.schulname,
            "faecher": self.faecher,
            "preisVon": self.preisVon,
            "preisBis": self.preisBis,
            "wunschStatus": self.wunschStatus,
            "wunschGeschlecht": self.wunschGeschlecht
        }
