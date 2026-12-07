"""
Dateiname: adresse.py
Autor: Fabian Bormeister
Version: 1.0

Enthält die Fachklasse Adresse.
"""


class Adresse:

    def __init__(self, strasse: str = "", hausnummer: str = "", plz: str = "", ort: str = ""):
        """
        Initialisiert eine Adresse.
        """

        self.strasse = strasse
        self.hausnummer = hausnummer
        self.plz = plz
        self.ort = ort

    def holeVollstaendigeAdresse(self) -> str:
        """
        Gibt die Adresse als Textzeile zurück.

        Rückgabewert:
            str: "Strasse Hausnummer, PLZ Ort"
        """

        return (
            f"{self.strasse} {self.hausnummer}, {self.plz} {self.ort}"
        )

    def istVollstaendig(self) -> bool:
        """
        Prüft, ob alle Adressfelder ausgefüllt sind.
        """

        return all(
            [
                bool(self.strasse),
                bool(self.hausnummer),
                bool(self.plz),
                bool(self.ort)
            ]
        )

    def alsDict(self) -> dict:
        """
        Wandelt die Adresse in ein Dictionary um
        (gleiche Struktur wie in users.json).
        """

        return {
            "strasse": self.strasse,
            "hausnummer": self.hausnummer,
            "plz": self.plz,
            "ort": self.ort
        }

    @classmethod
    def ausDict(cls, daten: dict) -> "Adresse":
        """
        Erstellt eine Adresse aus einem Dictionary.
        """

        daten = daten or {}
        return cls(
            strasse=daten.get("strasse", ""),
            hausnummer=daten.get("hausnummer", ""),
            plz=daten.get("plz", ""),
            ort=daten.get("ort", "")
        )
