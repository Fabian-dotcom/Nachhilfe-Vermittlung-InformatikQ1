"""
Dateiname: zahlung.py
Autor: Fabian Bormeister
Version: 1.0

Enthält die Fachklasse Zahlung (Registrierungsgebühr einer Lehrkraft).
"""

from datetime import date


class Zahlung:

    STATUS_OFFEN = "offen"
    STATUS_BEZAHLT = "bezahlt"

    def __init__(self, betrag: float = 0.0, datum: str = "", status: str = STATUS_OFFEN):
        """
        Initialisiert eine Zahlung.
        """

        self.betrag = betrag
        self.datum = datum
        self.status = status

    def bezahlen(self):
        """
        Markiert die Zahlung als bezahlt und setzt das heutige Datum.
        """

        self.status = self.STATUS_BEZAHLT
        self.datum = date.today().isoformat()

    def istBezahlt(self) -> bool:
        """
        Prüft, ob die Zahlung bezahlt wurde.
        """

        return self.status == self.STATUS_BEZAHLT

    def alsDict(self) -> dict:
        """
        Wandelt die Zahlung in ein Dictionary um.
        """

        return {
            "betrag": self.betrag,
            "datum": self.datum,
            "status": self.status
        }

    @classmethod
    def ausDict(cls, daten: dict) -> "Zahlung":
        """
        Erstellt eine Zahlung aus einem Dictionary.
        """

        daten = daten or {}
        return cls(
            betrag=daten.get("betrag", 0.0),
            datum=daten.get("datum", ""),
            status=daten.get("status", cls.STATUS_OFFEN)
        )
