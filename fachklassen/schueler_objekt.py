
class Schüler:
    def __init__(self):
        self.Name = ""
        self.Vorname = ""
        self.Geburtsdatum = ""
        self.Geschlecht = ""
        self.Addresse = ""
        self.Telefonnummer = ""
        self.Email = ""
        self.ArtBenachrichtigung = 0               # 1 = email, 2 = telefon, 3 = post (gui dropdown)
        self.Schulname = ""
        # zu vergleichende nachhilfe daten vom schüler:
        self.Fach = ""
        self.Klassenstufe = ""
        self.Startdatum = ""
        self.Enddatum =  ""
        self.Preis = ""

    def holeSchulname(self):
        return self.Schulname

    def setzeSchulname(self,s):
        self.Schulname = s

    def holeFach(self):
        return self.Fach

    def setzeFach(self, f):
        self.Fach = f

    def holeKlassenstufe(self):
        return self.Klassenstufe

    def setzeKlassenstufe(self, k):
        self.Klassenstufe = k

    def holeStartatum(self):
        return self.Startdatum

    def setzeStartdatum(self, s):
        self.Startdatum = s
        
    def holeEnddatum(self):
        return self.Enddatum

    def setzeEnddatum(self, e):
        self.Enddatum = e
        
    def holePreis(self):
        return self.Preis

    def setzePreis(self, p):
        self.Preis = p

    def holeName(self):
        return self.Name

    def setzeName(self,n):
        self.Name = n

    def holeVorname(self):
        return self.Vorname

    def setzeVorname(self,v):
        self.Vorname = v

    def holeGeburtsdatum(self):
        return self.Geburtsdatum

    def setzeGeburtsdatum(self,g):
        self.Geburtsdatum = g

    def holeGeschlecht(self):
        return self.Geschlecht

    def setzeGeschlecht(self,g):
        self.Geschlecht = g

    def holeAddresse(self):
        return self.Addresse

    def setzeAddresse(self,a):
        self.Addresse = a

    def holeTelefonnummer(self):
        return self.Telefonnummer

    def setzeTelefonnummer(self,t):
        self.Telefonnummer =t

    def holeEmail(self):
        return self.Email

    def setzeEmail(self,e ):
        self.Email =e

    def holeArtBenachrichtigung(self):
        return self.ArtBenachrichtigung

    def setzeArtBenachrichtigung(self,b):
        self.ArtBenachrichtigung =b
        
