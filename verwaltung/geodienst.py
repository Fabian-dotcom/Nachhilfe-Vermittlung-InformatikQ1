"""
Dateiname: geodienst.py
Autor: Fabian Bormeister
Version: 1.0

Der Geo-Dienst berechnet die Entfernung zwischen zwei Postleitzahlen.
Dafür werden gespeicherte Koordinaten verwendet.
Die Entfernung wird als Luftlinie in Kilometern berechnet.

Wenn eine PLZ nicht bekannt ist, wird None zurückgegeben.
In diesem Fall wird der Ort bei der Umkreissuche nicht ausgeschlossen.
"""

import math

# Näherungskoordinaten ausgewählter deutscher Städte/Regionen (Lat, Lon)
PLZ_KATALOG = {
    "10115": (52.5323, 13.3847),  # Berlin Mitte
    "20095": (53.5503, 10.0006),  # Hamburg
    "80331": (48.1354, 11.5723),  # München
    "50667": (50.9413, 6.9583),   # Köln
    "70173": (48.7784, 9.1800),   # Stuttgart
    "01067": (51.0517, 13.7383),  # Dresden
    "04109": (51.3397, 12.3731),  # Leipzig
    "60311": (50.1120, 8.6833),   # Frankfurt am Main
    "44135": (51.5136, 7.4653),   # Dortmund
    "30159": (52.3745, 9.7386),   # Hannover
    "45127": (51.4344, 7.0054),   # Essen
    "40213": (51.2254, 6.7763),   # Düsseldorf
    "48143": (51.9607, 7.6261),   # Münster
    "79098": (47.9978, 7.8423),   # Freiburg
    "24103": (54.3233, 10.1394),  # Kiel
    "28195": (53.0764, 8.8082),   # Bremen
    "01127": (51.0725, 13.7211),  # Dresden Neustadt
    "04277": (51.3128, 12.3736),  # Leipzig Süd
    "80798": (48.1565, 11.5689),  # München Schwabing
    "50823": (50.9470, 6.9385),   # Köln Ehrenfeld
}

#  PLZ-Bereiche regional grob zuordnen (1. Stelle der PLZ)
# -> Ersatzkoordinaten, wenn die exakte PLZ nicht im Katalog liegt.
REGIONS_ZENTREN = {
    "1": PLZ_KATALOG["10115"],  # Nord/Ost -> Berlin
    "2": PLZ_KATALOG["20095"],  # Nord -> Hamburg
    "3": PLZ_KATALOG["30159"],  # Nordwest -> Hannover
    "4": PLZ_KATALOG["44135"],  # West -> Dortmund
    "5": PLZ_KATALOG["50667"],  # West -> Köln
    "6": PLZ_KATALOG["60311"],  # Mitte -> Frankfurt
    "7": PLZ_KATALOG["70173"],  # Südwest -> Stuttgart
    "8": PLZ_KATALOG["80331"],  # Süd -> München
    "9": PLZ_KATALOG["04109"],  # Südost -> Leipzig
}


class GeoDienst:
    """Berechnet Entfernungen zwischen Postleitzahlen (Umkreissuche)."""

    ERD_RADIUS_KM = 6371.0

    def holeKoordinaten(self, plz: str):
        """
        Gibt die Koordinaten einer PLZ zurück.
        Wenn sie unbekannt ist, wird None zurückgegeben.
        """

        plz = (plz or "").strip()
        if plz in PLZ_KATALOG:
            return PLZ_KATALOG[plz]
        # Regionales Ersatzzentrum anhand der ersten Ziffer
        zentrum = REGIONS_ZENTREN.get(plz[:1])
        if zentrum:
            return zentrum
        return None

    def entfernungKm(self, plz_a: str, plz_b: str):
        """
        Berechnet die Entfernung zwischen zwei PLZ in Kilometern.
        Wenn eine PLZ unbekannt ist, wird None zurückgegeben.
        """

        koordinaten_a = self.holeKoordinaten(plz_a)
        koordinaten_b = self.holeKoordinaten(plz_b)
        if koordinaten_a is None or koordinaten_b is None:
            return None
        return self._entfernungKoordinaten(koordinaten_a, koordinaten_b)

    def istImUmkreis(self, plz_zentrum: str, plz_ziel: str, umkreis_km: float) -> bool:
        """
        Prüft, ob eine PLZ innerhalb des angegebenen Umkreises liegt.
        Wenn die Entfernung unbekannt ist, wird True zurückgegeben.
        """

        if not umkreis_km or umkreis_km <= 0:
            return True
        entfernung = self.entfernungKm(plz_zentrum, plz_ziel)
        if entfernung is None:
            return True
        return entfernung <= float(umkreis_km)

    def _entfernungKoordinaten(self, a: tuple, b: tuple) -> float:
        """
        Berechnet die Entfernung zwischen zwei Koordinaten.
        Dafür wird die Haversine-Formel verwendet (siehe Dokumentation).
        """

        lat1, lon1 = math.radians(a[0]), math.radians(a[1])
        lat2, lon2 = math.radians(b[0]), math.radians(b[1])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a_wert = (math.sin(dlat / 2) ** 2
                  + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2)
        return 2 * self.ERD_RADIUS_KM * math.asin(math.sqrt(a_wert))
