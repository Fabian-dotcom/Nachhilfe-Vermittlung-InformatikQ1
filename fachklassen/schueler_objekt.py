
class schüler:
    def __init__(self):
        self.Name = ""
        self.Vorname = ""
        self.Geburtsdatum = ""
        self.Geschlecht = ""
        self.Addresse = ""
        self.Telefonnummer = ""
        self.Email = ""
        self.Art_der_Benachrichtigung = 0               # 1 = email, 2 = telefon, 3 = post (gui dropdown)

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
