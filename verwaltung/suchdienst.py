"""
Dateiname: suchdienst.py
Autor: Anton Kruppa (Umkreis-Filter), Fabian Bormeister
Version: 1.0

Der Suchdienst vergleicht Suchprofile von Nachhilfesuchenden
mit den Angebotsprofilen von Lehrkräften.
"""

from fachklassen.suchprofil import Suchprofil
from fachklassen.angebotsprofil import Angebotsprofil
from verwaltung.geodienst import GeoDienst


class Suchdienst:

    def __init__(self, datenverwaltung):
        """Initialisiert den Suchdienst."""

        self.datenverwaltung = datenverwaltung
        self.geodienst = GeoDienst()

    def findeTreffer(self, suchprofil: Suchprofil) -> list:
        """Sucht passende Angebote und gibt die Treffer zurück."""

        treffer = []
        for lehrkraft in self.datenverwaltung.alleLehrkraefte():
            for profil_daten in lehrkraft.get("angebotsprofile", []):
                profil = Angebotsprofil.ausDict(profil_daten)
                if self.istTreffer(suchprofil, profil) and self.istImUmkreis(suchprofil, lehrkraft):
                    treffer.append({
                        "benutzername": self._findeBenutzername(lehrkraft),
                        "lehrkraft": lehrkraft.get("person", {}).get("vorname", "") + " "
                                     + lehrkraft.get("person", {}).get("name", ""),
                        "kontaktart": lehrkraft.get("kontaktart", 0),
                        "profil": profil.alsDict()
                    })
        return treffer

    def istTreffer(self, suchprofil: Suchprofil, angebot: Angebotsprofil) -> bool:
        """Prüft, ob ein Angebot zu den Suchkriterien passt."""

        # Fach
        if angebot.fach and suchprofil.faecher and angebot.fach not in suchprofil.faecher:
            return False
        # Klassenstufe
        if angebot.klassenstufe and suchprofil.klassenstufe:
            if suchprofil.klassenstufe not in angebot.klassenstufe:
                return False
        # Schultyp
        if angebot.schultyp and suchprofil.schultyp:
            if angebot.schultyp.lower() != suchprofil.schultyp.lower():
                return False
        # Honorar
        if angebot.honorarBis and suchprofil.preisBis:
            if angebot.honorarVon > suchprofil.preisBis or angebot.honorarBis < suchprofil.preisVon:
                return False
        return True

    def istImUmkreis(self, suchprofil: Suchprofil, lehrkraft_eintrag: dict) -> bool:
        """Prüft, ob die Lehrkraft im gewünschten Umkreis liegt."""

        plz_schueler = suchprofil.plz
        umkreis = suchprofil.umkreisKm
        if not umkreis:
            return True
        if not plz_schueler:
            # Ohne Schüler-PLZ wird der Umkreis nicht geprüft
            return True
        plz_lehrkraft = lehrkraft_eintrag.get("person", {}).get("adresse", {}).get("plz", "")
        return self.geodienst.istImUmkreis(plz_schueler, plz_lehrkraft, umkreis)

    def _findeBenutzername(self, eintrag: dict) -> str:
        """Sucht den Benutzernamen zu einem Nutzereintrag."""

        for name, daten in self.datenverwaltung.nutzer.items():
            if daten is eintrag:
                return name
        return ""
