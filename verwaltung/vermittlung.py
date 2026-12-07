"""
Dateiname: vermittlung.py
Autor: Fabian Bormeister
Version: 1.0

Die Vermittlung ist die zentrale Steuerungsklasse der Verwaltungsschicht.
Sie bündelt Datenverwaltung, Suchdienst und Lehrkraftdienst und ist die
einzige Schnittstelle, die die GUI aufrufen muss.
"""


class Vermittlung:

    def __init__(self):
        """
        Initialisiert die Vermittlung und lädt die Daten.
        """

        from verwaltung.datenverwaltung import Datenverwaltung
        from verwaltung.suchdienst import Suchdienst
        from verwaltung.lehrkraftdienst import Lehrkraftdienst

        self.datenverwaltung = Datenverwaltung()
        self.suchdienst = Suchdienst(self.datenverwaltung)
        self.lehrkraftdienst = Lehrkraftdienst(self.datenverwaltung)
        self.laden()

    def laden(self) -> dict:
        """
        Lädt alle Nutzerdaten in den Arbeitsspeicher.
        """

        return self.datenverwaltung.laden()

    def registrieren(self, benutzername: str, eintrag: dict) -> bool:
        """
        Legt einen neuen Nutzer an (Rolle schueler oder lehrkraft).

        Rückgabewert:
            bool: True wenn erfolgreich angelegt
        """

        return self.datenverwaltung.hinzufuegen(benutzername, eintrag)

    def holeNutzer(self, benutzername: str) -> dict:
        """
        Gibt die Daten eines Nutzers zurück.
        """

        return self.datenverwaltung.hole(benutzername)

    def findeTreffer(self, suchprofil_daten: dict) -> list:
        """
        Findet Lehrkräfte zu einem Suchprofil (dict-Struktur wie users.json).
        """

        from fachklassen.suchprofil import Suchprofil
        suchprofil = Suchprofil.ausDict(suchprofil_daten)
        return self.suchdienst.findeTreffer(suchprofil)
