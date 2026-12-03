class Zahlung:

    def __init__(self):
        self.Betrag = 10.00
        self.Bezahlt = False

    def zahlungDurchfuehren(self, betrag):
        if betrag == self.Betrag:
            self.Bezahlt = True
            return True
        return False

    def zahlungPruefen(self):
        return self.Bezahlt

    def holeBetrag(self):
        return self.Betrag
