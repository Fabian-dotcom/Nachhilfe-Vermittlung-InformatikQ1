"""
Dateiname: test_websiteserver.py
Autor: Anton Kruppa (Website-Tests), Fabian Bormeister
Version: 1.0

Integrationstest der Website (Flask): Registriert SchÃ¼ler und Lehrkraft,
spielt das komplette Kennenlernen Ã¼ber HTTP durch und prÃ¼ft,
dass man sich in beide Rollen einloggen kann.

Start:  python tests/test_websiteserver.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Eigene Test-Datenbank benutzen, damit die echte users.json unberuehrt bleibt.
# WICHTIG: Der Test-Datenpfad wird gesetzt, BEVOR die Vermittlung geladen wird.
import verwaltung.datenverwaltung as datenverwaltung_modul
TEMP_DATEI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                          "daten", "test_users_website.json")
if os.path.exists(TEMP_DATEI):
    os.remove(TEMP_DATEI)
datenverwaltung_modul.DATEI = TEMP_DATEI

from gui.app import app

TEST_CLIENT = app.test_client()


def schritt(titel):
    print(f"\n=== {titel} ===")


def pruefe(bezeichnung, bedingung):
    status = "OK" if bedingung else "FEHLGESCHLAGEN"
    print(f"  [{status}] {bezeichnung}")
    return bedingung


FORM_LEHRKRAFT = {
    "username": "web_lehrer", "password": "geheim123", "rolle": "lehrkraft",
    "name": "Lehrmann", "vorname": "Vera", "geburtsdatum": "1985-05-05",
    "geschlecht": "w", "strasse": "Weg 1", "hausnummer": "1",
    "plz": "11111", "ort": "Webstadt", "telefonnummer": "0170-1",
    "email": "vera@web.de", "fach": "Englisch",
    "klassenstufe": "7,8,9", "schultyp": "Gymnasium",
    "honorarVon": "12", "honorarBis": "22"
}

FORM_SCHUELER = {
    "username": "web_schueler", "password": "geheim123", "rolle": "schueler",
    "name": "Lernling", "vorname": "Lena", "geburtsdatum": "2010-01-01",
    "geschlecht": "w", "strasse": "Weg 2", "hausnummer": "2",
    "plz": "11111", "ort": "Webstadt", "telefonnummer": "0176-2",
    "email": "lena@web.de", "benachrichtigungsart": "E-Mail",
    "klassenstufe": "8", "schultyp": "Gymnasium", "schulname": "Web-Gymnasium",
    "faecher": ["Englisch"], "preisVon": "10", "preisBis": "20"
}


def main():
    ergebnisse = []

    # ---------- Registrierung ----------
    schritt("1. Registrierung per Website-Formular")
    antwort = TEST_CLIENT.post("/register", data=FORM_LEHRKRAFT)
    ergebnisse.append(pruefe("Lehrkraft-Registrierung erfolgreich (10 Euro fiktiv bezahlt)",
                             antwort.status_code == 200 and b"fiktiv bezahlt" in antwort.data))
    antwort = TEST_CLIENT.post("/register", data=FORM_SCHUELER)
    ergebnisse.append(pruefe("Schueler-Registrierung erfolgreich",
                             antwort.status_code == 200 and b"Jetzt einloggen" in antwort.data))

    # ---------- Logins ----------
    schritt("2. Login als Lehrkraft und als Schueler")
    TEST_CLIENT.post("/login", data={"username": "web_lehrer", "password": "geheim123"})
    antwort = TEST_CLIENT.get("/dashboard")
    ergebnisse.append(pruefe("Login Lehrkraft -> Dashboard mit Rolle Lehrkraft",
                             antwort.status_code == 200 and b"Lehrkraft" in antwort.data))
    TEST_CLIENT.get("/logout")
    TEST_CLIENT.post("/login", data={"username": "web_schueler", "password": "geheim123"})
    antwort = TEST_CLIENT.get("/dashboard")
    ergebnisse.append(pruefe("Login Schueler -> Dashboard mit Rolle Nachhilfesuchender",
                             antwort.status_code == 200 and b"Nachhilfesuchender" in antwort.data))

    # ---------- Lehrkraft-Zahlung ----------
    schritt("3. Lehrkraft bezahlt Registrierung")
    TEST_CLIENT.get("/logout")
    TEST_CLIENT.post("/login", data={"username": "web_lehrer", "password": "geheim123"})
    antwort = TEST_CLIENT.post("/zahlung")
    ergebnisse.append(pruefe("Zahlung durchgefuehrt", antwort.status_code == 200))

    # ---------- Suche ----------
    schritt("4. Schueler findet passende Lehrkraft")
    TEST_CLIENT.get("/logout")
    TEST_CLIENT.post("/login", data={"username": "web_schueler", "password": "geheim123"})
    antwort = TEST_CLIENT.get("/suche")
    ergebnisse.append(pruefe("Lehrkraft erscheint in der Trefferliste",
                             antwort.status_code == 200 and b"Vera Lehrmann" in antwort.data))

    # ---------- Anfrage ----------
    schritt("5. Schueler sendet Anfrage")
    antwort = TEST_CLIENT.post("/anfrage/web_lehrer", data={"fach": "Englisch",
                                                            "nachricht": "Hallo!"})
    ergebnisse.append(pruefe("Anfrage gesendet (Meldung erscheint)",
                             antwort.status_code == 200 and b"Anfrage gesendet!" in antwort.data))

    # ---------- Lehrkraft nimmt an ----------
    schritt("6. Lehrkraft sieht nur Anfragen und nimmt an")
    TEST_CLIENT.get("/logout")
    TEST_CLIENT.post("/login", data={"username": "web_lehrer", "password": "geheim123"})
    antwort = TEST_CLIENT.get("/anfragen_lehrkraft")
    ergebnisse.append(pruefe("Anfrage sichtbar", b"Lena Lernling" in antwort.data))

    from gui.logik.daten_logik import anfragen_der_lehrkraft, anfrage_bearbeiten
    anfragen = anfragen_der_lehrkraft("web_lehrer")
    antwort = TEST_CLIENT.post(f"/anfrage_entscheidung/{anfragen[0]['id']}/annehmen")
    ergebnisse.append(pruefe("Anfrage angenommen", antwort.status_code == 200))

    # ---------- SchÃ¼ler zahlt & Kontakt ----------
    schritt("7. Schueler zahlt Vermittlungsgebuehr und sieht Kontaktdaten")
    TEST_CLIENT.get("/logout")
    TEST_CLIENT.post("/login", data={"username": "web_schueler", "password": "geheim123"})
    TEST_CLIENT.post("/konto_bezahlen")
    antwort = TEST_CLIENT.get("/kontakt/web_lehrer")
    ergebnisse.append(pruefe("Kontaktdaten freigeschaltet",
                             b"vera@web.de" in antwort.data or b"0170-1" in antwort.data))

    # ---------- Chat ----------
    schritt("8. Chat zwischen beiden")
    antwort = TEST_CLIENT.post("/chat/web_lehrer", data={"text": "Hallo Vera!"})
    ergebnisse.append(pruefe("Nachricht gesendet", antwort.status_code == 200
                             and b"Hallo Vera!" in antwort.data))
    TEST_CLIENT.get("/logout")
    TEST_CLIENT.post("/login", data={"username": "web_lehrer", "password": "geheim123"})
    antwort = TEST_CLIENT.post("/chat/web_schueler", data={"text": "Hallo Lena!"})
    ergebnisse.append(pruefe("Lehrkraft antwortet im Chat", antwort.status_code == 200
                             and b"Hallo Lena!" in antwort.data
                             and b"Hallo Vera!" in antwort.data))

    # ---------- Lehrkraft sieht keine Schuelerprofile ----------
    schritt("9. Suche zeigt einer Lehrkraft keine Schuelerprofile")
    antwort = TEST_CLIENT.get("/suche")
    text = antwort.data.decode("utf-8", errors="replace")
    # Lehrkraft hat kein Suchprofil: im Modus "Zum Profil passend" muss die
    # Trefferzahl 0 sein (Schueler koennen nicht gegenseitig gefunden werden).
    antwort_profil = TEST_CLIENT.get("/suche?modus=profil")
    text_profil = antwort_profil.data.decode("utf-8", errors="replace")
    ergebnisse.append(pruefe("Modus 'Zum Profil passend' liefert 0 Treffer",
                             "0 Treffer" in text_profil))
    ergebnisse.append(pruefe("Keine Schuelernamen in der Trefferliste",
                             "Lena Lernling" not in text))

    # ---------- Auswertung ----------
    schritt("ERGEBNIS")
    fehlgeschlagen = [i for i, ok in enumerate(ergebnisse, 1) if not ok]
    print(f"{len(ergebnisse) - len(fehlgeschlagen)} von {len(ergebnisse)} Pruefungen OK")
    if os.path.exists(TEMP_DATEI):
        os.remove(TEMP_DATEI)
    if fehlgeschlagen:
        print(f"FEHLGESCHLAGEN bei den Pruefungen: {fehlgeschlagen}")
        return 1
    print("Alle Website-Tests bestanden!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
