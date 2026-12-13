"""
Dateiname: lehrkraftdienst.py
Autor: Fabian Bormeister
Version: 2.0

Der Lehrkraftdienst verwaltet Lehrkräfte: Angebotsprofile anlegen/löschen,
Registrierungs- und Jahreszahlung prüfen und den Status verwalten.

Zahlungsregeln (laut Projektbeschreibung):
- Registrierung kostet 10 Euro (fiktiv) -> erst danach ist die Lehrkraft auffindbar
- Jährlich sind erneut 10 Euro fällig
- Ein Jahr nach dem letzten Zahlungseingang wird die Lehrkraft automatisch
  deaktiviert und ein Schreiben mit Zahlungsaufforderung erstellt
"""

from datetime import date, timedelta

from fachklassen.angebotsprofil import Angebotsprofil
from fachklassen.zahlung import Zahlung


class Lehrkraftdienst:

    JAHRHONORAR = 10.0   # jährliche Zahlung in Euro
    GUELTIGKEIT_TAGE = 365  # Zahlung gilt genau ein Jahr

    def __init__(self, datenverwaltung):
        """
        Initialisiert den Lehrkraftdienst.

        Parameter:
            datenverwaltung: Instanz der Klasse Datenverwaltung
        """

        self.datenverwaltung = datenverwaltung
        self.postausgang = []  # erstellte Schreiben (Zahlungsaufforderung etc.)

    def angebotsprofilHinzufuegen(self, benutzername: str, profil: dict) -> tuple:
        """
        Fügt einer Lehrkraft ein Angebotsprofil hinzu.

        Parameter:
            benutzername: Login-Name der Lehrkraft
            profil: Dict mit fach, klassenstufe, schultyp, honorarVon, honorarBis

        Rückgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        if not eintrag or eintrag.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"

        angebot = Angebotsprofil.ausDict(profil)
        if not angebot.fach:
            return False, "Bitte ein Fach angeben!"
        if angebot.honorarVon < 0 or angebot.honorarBis < angebot.honorarVon:
            return False, "Ungültige Honorarspanne!"

        eintrag.setdefault("angebotsprofile", []).append(angebot.alsDict())
        self.datenverwaltung.speichern()
        return True, "Angebotsprofil hinzugefügt!"

    def angebotsprofilLoeschen(self, benutzername: str, index: int) -> tuple:
        """
        Löscht ein Angebotsprofil einer Lehrkraft.

        Rückgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        if not eintrag or eintrag.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"

        profile = eintrag.get("angebotsprofile", [])
        if 0 <= index < len(profile):
            del profile[index]
            self.datenverwaltung.speichern()
            return True, "Angebotsprofil gelöscht!"
        return False, "Ungültiger Index!"

    def pruefeZahlung(self, benutzername: str) -> bool:
        """
        Prüft, ob die Registrierung der Lehrkraft bezahlt ist
        UND die letzte Zahlung noch gültig ist (max. ein Jahr alt).
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        if not eintrag.get("registrierungBezahlt", False):
            return False
        return self.istZahlungAktuell(eintrag)

    def istZahlungAktuell(self, eintrag: dict) -> bool:
        """
        Prüft, ob die letzte Zahlung weniger als ein Jahr zurückliegt.
        Ohne Zahlungsdatum gilt die Zahlung als abgelaufen.
        """

        zahlung_daten = eintrag.get("zahlung", {})
        if not isinstance(zahlung_daten, dict):
            return False
        datum_text = zahlung_daten.get("datum", "")
        if not datum_text:
            return False
        try:
            letztes_zahlungsdatum = date.fromisoformat(datum_text)
        except ValueError:
            return False
        ablaufdatum = letztes_zahlungsdatum + timedelta(days=self.GUELTIGKEIT_TAGE)
        return date.today() <= ablaufdatum

    def bezahleRegistrierung(self, benutzername: str, betrag: float = JAHRHONORAR) -> tuple:
        """
        Markiert die Registrierungsgebühr (10 Euro, fiktiv) als bezahlt
        und setzt den Status der Lehrkraft auf "aktiv".

        Rückgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        if not eintrag or eintrag.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"

        if eintrag.get("registrierungBezahlt", False):
            return False, "Die Registrierung ist schon bezahlt!"

        return self._zahlungVerbuchen(eintrag, betrag, "Registrierung bezahlt!")

    def bezahleJahresbeitrag(self, benutzername: str, betrag: float = JAHRHONORAR) -> tuple:
        """
        Verbucht die jährliche Zahlung von 10 Euro (fiktiv) und
        verlängert die Gültigkeit um ein weiteres Jahr.

        Rückgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        if not eintrag or eintrag.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"

        if not eintrag.get("registrierungBezahlt", False):
            return False, "Bitte zuerst die Registrierung bezahlen!"

        return self._zahlungVerbuchen(eintrag, betrag, "Jahresbeitrag bezahlt! Wieder aktiv.")

    def _zahlungVerbuchen(self, eintrag: dict, betrag: float, erfolgsmeldung: str) -> tuple:
        """
        Interne Verbuchung einer Zahlung: setzt Zahlungsdaten,
        aktiviert die Lehrkraft und speichert.
        """

        zahlung = Zahlung.ausDict(eintrag.get("zahlung", {}))
        zahlung.betrag = betrag
        zahlung.bezahlen()

        eintrag["zahlung"] = zahlung.alsDict()
        eintrag["registrierungBezahlt"] = True
        eintrag["status"] = "aktiv"
        self.datenverwaltung.speichern()
        return True, erfolgsmeldung

    def pruefeAlleJaehrlicheZahlung(self) -> list:
        """
        Prüft alle Lehrkräfte: Ist ein Jahr nach dem letzten Zahlungseingang
        vergangen, wird die Lehrkraft automatisch deaktiviert und ein
        Schreiben mit Zahlungsaufforderung erstellt.

        Rückgabewert:
            list: Namen der deaktivierten Lehrkräfte
        """

        deaktivierte = []
        for benutzername, eintrag in list(self.datenverwaltung.nutzer.items()):
            if not isinstance(eintrag, dict) or eintrag.get("rolle") != "lehrkraft":
                continue
            if not eintrag.get("registrierungBezahlt", False):
                continue
            if self.istZahlungAktuell(eintrag):
                continue

            # Automatische Deaktivierung + Zahlungsaufforderung
            eintrag["status"] = "inaktiv"
            eintrag["registrierungBezahlt"] = False
            name = eintrag.get("person", {})
            empfaenger = f"{name.get('vorname', '')} {name.get('name', '')}".strip()
            self.erstelleZahlungsaufforderung(benutzername, empfaenger,
                                              eintrag.get("person", {}).get("email", ""))
            deaktivierte.append(benutzername)

        if deaktivierte:
            self.datenverwaltung.speichern()
        return deaktivierte

    def erstelleZahlungsaufforderung(self, benutzername: str, empfaenger: str, email: str):
        """
        Erstellt ein Schreiben mit Zahlungsaufforderung (fiktiver Postausgang).
        Wird von pruefeAlleJaehrlicheZahlung automatisch aufgerufen.
        """

        schreiben = {
            "an": benutzername,
            "empfaenger": empfaenger,
            "email": email,
            "betreff": "Zahlungsaufforderung - Nachhilfe-Vermittlung SORGENLOS",
            "text": (f"Sehr geehrte/r {empfaenger},\n\n"
                     "ein Jahr nach Ihrem letzten Zahlungseingang ist Ihr Profil "
                     "automatisch deaktiviert worden. Um wieder als Lehrkraft "
                     "auffindbar zu sein, überweisen Sie bitte 10 Euro "
                     "(jährliche Gebühr).\n\nMit freundlichen Grüßen\n"
                     "Ihr SORGENLOS-Team"),
            "datum": date.today().isoformat()
        }
        self.postausgang.append(schreiben)
        print(f"[MAIL-PROGRAMM] Zahlungsaufforderung erstellt für {empfaenger} ({email})")
        return schreiben

    def holeAlleAngebote(self) -> list:
        """
        Gibt alle Angebotsprofile aller Lehrkräfte zurück
        (z. B. für eine Übersichtsseite).
        """

        angebote = []
        for lehrkraft in self.datenverwaltung.alleLehrkraefte():
            for profil in lehrkraft.get("angebotsprofile", []):
                angebote.append({
                    "lehrkraft": lehrkraft.get("person", {}).get("vorname", "") + " "
                                 + lehrkraft.get("person", {}).get("name", ""),
                    "profil": profil
                })
        return angebote
