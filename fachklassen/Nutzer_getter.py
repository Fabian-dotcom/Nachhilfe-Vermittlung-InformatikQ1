
class Benutzer:

    def __init__(self):

        # Allgemeine Daten
        self.id = ""
        self.rolle = ""

        # Person
        self.name = ""
        self.vorname = ""
        self.geburtsdatum = ""
        self.geschlecht = ""

        # Adresse
        self.strasse = ""
        self.hausnummer = ""
        self.plz = ""
        self.ort = ""

        # Kontaktdaten
        self.telefonnummer = ""
        self.email = ""
        self.benachrichtigungsart = ""

        # Suchprofil Schüler
        self.klassenstufe = 0
        self.schultyp = ""
        self.schulname = ""
        self.faecher = []
        self.preisVon = 0
        self.preisBis = 0

        # Angebotsprofile Lehrkraft
        self.angebotsprofile = []

    # Allgemeine Daten

    def holeID(self):
        return self.id

    def holeRolle(self):
        return self.rolle

    # Person

    def holeName(self):
        return self.name

    def holeVorname(self):
        return self.vorname

    def holeGeburtsdatum(self):
        return self.geburtsdatum

    def holeGeschlecht(self):
        return self.geschlecht

    # Adresse

    def holeStrasse(self):
        return self.strasse

    def holeHausnummer(self):
        return self.hausnummer

    def holePlz(self):
        return self.plz

    def holeOrt(self):
        return self.ort

    # Kontaktdaten

    def holeTelefonnummer(self):
        return self.telefonnummer

    def holeEmail(self):
        return self.email

    def holeBenachrichtigungsart(self):
        return self.benachrichtigungsart

    # Suchprofil Schüler

    def holeKlassenstufe(self):
        return self.klassenstufe

    def holeSchultyp(self):
        return self.schultyp

    def holeSchulname(self):
        return self.schulname

    def holeFaecher(self):
        return self.faecher

    def holePreisVon(self):
        return self.preisVon

    def holePreisBis(self):
        return self.preisBis

    # Angebotsprofile Lehrkraft

    def holeAngebotsprofile(self):
        return self.angebotsprofile
        
