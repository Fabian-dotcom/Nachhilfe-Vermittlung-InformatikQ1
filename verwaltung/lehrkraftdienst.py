"""
Dateiname: lehrkraftdienst.py
Autor: Fabian Bormeister
Version: 2.0

Der Lehrkraftdienst verwaltet die Lehrkräfte.
Er kann Angebotsprofile hinzufügen und löschen.
Außerdem prüft er die Zahlungen und aktiviert oder deaktiviert Lehrkräfte.

Die Registrierung kostet einmalig 10 Euro.
Danach muss jedes Jahr erneut bezahlt werden.
Wird nicht rechtzeitig bezahlt, wird die Lehrkraft deaktiviert
und erhält eine Zahlungsaufforderung.
"""

from datetime import date, timedelta

from fachklassen.angebotsprofil import Angebotsprofil
from fachklassen.zahlung import Zahlung


class Lehrkraftdienst:

    JAHRHONORAR = 10.0   # jährliche Zahlung in Euro
    GUELTIGKEIT_TAGE = 365  # Zahlung gilt genau ein Jahr

    def __init__(self, datenverwaltung):
        """
        Erstellt den Lehrkraftdienst.

        Parameter:
            datenverwaltung: Speichert und verwaltet die Nutzerdaten.
        """

        self.datenverwaltung = datenverwaltung
        self.postausgang = []  # erstellte Schreiben (Zahlungsaufforderung etc.)

    def angebotsprofilHinzufuegen(self, benutzername: str, profil: dict) -> tuple:
        """
         Fügt einer Lehrkraft ein neues Angebotsprofil hinzu.

        Parameter:
            benutzername: Benutzername der Lehrkraft
            profil: Daten des neuen Angebots

        Rückgabewert:
            Erfolg oder Fehlermeldung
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
            Erfolg oder Fehlermeldung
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
        Prüft, ob die Registrierung bezahlt wurde
        und die letzte Zahlung noch gültig ist.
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
        Speichert die bezahlte Registrierungsgebühr
        und aktiviert die Lehrkraft.

        Rückgabewert:
            Erfolg oder Fehlermeldung
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        if not eintrag or eintrag.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"

        if eintrag.get("registrierungBezahlt", False):
            return False, "Die Registrierung ist schon bezahlt!"

        return self._zahlungVerbuchen(eintrag, betrag, "Registrierung bezahlt!")

    def bezahleJahresbeitrag(self, benutzername: str, betrag: float = JAHRHONORAR) -> tuple:
        """
        Speichert die jährliche Zahlung und verlängert
        die Gültigkeit der Lehrkraft um ein weiteres Jahr.

        Rückgabewert:
            Erfolg oder Fehlermeldung
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        if not eintrag or eintrag.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"

        if not eintrag.get("registrierungBezahlt", False):
            return False, "Bitte zuerst die Registrierung bezahlen!"

        return self._zahlungVerbuchen(eintrag, betrag, "Jahresbeitrag bezahlt! Wieder aktiv.")

    def _zahlungVerbuchen(self, eintrag: dict, betrag: float, erfolgsmeldung: str) -> tuple:
        """
        Speichert die Zahlung und aktiviert die Lehrkraft.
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
        Prüft alle Lehrkräfte auf abgelaufene Zahlungen.
        Nicht bezahlende Lehrkräfte werden deaktiviert und erhalten
        eine Zahlungsaufforderung.

        Rückgabewert:
            Liste der deaktivierten Lehrkräfte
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
        Erstellt eine Zahlungsaufforderung und speichert sie im Postausgang.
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
        Gibt alle Angebotsprofile aller Lehrkräfte zurück.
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
