"""
Dateiname: vermittlung.py
Autor: Fabian Bormeister
Version: 1.0

Zentrale Klasse der Verwaltung.
Verbindet die verschiedenen Dienste und stellt ihre Funktionen bereit.
"""


class Vermittlung:

    def __init__(self):
        """Initialisiert die Verwaltung und lädt die Daten."""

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

        # Abgelaufene Zahlungen prüfen und Lehrkräfte deaktivieren
        self.lehrkraftdienst.pruefeAlleJaehrlicheZahlung()

    def laden(self) -> dict:
        """Lädt die Nutzerdaten in den Arbeitsspeicher."""

        return self.datenverwaltung.laden()

    def registrieren(self, benutzername: str, eintrag: dict) -> bool:
        """Legt einen neuen Nutzer an."""

        return self.datenverwaltung.hinzufuegen(benutzername, eintrag)

    def holeNutzer(self, benutzername: str) -> dict:
        """Gibt die Daten eines Nutzers zurück."""

        return self.datenverwaltung.hole(benutzername)

    def findeTreffer(self, suchprofil_daten: dict) -> list:
        """Sucht passende Lehrkräfte zu einem Suchprofil."""

        from fachklassen.suchprofil import Suchprofil

        suchprofil = Suchprofil.ausDict(suchprofil_daten)
        return self.suchdienst.findeTreffer(suchprofil)

    def anfrageSenden(self, schuelername: str, lehrkraftname: str, fach: str, nachricht: str = "") -> tuple:
        """Sendet eine Anfrage von einem Schüler an eine Lehrkraft."""

        return self.anfragen.anfrageSenden(schuelername, lehrkraftname, fach, nachricht)

    def anfrageAnnehmen(self, lehrkraftname: str, anfrage_id: str) -> tuple:
        """Eine Lehrkraft nimmt eine Anfrage an."""

        return self.anfragen.anfrageAnnehmen(lehrkraftname, anfrage_id)

    def anfrageAblehnen(self, lehrkraftname: str, anfrage_id: str) -> tuple:
        """Eine Lehrkraft lehnt eine Anfrage ab."""

        return self.anfragen.anfrageAblehnen(lehrkraftname, anfrage_id)

    def kontaktErlaubt(self, schuelername: str, lehrkraftname: str) -> bool:
        """Prüft, ob die Kontaktdaten freigeschaltet sind."""

        return self.anfragen.istKontaktErlaubt(schuelername, lehrkraftname)

    def schuelerBezahltSetzen(self, schuelername: str, betrag: float = 10.0) -> tuple:
        """Verarbeitet die Zahlung des Schülers."""

        return self.anfragen.schuelerBezahltSetzen(schuelername, betrag)

    def nachrichtSenden(self, absender: str, empfaenger: str, text: str) -> tuple:
        """Sendet eine Nachricht zwischen zwei Nutzern."""

        return self.nachrichten.nachrichtSenden(absender, empfaenger, text)

    def chatVerlauf(self, benutzernameA: str, benutzernameB: str) -> list:
        """Gibt den Chatverlauf zwischen zwei Nutzern zurück."""

        return self.nachrichten.chatVerlauf(benutzernameA, benutzernameB)

    def chatPartner(self, benutzername: str) -> list:
        """Gibt alle Chat-Partner eines Nutzers zurück."""

        return self.nachrichten.chatPartner(benutzername)

    def jahresbeitragBezahlen(self, lehrkraftname: str, betrag: float = 10.0) -> tuple:
        """Verarbeitet die jährliche Zahlung einer Lehrkraft."""

        return self.lehrkraftdienst.bezahleJahresbeitrag(lehrkraftname, betrag)

    def faecherMitAnzahl(self) -> dict:
        """Gibt alle Fächer mit der Anzahl der anbietenden Lehrkräfte zurück."""

        return self.fachverwaltung.anzahlLehrkraefteProFach()
