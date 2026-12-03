"""
Dateiname: vermittlung.py
Autor: Fabian Bormeister
Version: 1.0

Enthaelt die Fachklasse Vermittlung. Sie fuehrt die Zuordnung
zwischen Nachhilfesuchenden und Lehrkraeften durch und liefert
die Liste der potenziellen Lehrkraefte.
"""

from fachklassen.lehrkraft import Lehrkraft

class Vermittlung:

    def __init__(self, nutzerVerwaltung):
        """
        Initialisiert die Vermittlung.

        Parameter:
            nutzerVerwaltung (NutzerVerwaltung): Verwaltung aller Nutzer
        """

        self.nutzerVerwaltung = nutzerVerwaltung

    def vergeicheSchuelerLehrkraft(self, schueler, lehrkraft) -> bool:
        """
        Prueft, ob eine einzelne Lehrkraft zum Suchprofil des
        Schuelers passt. Geprueft werden: aktiv (Gebuehr bezahlt),
        Fach, Klassenstufe, Schultyp, Honorarbereich, gewuenschter
        Status und gewuenschtes Geschlecht ("beliebig" passt immer).

        Rueckgabewert:
            bool: True, wenn die Lehrkraft passt
        """

        # Nur aktive (bezahle) Lehrkraefte duerfen gefunden werden
        if not lehrkraft.istAktiv():
            return False

        suchprofil = schueler.holeSuchprofil()

        # Lehrkraft muss mindestens eines der gesuchten Faecher anbieten
        gemeinsamesFach = False
        for angebot in lehrkraft.holeAngebotsprofile():
            if suchprofil.enthaeltFach(angebot.fach):
                gemeinsamesFach = True
        if not gemeinsamesFach:
            return False

        for angebot in lehrkraft.holeAngebotsprofile():

            if not suchprofil.enthaeltFach(angebot.fach):
                continue  # Fach passt nicht, naechstes Angebot pruefen

            if not angebot.klassenstufePasst(suchprofil.klassenstufe):
                continue  # Klassenstufe passt nicht

            if not angebot.schultypPasst(suchprofil.schultyp):
                continue  # Schultyp passt nicht

            if not angebot.honorarBereichPasst(
                    suchprofil.preisVon, suchprofil.preisBis):
                continue  # Honorarbereich passt nicht

            # Fach, Stufe, Schultyp und Preis passen -> Status/Geschlecht
            statusPasst = (
                suchprofil.wunschStatus == "beliebig"
                or suchprofil.wunschStatus == lehrkraft.holeStatus()
            )
            geschlechtPasst = (
                suchprofil.wunschGeschlecht == "beliebig"
                or suchprofil.wunschGeschlecht == lehrkraft.geschlecht
            )

            if statusPasst and geschlechtPasst:
                return True

        return False

    def zuordnen(self, schueler) -> list:
        """
        Liefert die Liste der potenziellen Lehrkraefte fuer einen
        Nachhilfesuchenden. Jeder Eintrag enthaelt Name, Fach und
        die Informationen zur Kontaktaufnahme.

        Rueckgabewert:
            list: Liste mit Eintraegen als Dictionary
        """

        ergebnis = []
        for lehrkraft in self.nutzerVerwaltung.holeAlleLehrkraefte():

            if self.vergeicheSchuelerLehrkraft(schueler, lehrkraft):
                for angebot in lehrkraft.holeAngebotsprofile():
                    if schueler.holeSuchprofil().enthaeltFach(angebot.fach):
                        ergebnis.append({
                            "name": lehrkraft.holeVollstaendigenNamen(),
                            "status": lehrkraft.holeStatus(),
                            "fach": angebot.fach,
                            "honorarVon": angebot.honorarVon,
                            "honorarBis": angebot.honorarBis,
                            "kontaktart": lehrkraft.holeKontaktart(),
                            "kontakt": lehrkraft.email
                            if lehrkraft.holeKontaktart() == "E-Mail"
                            else lehrkraft.telefonnummer
                        })
                        break

        return ergebnis
