"""
Temporärer End-to-End-Test des Vermittlungsverlaufs.
Wird nach dem Test wieder gelöscht.
"""

from gui.app import app


def main():
    c = app.test_client()

    # 1. Registrierung: Schüler mit Fach-Dropdown (Mehrfachauswahl)
    r = c.post("/register", data={
        "username": "lauf_test_schueler", "password": "pw", "rolle": "schueler",
        "name": "Test", "vorname": "Lauf", "strasse": "S", "hausnummer": "1",
        "plz": "1", "ort": "O", "faecher": ["Mathe", "Physik"], "klassenstufe": "8",
        "schultyp": "Gymnasium", "preisVon": "10", "preisBis": "30"
    }, follow_redirects=True)
    print("1. Registrierung Schueler:", r.status_code)

    r = c.post("/register", data={
        "username": "lauf_test_lehrer", "password": "pw", "rolle": "lehrkraft",
        "name": "Test", "vorname": "Lehrer", "strasse": "S", "hausnummer": "2",
        "plz": "2", "ort": "O", "fach": "Mathe", "klassenstufe": "7,8",
        "schultyp": "Gymnasium", "honorarVon": "15", "honorarBis": "25"
    }, follow_redirects=True)
    print("2. Registrierung Lehrer:", r.status_code)

    # 2. Lehrkraft bezahlt -> aktiv
    c.post("/login", data={"username": "lauf_test_lehrer", "password": "pw"})
    r = c.post("/zahlung", follow_redirects=True)
    print("3. Lehrkraft-Zahlung:", "erfolgreich" in r.get_data(as_text=True))

    # 3. Schüler login + Fächerübersicht
    c.post("/login", data={"username": "lauf_test_schueler", "password": "pw"})
    r = c.get("/faecher")
    t = r.get_data(as_text=True)
    print("4. Fächerübersicht:", r.status_code, "| Mathe erscheint:", ">Mathe<" in t)

    # 4. Suche
    r = c.get("/suche")
    t = r.get_data(as_text=True)
    print("5. Suche:", r.status_code, "| Lehrer gefunden:", "Lehrer Test" in t)

    # 5. Anfrage senden
    r = c.post("/anfrage/lauf_test_lehrer", data={"fach": "Mathe", "nachricht": "Hi"}, follow_redirects=True)
    t = r.get_data(as_text=True)
    print("6. Anfrage gesendet:", "gesendet" in t)

    # 6. Lehrkraft sieht Anfrage und nimmt an
    c.get("/logout")
    c.post("/login", data={"username": "lauf_test_lehrer", "password": "pw"})
    r = c.get("/anfragen_lehrkraft")
    t = r.get_data(as_text=True)
    print("7. Anfrage sichtbar:", "Lauf Test" in t and "offen" in t)
    r = c.post("/anfrage_entscheidung/0001/annehmen", follow_redirects=True)
    t = r.get_data(as_text=True)
    print("8. Anfrage angenommen:", "angenommen" in t)

    # 7. Schüler: Kontakt ohne Zahlung -> gesperrt
    c.get("/logout")
    c.post("/login", data={"username": "lauf_test_schueler", "password": "pw"})
    r = c.get("/kontakt/lauf_test_lehrer")
    t = r.get_data(as_text=True)
    print("9. Kontakt gesperrt (vor Zahlung):", "noch nicht freigeschaltet" in t)

    # 8. Schüler bezahlt -> Kontakt freigeschaltet
    r = c.post("/konto_bezahlen", follow_redirects=True)
    t = r.get_data(as_text=True)
    print("10. Schüler-Zahlung:", "freigeschaltet" in t)
    r = c.get("/kontakt/lauf_test_lehrer")
    t = r.get_data(as_text=True)
    print("11. Kontaktdaten sichtbar:", "@beispiel" in t or "Telefon" in t or "test" in t)

    # 9. Dashboard übersichtlich?
    r = c.get("/dashboard")
    t = r.get_data(as_text=True)
    print("12. Dashboard ohne Emojis:", "&#127979;" not in t and "&#128269;" not in t)
    print("12b. Dashboard enthält Navigation:", "F&auml;cher ansehen" in t)


if __name__ == "__main__":
    main()
