"""
Dateiname: suchdienst.py
Autor: Anton Kruppa (Umkreis-Filter), Fabian Bormeister
Version: 1.0

Der Suchdienst vermittelt: Er gleicht Suchprofile von Nachhilfesuchenden
mit Angebotsprofilen von Lehrkräften ab.
"""

from fachklassen.suchprofil import Suchprofil
from fachklassen.angebotsprofil import Angebotsprofil
from verwaltung.geodienst import GeoDienst


class Suchdienst:

    def __init__(self, datenverwaltung):
        """
        Initialisiert den Suchdienst.

        Parameter:
            datenverwaltung: Instanz der Klasse Datenverwaltung
        """

        self.datenverwaltung = datenverwaltung
        self.geodienst = GeoDienst()

    def findeTreffer(self, suchprofil: Suchprofil) -> list:
        """
        Findet alle Angebotsprofile, die zu einem Suchprofil passen.

        Kriterien:
            - Fach ist im Suchprofil enthalten
            - Klassenstufe passt (leere Liste = alle)
            - Schultyp passt (leer = alle)
            - Honorar liegt in der Preisspanne (0 = keine Einschränkung)

        Rückgabewert:
            list: Liste von Treffern mit Lehrkraft- und Profildaten
        """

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
        """
        Prüft, ob ein Angebotsprofil zu einem Suchprofil passt.
        """

        # Fach
        if angebot.fach and suchprofil.faecher and angebot.fach not in suchprofil.faecher:
            return False
        # Klassenstufe (leere Liste = keine Einschränkung)
        if angebot.klassenstufe and suchprofil.klassenstufe:
            if suchprofil.klassenstufe not in angebot.klassenstufe:
                return False
        # Schultyp (leer = keine Einschränkung)
        if angebot.schultyp and suchprofil.schultyp:
            if angebot.schultyp.lower() != suchprofil.schultyp.lower():
                return False
        # Honorar (0 = keine Einschränkung)
        if angebot.honorarBis and suchprofil.preisBis:
            if angebot.honorarVon > suchprofil.preisBis or angebot.honorarBis < suchprofil.preisVon:
                return False
        return True

    def istImUmkreis(self, suchprofil: Suchprofil, lehrkraft_eintrag: dict) -> bool:
        """
        Prüft, ob die Lehrkraft innerhalb des gewünschten Umkreises liegt.
        Kein Umkreis angegeben (0) -> keine Einschränkung.
        """

        plz_schueler = suchprofil.plz
        umkreis = suchprofil.umkreisKm
        if not umkreis:
            return True
        if not plz_schueler:
            # Ohne Schüler-PLZ kann kein Umkreis geprüft werden -> keine Einschränkung
            return True
        plz_lehrkraft = lehrkraft_eintrag.get("person", {}).get("adresse", {}).get("plz", "")
        return self.geodienst.istImUmkreis(plz_schueler, plz_lehrkraft, umkreis)

    def _findeBenutzername(self, eintrag: dict) -> str:
        """
        Findet den Benutzernamen eines Nutzereintrags im Speicher.
        """

        for name, daten in self.datenverwaltung.nutzer.items():
            if daten is eintrag:
                return name
        return ""
