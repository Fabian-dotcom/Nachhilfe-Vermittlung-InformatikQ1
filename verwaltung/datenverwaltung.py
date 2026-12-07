"""
Dateiname: datenverwaltung.py
Autor: Fabian Bormeister
Version: 1.0

Lädt und speichert alle Nutzerdaten (users.json) im Arbeitsspeicher.
Die JSON-Struktur bleibt identisch zur bisherigen Struktur, damit die
bestehende Website ohne Datenmigration weiterarbeitet.
"""

import json
import os

# Datei liegt im Projektordner daten/users.json
DATEI = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "daten",
    "users.json"
)


class Datenverwaltung:

    def __init__(self, dateipfad: str = None):
        """
        Initialisiert die Datenverwaltung mit leerem Speicher.
        """

        self.dateipfad = dateipfad or DATEI
        self.nutzer = {}

    # ---------- Persistenz ----------

    def laden(self) -> dict:
        """
        Lädt die users.json komplett in den Arbeitsspeicher.
        Erstellt eine leere Datei, falls sie nicht existiert.

        Rückgabewert:
            dict: Alle Nutzer (Schlüssel = Benutzername)
        """

        if not os.path.exists(self.dateipfad):
            os.makedirs(os.path.dirname(self.dateipfad), exist_ok=True)
            with open(self.dateipfad, "w", encoding="utf-8") as datei:
                json.dump({}, datei)
        try:
            with open(self.dateipfad, "r", encoding="utf-8") as datei:
                inhalt = datei.read().strip()
                self.nutzer = json.loads(inhalt) if inhalt else {}
        except (json.JSONDecodeError, OSError):
            self.nutzer = {}
        return self.nutzer

    def speichern(self):
        """
        Schreibt den Arbeitsspeicher zurück in die users.json.
        """

        with open(self.dateipfad, "w", encoding="utf-8") as datei:
            json.dump(self.nutzer, datei, indent=4, ensure_ascii=False)

    # ---------- Arbeitsspeicher-Operationen ----------

    def hinzufuegen(self, benutzername: str, eintrag: dict) -> bool:
        """
        Fügt einen Nutzer hinzu, falls der Name frei ist.
        """

        if self.existiert(benutzername):
            return False
        self.nutzer[benutzername] = eintrag
        self.speichern()
        return True

    def hole(self, benutzername: str) -> dict:
        """
        Gibt die Daten eines Nutzers zurück (oder ein leeres dict).
        Interne Strukturen wie "anfragen" werden nicht als Nutzer betrachtet.
        """

        eintrag = self.nutzer.get(benutzername, {})
        if not isinstance(eintrag, dict):
            return {}
        return eintrag

    def existiert(self, benutzername: str) -> bool:
        """
        Prüft, ob ein Benutzername vergeben ist.
        """

        return isinstance(self.nutzer.get(benutzername), dict)

    def alleLehrkraefte(self) -> list:
        """
        Gibt alle Nutzer mit der Rolle "lehrkraft" zurück.
        """

        return [
            eintrag for eintrag in self.nutzer.values()
            if isinstance(eintrag, dict) and eintrag.get("rolle") == "lehrkraft"
        ]
