"""
Dateiname: suchprofil.py
Autor: Fabian B.
Version: 1.0

Fachklasse zur Verwaltung der Suchkriterien
eines Nachhilfesuchenden.
"""

"""
Dateiname: erstelle_projekt.py
Autor: Team SORGENLOS
Version: 1.0

Erstellt die Ordnerstruktur des Projekts SORGENLOS
mit leeren Dateien.
"""

from pathlib import Path


def erstelleProjekt():

    basisOrdner = Path("SORGENLOS")

    ordner = [
        "fachklassen",
        "verwaltung",
        "daten",
        "tests",
        "gui/templates",
        "gui/static/css",
        "gui/static/bilder",
        "dokumentation"
    ]

    dateien = [
        "main.py",

        "fachklassen/__init__.py",
        "fachklassen/adresse.py",
        "fachklassen/person.py",
        "fachklassen/nachhilfesuchender.py",
        "fachklassen/suchprofil.py",
        "fachklassen/lehrkraft.py",
        "fachklassen/angebotsprofil.py",
        "fachklassen/zahlung.py",

        "verwaltung/__init__.py",
        "verwaltung/datenverwaltung.py",
        "verwaltung/suchdienst.py",
        "verwaltung/lehrkraftdienst.py",
        "verwaltung/vermittlung.py",

        "daten/nachhilfesuchende.json",
        "daten/lehrkraefte.json",
        "daten/zahlungen.json",

        "tests/__init__.py",
        "tests/test_person.py",
        "tests/test_suchprofil.py",
        "tests/test_angebotsprofil.py",
        "tests/test_datenverwaltung.py",
        "tests/test_vermittlung.py",

        "gui/README.md",

        "dokumentation/README.md",

        "requirements.txt",
        ".gitignore",
        "README.md"
    ]

    # Ordner erstellen
    for ordnerName in ordner:
        ordnerPfad = basisOrdner / ordnerName
        ordnerPfad.mkdir(parents=True, exist_ok=True)

    # Dateien erstellen
    for dateiName in dateien:
        dateiPfad = basisOrdner / dateiName

        dateiPfad.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if not dateiPfad.exists():
            dateiPfad.touch()

    print("Projektstruktur erfolgreich erstellt!")
    print("Projektordner:", basisOrdner.resolve())


if __name__ == "__main__":
    erstelleProjekt()
