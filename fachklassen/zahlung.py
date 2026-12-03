"""
Dateiname: zahlung.py
Autor: Fabian Bormeister
Version: 1.0

Enthaelt die Fachklasse Zahlung. Sie verwaltet eine Gebuehr
(Vermittlung 10 EUR, Registrierung 10 EUR) und den Bezahlstatus.
"""

class Zahlung:

    def __init__(self, betrag: float):
        """
        Initialisiert eine Zahlung mit einem Betrag.
        Die Zahlung gilt zunaechst als unbezahlt.

        Parameter:
            betrag (float): zu zahlender Betrag in EUR
        """

        self.betrag = betrag
        self.bezahlt = False

    def zahlungDurchfuehren(self, betrag: float) -> bool:
        """
        Fuehrt eine Zahlung durch. Die Zahlung ist nur erfolgreich,
        wenn der uebergebene Betrag dem geforderten Betrag entspricht.

        Parameter:
            betrag (float): gezahlter Betrag in EUR

        Rueckgabewert:
            bool: True, wenn die Zahlung erfolgreich war
        """

        if betrag == self.betrag:
            self.bezahlt = True
            return True
        return False

    def zahlungPruefen(self) -> bool:
        """
        Prueft, ob die Zahlung bereits durchgefuehrt wurde.

        Rueckgabewert:
            bool: True, wenn bezahlt
        """

        return self.bezahlt

    def holeBetrag(self) -> float:
        """
        Liefert den zu zahlenden Betrag zurueck.

        Rueckgabewert:
            float: Betrag in EUR
        """

        return self.betrag
