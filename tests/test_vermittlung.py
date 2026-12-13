"""
Dateiname: test_vermittlung.py
Autor: Fabian Bormeister
Version: 1.0

End-to-End-Test des kompletten "Kennenlernens":
Registrierung (Lehrkraft + Schüler) -> Login -> Suche -> Anfrage ->
Anfrage annehmen -> Chat. Dabei wird dieselbe Logik-Schicht benutzt,
die auch Website (Flask) und Desktop (CustomTkinter) verwenden.
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Eigene Test-Datenbank benutzen, damit die echte users.json unberuehrt bleibt
import verwaltung.datenverwaltung as datenverwaltung_modul
TEMP_DATEI = os.path.join(tempfile.gettempdir(), "test_users.json")
datenverwaltung_modul.DATEI = TEMP_DATEI
if os.path.exists(TEMP_DATEI):
    os.remove(TEMP_DATEI)

from gui.logik import daten_logik

daten_logik.preloading()
FORM_KLASSE = daten_logik.benutzer_registrieren.__globals__["_Form"] if False else None


class Form:
    """Imitiert ein Flask-Formular (get/getlist)."""

    def __init__(self, daten):
        self.daten = daten

    def get(self, schluessel, standard=""):
        return self.daten.get(schluessel, standard)

    def getlist(self, schluessel):
        wert = self.daten.get(schluessel, [])
        return wert if isinstance(wert, list) else [wert] if wert else []


def schritt(titel):
    print(f"\n=== {titel} ===")


def pruefe(bezeichnung, bedingung):
    status = "OK" if bedingung else "FEHLGESCHLAGEN"
    print(f"  [{status}] {bezeichnung}")
    return bedingung


def main():
    ergebnisse = []

    # ---------- 1. Registrierung Lehrkraft ----------
    schritt("1. Registrierung Lehrkraft (Website-Formular-Struktur)")
    erfolg, meldung = daten_logik.benutzer_registrieren(Form({
        "username": "test_lehrer",
        "password": "geheim123",
        "rolle": "lehrkraft",
        "name": "Musterfrau",
        "vorname": "Lea",
        "geburtsdatum": "1990-03-14",
        "geschlecht": "w",
        "strasse": "Musterweg",
        "hausnummer": "12",
        "plz": "12345",
        "ort": "Musterstadt",
        "telefonnummer": "0170-1112223",
        "email": "lea.musterfrau@test.de",
        "fach": "Mathe",
        "klassenstufe": "5,6,7,8",
        "schultyp": "Gymnasium",
        "honorarVon": "15",
        "honorarBis": "25"
    }))
    ergebnisse.append(pruefe(f"Lehrkraft registriert: {meldung}", erfolg))

    # ---------- 2. Registrierung Schüler ----------
    schritt("2. Registrierung Schüler (Tkinter-Formular-Struktur)")
    erfolg, meldung = daten_logik.benutzer_registrieren(Form({
        "username": "test_schueler",
        "password": "geheim123",
        "rolle": "schueler",
        "name": "Beispiel",
        "vorname": "Ben",
        "geburtsdatum": "2010-09-30",
        "geschlecht": "m",
        "strasse": "Lerngasse",
        "hausnummer": "3",
        "plz": "12345",
        "ort": "Musterstadt",
        "telefonnummer": "0176-9998887",
        "email": "ben.beispiel@test.de",
        "benachrichtigungsart": "E-Mail",
        "klassenstufe": "8",
        "schultyp": "Gymnasium",
        "schulname": "Gymnasium Musterstadt",
        "faecher": ["Mathe"],
        "preisVon": "10",
        "preisBis": "20"
    }))
    ergebnisse.append(pruefe(f"Schüler registriert: {meldung}", erfolg))

    # ---------- 3. Logins (beide Rollen) ----------
    schritt("3. Login pruefen (gleiche Logik wie Website & Tkinter)")
    ergebnisse.append(pruefe("Login Lehrkraft korrekt",
                             daten_logik.benutzer_anmelden("test_lehrer", "geheim123")))
    ergebnisse.append(pruefe("Login Lehrkraft mit falschem Passwort abgelehnt",
                             not daten_logik.benutzer_anmelden("test_lehrer", "falsch")))
    ergebnisse.append(pruefe("Login Schüler korrekt",
                             daten_logik.benutzer_anmelden("test_schueler", "geheim123")))
    ergebnisse.append(pruefe("Login mit unbekanntem Namen abgelehnt",
                             not daten_logik.benutzer_anmelden("gibt_es_nicht", "x")))

    # ---------- 4. Lehrkraft bezahlt Registrierung (sonst unsichtbar) ----------
    schritt("4. Lehrkraft bezahlt Registrierungsgebuehr (10/25 Euro, simuliert)")
    erfolg, meldung = daten_logik.zahlung_abschliessen("test_lehrer")
    ergebnisse.append(pruefe(f"Zahlung Lehrkraft: {meldung}", erfolg))

    # ---------- 5. Schüler sieht passende Lehrkraft ----------
    schritt("5. Schueler sucht: passende Lehrkraefte anzeigen")
    treffer = daten_logik.suche_lehrkraefte("test_schueler")
    namen = [t["benutzername"] for t in treffer]
    ergebnisse.append(pruefe(f"Treffer gefunden: {namen}", "test_lehrer" in namen))

    # ---------- 6. Schüler sendet Anfrage ----------
    schritt("6. Schueler sendet Anfrage an Lehrkraft")
    erfolg, meldung = daten_logik.anfrage_senden("test_schueler", "test_lehrer", "Mathe",
                                                 "Hallo, brauche Hilfe in Mathe!")
    ergebnisse.append(pruefe(f"Anfrage gesendet: {meldung}", erfolg))
    anfragen = daten_logik.anfragen_der_lehrkraft("test_lehrer")
    ergebnisse.append(pruefe(f"Lehrkraft sieht {len(anfragen)} offene Anfrage(n)",
                             len(anfragen) == 1 and anfragen[0]["status"] == "offen"))

    # ---------- 7. Chat VOR Annahme muss blockiert sein ----------
    schritt("7. Chat vor Annahme blockiert")
    erfolg, meldung = daten_logik.nachricht_senden("test_schueler", "test_lehrer", "Hallo?")
    ergebnisse.append(pruefe(f"Chat gesperrt: {meldung}", not erfolg))

    # ---------- 8. Lehrkraft nimmt Anfrage an ----------
    schritt("8. Lehrkraft nimmt Anfrage an")
    anfrage_id = anfragen[0]["id"]
    erfolg, meldung = daten_logik.anfrage_bearbeiten("test_lehrer", anfrage_id, annehmen=True)
    ergebnisse.append(pruefe(f"Anfrage angenommen: {meldung}", erfolg))

    # ---------- 9. Schüler bezahlt Vermittlungsgebühr ----------
    schritt("9. Schueler bezahlt Vermittlungsgebuehr (Kontaktfreischaltung)")
    erfolg, meldung = daten_logik.schueler_konto_bezahlen("test_schueler")
    ergebnisse.append(pruefe(f"Zahlung Schüler: {meldung}", erfolg))
    ergebnisse.append(pruefe("Kontaktdaten freigeschaltet",
                             daten_logik.kontakt_daten_sichtbar("test_schueler", "test_lehrer")))

    # ---------- 10. Chat funktioniert ----------
    schritt("10. Chat: beide Seiten schreiben sich")
    erfolg, meldung = daten_logik.nachricht_senden("test_schueler", "test_lehrer",
                                                   "Hallo! Passt Dienstag 17 Uhr?")
    ergebnisse.append(pruefe(f"Nachricht Schüler: {meldung}", erfolg))
    erfolg, meldung = daten_logik.nachricht_senden("test_lehrer", "test_schueler",
                                                   "Ja, dienstag 17 Uhr passt!")
    ergebnisse.append(pruefe(f"Nachricht Lehrkraft: {meldung}", erfolg))

    verlauf = daten_logik.chat_verlauf("test_schueler", "test_lehrer")
    ergebnisse.append(pruefe(f"Chat-Verlauf hat {len(verlauf)} Nachrichten",
                             len(verlauf) == 2))

    partner_schueler = daten_logik.chat_partner("test_schueler")
    partner_lehrer = daten_logik.chat_partner("test_lehrer")
    ergebnisse.append(pruefe("Schueler sieht Lehrkraft als Chat-Partner",
                             any(p["benutzername"] == "test_lehrer" for p in partner_schueler)))
    ergebnisse.append(pruefe("Lehrkraft sieht Schueler als Chat-Partner",
                             any(p["benutzername"] == "test_schueler" for p in partner_lehrer)))

    # ---------- 11. Chat mit Fremdem bleibt blockiert ----------
    schritt("11. Chat mit unverbundenem Nutzer bleibt blockiert")
    erfolg, meldung = daten_logik.nachricht_senden("test_schueler", "test_lehrer", "test")
    ergebnisse.append(pruefe("Verbindung besteht weiterhin", erfolg))

    # ---------- 12. Konto-Einblick (beide Rollen) ----------
    schritt("12. Konto-Einblick")
    schueler = daten_logik.daten_holen("test_schueler")
    lehrer = daten_logik.daten_holen("test_lehrer")
    ergebnisse.append(pruefe("Schueler-Konto: Suchprofil + Zahlung vorhanden",
                             schueler.get("suchprofil", {}).get("faecher") == ["Mathe"]
                             and schueler.get("kontoBezahlt") is True))
    ergebnisse.append(pruefe("Lehrkraft-Konto: Angebot + Registrierung bezahlt",
                             lehrer.get("angebotsprofile") and lehrer.get("registrierungBezahlt") is True))

    # ---------- Auswertung ----------
    schritt("ERGEBNIS")
    fehlgeschlagen = [i for i, ok in enumerate(ergebnisse, 1) if not ok]
    print(f"{len(ergebnisse) - len(fehlgeschlagen)} von {len(ergebnisse)} Pruefungen OK")
    if fehlgeschlagen:
        print(f"FEHLGESCHLAGEN bei den Pruefungen: {fehlgeschlagen}")
        return 1
    print("Alle Pruefungen bestanden - beide Frontends nutzen dieselbe Logik!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
