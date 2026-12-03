# SORGENLOS – Nachhilfe-Vermittlung

Schulprojekt Informatik Q1: Eine Vermittlungsstelle, die Schuelerinnen und
Schueler mit Nachhilfebedarf an registrierte Lehrkraefte vermittelt.

## Projektstruktur

```
main.py                     Startdatei (python main.py)
fachklassen/                Objektorientierter Kern (Fachklassen)
    adresse.py              Adresse (Strasse, PLZ, Ort)
    person.py               Basisklasse Person
    nachhilfesuchender.py   Schueler mit Suchprofil und Vermittlungsgebuehr
    lehrkraft.py            Lehrkraft mit Angebotsprofilen und Registrierungsgebuehr
    suchprofil.py           Was der Schueler sucht (Fach, Preis, Status, ...)
    angebotsprofil.py       Was die Lehrkraft anbietet (fachbezogen!)
    zahlung.py              Gebuehr mit Bezahlstatus (10 EUR)
    nutzer_verwaltung.py    Verwaltung aller Nutzer (Arbeitsspeicher + benutzer.json)
verwaltung/
    vermittlung.py          Zuordnungsfunktion (Matching Schueler <-> Lehrkraft)
gui/
    app.py                  Flask-Anwendung
    routen/                 Bildschirme (Start, Login, Registrierung, Dashboard, ...)
    logik/                  Verbindet Oberflaeche und Fachklassen
    templates/              HTML-Seiten
    static/css/             Gestaltung (style.css)
daten/
    benutzer.json           Gespeicherte Nutzer (Passwoerter nur als Hash)
werkzeuge/
    testnutzer_anlegen.py   Legt Testnutzer an (Passwort = Nachname klein)
    zuruecksetzen.py        Setzt Zahlungs-/Suchstatus fuer Demo zurueck
tests/                      Testdateien (PHPUnit-ähnliche Tests noch offen)
```

## Starten

```
.venv\Scripts\python.exe main.py
```

Danach im Browser: http://127.0.0.1:5000

## Ablauf (wie in der Aufgabe gefordert)

1. Registrierung (Schueler kostenlos, Lehrkraft zahlt 10 EUR Registrierungsgebuehr).
2. Schueler startet die Zuordnungsfunktion und erfaehrt, ob Treffer gefunden wurden.
3. Nach Zahlung der Vermittlungsgebuehr (10 EUR) wird die Ergebnisliste
   mit Name, Fach und Kontaktaufnahme zugesellt.
4. Nur bezahlte Lehrkraefte werden gefunden. Nach einem Jahr ohne Zahlung
   wird die Lehrkraft automatisch deaktiviert (jaehrliche Zahlung).

## Testnutzer

`python werkzeuge/testnutzer_anlegen.py` legt mehrere Nutzer an.
Passwort ist immer der Nachname, komplett kleingeschrieben:

| Benutzername | Rolle     | Passwort |
| ------------ | --------- | -------- |
| lmueller     | Schueler  | mueller  |
| tschmidt     | Schueler  | schmidt  |
| jweber       | Schueler  | weber    |
| akrueger     | Lehrkraft | krueger  |
| mfisher      | Lehrkraft | fisher   |
| swagner      | Lehrkraft | wagner   |
| dbecker      | Lehrkraft | becker   |
