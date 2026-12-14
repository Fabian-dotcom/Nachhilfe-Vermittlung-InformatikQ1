"""
Dateiname: fachverwaltung.py
Autor: Fabian Bormeister
Version: 1.0

Lädt die Fächer aus der Datei fachliste.json.
Prüft, welche Fächer gültig sind und zählt,
wie viele Lehrkräfte die einzelnen Fächer anbieten.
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
        Erstellt die Fachverwaltung.

        Parameter:
            datenverwaltung: Wird benötigt, um die Lehrkräfte zu zählen.
        """
        

        self.datenverwaltung = datenverwaltung
        self.faecher = []
        self.ladeFachliste()

    def ladeFachliste(self) -> list:
        """
        Lädt alle Fächer aus der Datei und sortiert sie.

        Rückgabewert:
            Liste aller Fächer
        """

        with open(FAECHER_DATEI, "r", encoding="utf-8") as datei:
            inhalt = json.load(datei)
        self.faecher = sorted(inhalt.get("faecher", []))
        return self.faecher

    def istGueltigesFach(self, fach: str) -> bool:
        """
        Prüft, ob ein Fach in der Fachliste steht.
        """

        return fach in self.faecher

    def filterGueltigeFaecher(self, faecher: list) -> list:
        """
        Gibt nur die Fächer zurück, die in der Liste stehen.
        """

        return [f for f in faecher if f in self.faecher]

    def anzahlLehrkraefteProFach(self) -> dict:
        """
        Zählt, wie viele angemeldete Lehrkräfte jedes Fach anbieten.

        Rückgabewert:
            Dictionary mit Fach und Anzahl der Lehrkräfte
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
