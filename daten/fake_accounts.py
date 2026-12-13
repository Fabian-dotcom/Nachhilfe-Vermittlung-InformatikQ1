"""
Dateiname: fake_accounts.py
Autor: Fabian Bormeister
Version: 1.0

Erzeugt eine große Liste an Fake-Accounts (Lehrkräfte und Nachhilfesuchende)
und fügt sie in die daten/users.json ein. Nützlich zum Testen der Vermittlung.

WICHTIG: Alle Fake-Nutzer haben NICHTS bezahlt - die Lehrkräfte müssen
ihre 10-Euro-Gebühr erst noch zahlen (registrierungBezahlt = False),
die Schüler haben kontoBezahlt = False.

Start:  python daten/fake_accounts.py
"""

import hashlib
import json
import os
import random

DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")

SCHULTYPEN = ["Gymnasium", "Realschule", "Hauptschule", "Gesamtschule"]
FAECHER_ALLE = ["Mathe", "Physik", "Chemie", "Biologie", "Deutsch", "Englisch",
                "Französisch", "Latein", "Spanisch", "Informatik", "Geschichte",
                "Geografie", "Wirtschaft", "Kunst", "Musik", "Sport"]

LEHRKRAFT_NAMEN = [
    ("Müller", "Anna"), ("Schmidt", "Lukas"), ("Weber", "Sophie"),
    ("Fischer", "Jonas"), ("Wagner", "Laura"), ("Becker", "Felix"),
    ("Hoffmann", "Marie"), ("Schäfer", "David"), ("Koch", "Lea"),
    ("Bauer", "Niklas"), ("Richter", "Emma"), ("Klein", "Paul"),
    ("Wolf", "Hannah"), ("Neumann", "Tim"), ("Schwarz", "Nina"),
    ("Zimmermann", "Max"), ("Braun", "Julia"), ("Krüger", "Leon"),
    ("Hofmann", "Sarah"), ("Lange", "Tom"), ("Werner", "Lisa"),
    ("Krause", "Ben"), ("Lehmann", "Clara"), ("Köhler", "Jan"),
    ("Weiß", "Mia"), ("Peters", "Erik"), ("Sommer", "Lena"),
    ("Walter", "Noah"), ("Stein", "Anna"), ("Berger", "Luca")
]

SCHUELER_NAMEN = [
    ("Winter", "Ole"), ("Fuchs", "Alina"), ("Brandt", "Jonte"),
    ("Sand", "Lea"), ("Vogel", "Mateo"), ("Hoppe", "Romy"),
    ("Jahn", "Elis"), ("Böhm", "Aaron"), ("Seidel", "Ida"),
    ("Wilms", "Janosch"), ("Kunz", "Freya"), ("Adler", "Mio"),
    ("Barth", "Till"), ("Ernst", "Jojo"), ("Haag", "Runa"),
    ("Kraft", "Pablo"), ("Moser", "Nele"), ("Otte", "Lio"),
    ("Reuter", "Mira"), ("Sturm", "Joel")
]


def _hash(passwort: str) -> str:
    return hashlib.sha256(passwort.encode("utf-8")).hexdigest()


