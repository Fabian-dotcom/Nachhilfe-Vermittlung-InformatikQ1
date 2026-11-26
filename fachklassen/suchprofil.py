class Vergleich:

    def vergleichen(self, Schüler, Lehrkraft):
        
        if Schüler.holeFach() == Lehrkraft.holeFach():
            
            if Schüler.holeKlassenstufe() == Lehrkraft.holeKlassenstufe():
                
                if self.zeitraumvergleich(Schüler, Lehrkraft):
                      return True

        return False

    def zeitraumvergleich(self, Schüler, Lehrkraft):
        if Schüler.holeStartdatum() >= Lehrkraft.holeStartdatum():
            return True
        else:
            return False
