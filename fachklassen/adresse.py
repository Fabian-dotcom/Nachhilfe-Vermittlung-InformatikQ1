"""
Dateiname: adresse.py
Autor: Fabian Bormeister
Version: 1.0

Enthaelt die Fachklasse Adresse.
"""

class Adresse:

    def __init__(self, strasse: str, hausnummer: str, plz: str, ort: str):
        """
        Initialisiert eine Adresse mit Strasse, Hausnummer,
        Postleitzahl und Ort.
        """

        self.strasse = strasse
        self.hausnummer = hausnummer
        self.plz = plz
        self.ort = ort

    def alsText(self) -> str:
        """
        Liefert die Adresse als einzeiligen Text zur Anzeige
        in der Oberflaeche.

        Rueckgabewert:
            str: "Strasse Hausnummer, PLZ Ort"
        """

        return (self.strasse + " " + self.hausnummer + ", "
                + self.plz + " " + self.ort)

    def holeOrt(self) -> str:
        """
        Liefert den Ort der Adresse (z. B. fuer die Umkreissuche).

        Rueckgabewert:
            str: Ort
        """

        return self.ort

    def holePlz(self) -> str:
        """
        Liefert die Postleitzahl der Adresse.

        Rueckgabewert:
            str: Postleitzahl
        """

        return self.plz

    def alsDict(self) -> dict:
        """
        Wandelt die Adresse in ein Dictionary um,
        damit sie in einer JSON-Datei gespeichert werden kann.

        Rueckgabewert:
            dict: Adressdaten
        """

        return {
            "strasse": self.strasse,
            "hausnummer": self.hausnummer,
            "plz": self.plz,
            "ort": self.ort
        }
