"""
Dateiname: fachverwaltung.py
Autor: Fabian Bormeister
Version: 1.0

Lädt die zentrale Fachliste aus daten/fachliste.json und zählt,
wie viele Lehrkräfte jedes Fach anbieten. Dadurch kann an keiner
Stelle mehr ein falsches Fach eingegeben werden.
"""

import json
import os

FAECHER_DATEI = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "daten",
    "fachliste.json"
)


class Fachverwaltung:

    def __init__(self, datenverwaltung=None):
        """
        Initialisiert die Fachverwaltung.

        Parameter:
            datenverwaltung: Instanz der Klasse Datenverwaltung
                             (optional, für die Zählung der Lehrkräfte)
        """

        self.datenverwaltung = datenverwaltung
        self.faecher = []
        self.ladeFachliste()

    def ladeFachliste(self) -> list:
        """
        Lädt die Fächer aus der zentralen Fachliste.

        Rückgabewert:
            list: Sortierte Liste aller Fächer
        """

        with open(FAECHER_DATEI, "r", encoding="utf-8") as datei:
            inhalt = json.load(datei)
        self.faecher = sorted(inhalt.get("faecher", []))
        return self.faecher

    def istGueltigesFach(self, fach: str) -> bool:
        """
        Prüft, ob ein Fach in der zentralen Liste enthalten ist.
        """

        return fach in self.faecher

    def filterGueltigeFaecher(self, faecher: list) -> list:
        """
        Gibt nur die Fächer zurück, die in der Liste stehen.
        """

        return [f for f in faecher if f in self.faecher]

    def anzahlLehrkraefteProFach(self) -> dict:
        """
        Zählt, wie viele aktive Lehrkräfte jedes Fach anbieten.

        Rückgabewert:
            dict: {fach: anzahl_lehrkraefte}
        """

        anzahl = {fach: 0 for fach in self.faecher}
        if self.datenverwaltung is None:
            return anzahl

        for lehrkraft in self.datenverwaltung.alleLehrkraefte():
            if not lehrkraft.get("registrierungBezahlt", False):
                continue
            for profil in lehrkraft.get("angebotsprofile", []):
                fach = profil.get("fach", "")
                if fach in anzahl:
                    anzahl[fach] += 1
        return anzahl
