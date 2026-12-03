"""
Dateiname: angebotsprofil.py
Autor: Fabian Bormeister
Version: 1.0

Enthaelt die Fachklasse Angebotsprofil. Eine Lehrkraft kann
mehrere Angebotsprofile besitzen, weil Klassenstufe und Schultyp
fachbezogen sind (z. B. Mathe fuer Klasse 1-6, Englisch fuer 7-10).
"""

class Angebotsprofil:

    def __init__(
        self,
        fach: str,
        klassenstufen: list,
        schultypen: list,
        honorarVon: float,
        honorarBis: float
    ):
        """
        Initialisiert ein Angebotsprofil.

        Parameter:
            fach (str): angebotenes Fach
            klassenstufen (list): Liste der angebotenen Klassenstufen
            schultypen (list): Liste der angebotenen Schultypen
            honorarVon (float): Untergrenze des Honorars (EUR/h)
            honorarBis (float): Obergrenze des Honorars (EUR/h)
        """

        self.fach = fach
        self.klassenstufen = klassenstufen
        self.schultypen = schultypen
        self.honorarVon = honorarVon
        self.honorarBis = honorarBis

    def klassenstufePasst(self, klassenstufe: int) -> bool:
        """
        Prueft, ob eine gesuchte Klassenstufe angeboten wird.

        Parameter:
            klassenstufe (int): gesuchte Klassenstufe

        Rueckgabewert:
            bool: True, wenn die Klassenstufe angeboten wird
        """

        return klassenstufe in self.klassenstufen

    def schultypPasst(self, schultyp: str) -> bool:
        """
        Prueft, ob ein Schultyp angeboten wird.

        Parameter:
            schultyp (str): gesuchter Schultyp

        Rueckgabewert:
            bool: True, wenn der Schultyp angeboten wird
        """

        return schultyp in self.schultypen

    def honorarBereichPasst(self, preisVon: float, preisBis: float) -> bool:
        """
        Prueft, ob sich der Preisbereich des Schuelers mit dem
        Honorarbereich der Lehrkraft ueberschneidet.

        Parameter:
            preisVon (float): Untergrenze des Schuelers
            preisBis (float): Obergrenze des Schuelers

        Rueckgabewert:
            bool: True, wenn sich die Bereiche ueberschneiden
        """

        return self.honorarVon <= preisBis and preisVon <= self.honorarBis

    def alsDict(self) -> dict:
        """
        Wandelt das Angebotsprofil in ein Dictionary um.

        Rueckgabewert:
            dict: Angebotsprofildaten
        """

        return {
            "fach": self.fach,
            "klassenstufen": self.klassenstufen,
            "schultypen": self.schultypen,
            "honorarVon": self.honorarVon,
            "honorarBis": self.honorarBis
        }