def erstelle_fake_accounts():
    """
    Erstellt alle Fake-Accounts und fügt sie zur users.json hinzu.
    Existierende Einträge bleiben erhalten.
    """

    random.seed(42)  # reproduzierbare Daten
    if os.path.exists(DATEI):
        with open(DATEI, "r", encoding="utf-8") as datei:
            inhalt = datei.read().strip()
            nutzer = json.loads(inhalt) if inhalt else {}
    else:
        nutzer = {}

    nummer = len(nutzer) + 1

    def naechste_id():
        nonlocal nummer
        id_wert = f"{nummer:03d}"
        nummer += 1
        return id_wert

    # ---------- Lehrkräfte ----------
    for index, (name, vorname) in enumerate(LEHRKRAFT_NAMEN):
        benutzername = f"lehrkraft{index + 1:02d}"
        if benutzername in nutzer:
            continue

        faecher = random.sample(FAECHER_ALLE, random.randint(1, 3))
        angebotsprofile = []
        for fach in faecher:
            angebotsprofile.append({
                "fach": fach,
                "klassenstufe": sorted(random.sample(range(5, 13), random.randint(2, 5))),
                "schultyp": random.choice(SCHULTYPEN),
                "honorarVon": random.choice([10, 12, 15, 18, 20]),
                "honorarBis": random.choice([20, 25, 28, 30, 35])
            })

        plz = f"{random.randint(10000, 99999)}"
        nutzer[benutzername] = {
            "id": naechste_id(),
            "passwort": _hash("test123"),
            "rolle": "lehrkraft",
            "person": {
                "name": name,
                "vorname": vorname,
                "geburtsdatum": f"19{random.randint(70, 99)}-0{random.randint(1, 9)}-1{random.randint(0, 8)}",
                "geschlecht": random.choice(["w", "m", "d"]),
                "adresse": {
                    "strasse": random.choice(["Hauptstraße", "Lindenweg", "Rosenallee", "Bergstraße", "Seestraße"]),
                    "hausnummer": f"{random.randint(1, 150)}",
                    "plz": plz,
                    "ort": random.choice(["Berlin", "Hamburg", "München", "Köln", "Stuttgart", "Dresden", "Leipzig"])
                },
                "telefonnummer": f"0170-{random.randint(1000000, 9999999)}",
                "email": f"{vorname.lower()}.{name.lower().replace('ü', 'ue')}@beispiel.de"
            },
            "benachrichtigungsart": random.choice(["E-Mail", "Telefon", "Post"]),
            "kontaktart": random.choice([1, 2, 3]),
            "status": "inaktiv",
            "registrierungBezahlt": False,
            "angebotsprofile": angebotsprofile
        }

    # ---------- Nachhilfesuchende ----------
    for index, (name, vorname) in enumerate(SCHUELER_NAMEN):
        benutzername = f"schueler{index + 1:02d}"
        if benutzername in nutzer:
            continue

        plz = f"{random.randint(10000, 99999)}"
        nutzer[benutzername] = {
            "id": naechste_id(),
            "passwort": _hash("test123"),
            "rolle": "schueler",
            "person": {
                "name": name,
                "vorname": vorname,
                "geburtsdatum": f"20{random.randint(5, 13)}-0{random.randint(1, 9)}-1{random.randint(0, 8)}",
                "geschlecht": random.choice(["w", "m", "d"]),
                "adresse": {
                    "strasse": random.choice(["Ahornweg", "Eichenstraße", "Wiesengasse", "Mühlenpfad", "Am Sportplatz"]),
                    "hausnummer": f"{random.randint(1, 99)}",
                    "plz": plz,
                    "ort": random.choice(["Berlin", "Hamburg", "München", "Köln", "Stuttgart", "Dresden", "Leipzig"])
                },
                "telefonnummer": f"0176-{random.randint(1000000, 9999999)}",
                "email": f"{vorname.lower()}.{name.lower()}@schueler.de"
            },
            "benachrichtigungsart": random.choice(["E-Mail", "Telefon", "Post"]),
            "suchprofil": {
                "klassenstufe": random.randint(5, 12),
                "schultyp": random.choice(SCHULTYPEN),
                "schulname": f"{random.choice(SCHULTYPEN)} am {random.choice(['Park', 'Rhein', 'See', 'Markt', 'Berg'])}",
                "faecher": random.sample(FAECHER_ALLE, random.randint(1, 4)),
                "preisVon": random.choice([8, 10, 12, 15]),
                "preisBis": random.choice([20, 25, 30, 35]),
                "umkreisKm": random.choice([0, 0, 25, 50, 100, 200]),
                "plz": plz
            }
        }

    with open(DATEI, "w", encoding="utf-8") as datei:
        json.dump(nutzer, datei, indent=4, ensure_ascii=False)

    print(f"{len(nutzer)} Nutzer in {DATEI} gespeichert.")
    print("Alle Fake-Accounts haben das Passwort: test123")
    print("Alle Fake-Nutzer haben NICHTS bezahlt (Lehrkräfte inaktiv).")


if __name__ == "__main__":
    erstelle_fake_accounts()
