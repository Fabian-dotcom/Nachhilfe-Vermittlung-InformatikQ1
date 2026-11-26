class Vergleich:

    def vergleichen(self, Schüler, Lehrkraft):
        passendeLehrer = []
        if Schüler.holeFach() == Lehrkraft.holeFach():
            
            if Schüler.holeKlassenstufe() == Lehrkraft.holeKlassenstufe():
                
                if self.zeitraumvergleich(Schüler, Lehrkraft):
                      passendeLehrer.append(Lehrkraft)

        return False

    def zeitraumvergleich(self, Schüler, Lehrkraft):
        if Schüler.holeStartdatum() >= Lehrkraft.holeStartdatum():
            return True
        else:
            return False

    def Benachrichtigung(self, Schüler):
        if Schüler.holeArtBenachrichtigung() == 1:
            #emailSenden

        elif Schüler.holeArtBenachrichtigung() == 2:
           #telefonieren

        elif Schüler.holeArtBenachrichtigung() == 3:
            #briefErstellen


            
        
