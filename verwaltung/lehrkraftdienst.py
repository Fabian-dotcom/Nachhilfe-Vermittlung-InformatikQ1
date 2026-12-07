"""
Dateiname: lehrkraftdienst.py
Autor: Fabian Bormeister
Version: 1.0

Der Lehrkraftdienst verwaltet Lehrkräfte: Angebotsprofile anlegen/löschen,
Registrierungszahlung prüfen und Status verwalten.
"""

from fachklassen.angebotsprofil import Angebotsprofil
from fachklassen.zahlung import Zahlung


class Lehrkraftdienst:

    def __init__(self, datenverwaltung):
        """
        Initialisiert den Lehrkraftdienst.

        Parameter:
            datenverwaltung: Instanz der Klasse Datenverwaltung
        """

        self.datenverwaltung = datenverwaltung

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
        Prüft, ob die Registrierung der Lehrkraft bezahlt ist.
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        return bool(eintrag.get("registrierungBezahlt", False))

    def bezahleRegistrierung(self, benutzername: str, betrag: float = 25.0) -> tuple:
        """
        Markiert die Registrierungsgebühr als bezahlt
        und setzt den Status der Lehrkraft auf "aktiv".

        Rückgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        eintrag = self.datenverwaltung.hole(benutzername)
        if not eintrag or eintrag.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"

        zahlung = Zahlung.ausDict(eintrag.get("zahlung", {}))
        zahlung.betrag = betrag
        zahlung.bezahlen()

        eintrag["zahlung"] = zahlung.alsDict()
        eintrag["registrierungBezahlt"] = True
        eintrag["status"] = "aktiv"
        self.datenverwaltung.speichern()
        return True, "Registrierung bezahlt!"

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
