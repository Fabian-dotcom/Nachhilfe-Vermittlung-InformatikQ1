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
        from verwaltung.vermittlungsanfragen import Vermittlungsanfragen
        from verwaltung.fachverwaltung import Fachverwaltung
        from verwaltung.nachrichten import Nachrichten
        from verwaltung.mailprogramm import Mailprogramm

        self.datenverwaltung = Datenverwaltung()
        self.suchdienst = Suchdienst(self.datenverwaltung)
        self.lehrkraftdienst = Lehrkraftdienst(self.datenverwaltung)
        self.anfragen = Vermittlungsanfragen(self.datenverwaltung)
        self.nachrichten = Nachrichten(self.datenverwaltung)
        self.fachverwaltung = Fachverwaltung(self.datenverwaltung)
        self.mailprogramm = Mailprogramm()
        self.laden()
        # Jahresprüfung: abgelaufene Lehrkräfte automatisch deaktivieren
        self.lehrkraftdienst.pruefeAlleJaehrlicheZahlung()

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

    def anfrageSenden(self, schuelername: str, lehrkraftname: str, fach: str, nachricht: str = "") -> tuple:
        """
        Sendet eine Vermittlungsanfrage (Schüler -> Lehrkraft).
        """

        return self.anfragen.anfrageSenden(schuelername, lehrkraftname, fach, nachricht)

    def anfrageAnnehmen(self, lehrkraftname: str, anfrage_id: str) -> tuple:
        """
        Lehrkraft nimmt eine Anfrage an.
        """

        return self.anfragen.anfrageAnnehmen(lehrkraftname, anfrage_id)

    def anfrageAblehnen(self, lehrkraftname: str, anfrage_id: str) -> tuple:
        """
        Lehrkraft lehnt eine Anfrage ab.
        """

        return self.anfragen.anfrageAblehnen(lehrkraftname, anfrage_id)

    def kontaktErlaubt(self, schuelername: str, lehrkraftname: str) -> bool:
        """
        Prüft, ob Schüler und Lehrkraft in Kontakt treten dürfen
        (Anfrage angenommen + Schüler hat bezahlt).
        """

        return self.anfragen.istKontaktErlaubt(schuelername, lehrkraftname)

    def schuelerBezahltSetzen(self, schuelername: str, betrag: float = 10.0) -> tuple:
        """
        Schüler bezahlt die Vermittlungsgebühr (Kontaktfreischaltung).
        """

        return self.anfragen.schuelerBezahltSetzen(schuelername, betrag)

    def nachrichtSenden(self, absender: str, empfaenger: str, text: str) -> tuple:
        """
        Sendet eine Chat-Nachricht (Schüler <-> Lehrkraft).
        """

        return self.nachrichten.nachrichtSenden(absender, empfaenger, text)

    def chatVerlauf(self, benutzernameA: str, benutzernameB: str) -> list:
        """
        Gibt den Chat-Verlauf zwischen zwei Nutzern zurück.
        """

        return self.nachrichten.chatVerlauf(benutzernameA, benutzernameB)

    def chatPartner(self, benutzername: str) -> list:
        """
        Gibt alle Chat-Partner des Nutzers zurück.
        """

        return self.nachrichten.chatPartner(benutzername)

    def jahresbeitragBezahlen(self, lehrkraftname: str, betrag: float = 10.0) -> tuple:
        """
        Lehrkraft zahlt den jährlichen Beitrag von 10 Euro (fiktiv).
        """

        return self.lehrkraftdienst.bezahleJahresbeitrag(lehrkraftname, betrag)

    def faecherMitAnzahl(self) -> dict:
        """
        Gibt die Fachliste mit Anzahl der anbietenden Lehrkräfte zurück.
        """

        return self.fachverwaltung.anzahlLehrkraefteProFach()
