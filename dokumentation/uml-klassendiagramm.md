# UML-Klassendiagramm – Nachhilfevermittlung „SORGENLOS"

Aktualisiert nach Implementierung der Fachklassen und der Verwaltungsschicht (Stand: 07.12.2026).

## Architektur: Grafik / Logik / Daten getrennt

```
GUI (gui/)                Verwaltung (verwaltung/)          Fachklassen (fachklassen/)
Templates + Routen  -->   daten_logik (Kleber)      -->     Person, Lehrkraft,
                          Datenverwaltung                   Nachhilfesuchender,
                          Suchdienst, Lehrkraftdienst       Adresse, Suchprofil,
                          Vermittlung                       Angebotsprofil, Zahlung
```

```mermaid
classDiagram
    direction LR

    %% ================= FACHKLASSEN =================

    class Person {
        <<Fachklasse>>
        -name : str
        -vorname : str
        -geburtsdatum : str
        -geschlecht : str
        -adresse : Adresse
        -telefonnummer : str
        -email : str
        +__init__(name, vorname, geburtsdatum, geschlecht, adresse, telefonnummer, email)
        +holeVollstaendigenNamen() str
        +alsDict() dict
    }

    class Adresse {
        <<Fachklasse>>
        -strasse : str
        -hausnummer : str
        -plz : str
        -ort : str
        +__init__(strasse, hausnummer, plz, ort)
        +holeVollstaendigeAdresse() str
        +istVollstaendig() bool
        +alsDict() dict
        +ausDict(daten) Adresse$
    }

    class Lehrkraft {
        <<Fachklasse>>
        -kontaktart : int
        -status : str
        -angebotsprofile : list~Angebotsprofil~
        -registrierungBezahlt : bool
        -zahlung : Zahlung
        +__init__(..., kontaktart, status)
        +fuegeAngebotsprofilHinzu(profil : Angebotsprofil)
        +entferneAngebotsprofil(index : int) bool
        +bezahleRegistrierung(betrag : float)
        +alsDict() dict
        +ausDict(daten) Lehrkraft$
    }

    class Nachhilfesuchender {
        <<Fachklasse>>
        -suchprofil : Suchprofil
        -benachrichtigungsart : str
        +__init__(..., suchprofil, benachrichtigungsart)
        +holeSuchprofil() Suchprofil
        +alsDict() dict
    }

    class Suchprofil {
        <<Fachklasse>>
        -klassenstufe : int
        -schultyp : str
        -schulname : str
        -faecher : list~str~
        -preisVon : int
        -preisBis : int
        +__init__(...)
        +passtFach(fach : str) bool
        +enthaeltPreis(honorar : int) bool
        +alsDict() dict
        +ausDict(daten) Suchprofil$
    }

    class Angebotsprofil {
        <<Fachklasse>>
        -fach : str
        -klassenstufe : list~int~
        -schultyp : str
        -honorarVon : int
        -honorarBis : int
        +__init__(...)
        +passtKlassenstufe(klassenstufe : int) bool
        +inPreisspanne(preis : int) bool
        +alsDict() dict
        +ausDict(daten) Angebotsprofil$
    }

    class Zahlung {
        <<Fachklasse>>
        -betrag : float
        -datum : str
        -status : str
        +STATUS_OFFEN : str$
        +STATUS_BEZAHLT : str$
        +__init__(betrag, datum, status)
        +bezahlen()
        +istBezahlt() bool
        +alsDict() dict
        +ausDict(daten) Zahlung$
    }

    %% ================= VERWALTUNG =================

    class Vermittlung {
        <<verwaltung>>
        -datenverwaltung : Datenverwaltung
        -suchdienst : Suchdienst
        -lehrkraftdienst : Lehrkraftdienst
        +laden() dict
        +registrieren(benutzername, eintrag) bool
        +holeNutzer(benutzername) dict
        +findeTreffer(suchprofil_daten) list
    }

    class Suchdienst {
        <<verwaltung>>
        -datenverwaltung : Datenverwaltung
        +findeTreffer(suchprofil : Suchprofil) list
        +istTreffer(suchprofil, angebot) bool
        -_findeBenutzername(eintrag) str
    }

    class Lehrkraftdienst {
        <<verwaltung>>
        -datenverwaltung : Datenverwaltung
        +angebotsprofilHinzufuegen(benutzername, profil) tuple
        +angebotsprofilLoeschen(benutzername, index) tuple
        +pruefeZahlung(benutzername) bool
        +bezahleRegistrierung(benutzername, betrag) tuple
        +holeAlleAngebote() list
    }

    class Datenverwaltung {
        <<verwaltung>>
        -dateipfad : str
        -nutzer : dict
        +laden() dict
        +speichern()
        +hinzufuegen(benutzername, eintrag) bool
        +hole(benutzername) dict
        +existiert(benutzername) bool
        +alleLehrkraefte() list
    }

    %% ================= GUI / LOGIK =================

    class HauptRouten {
        <<gui/routen/haupt_routen.py>>
        +startseite() HttpResponse
        +suche() HttpResponse
        +zahlung() HttpResponse
        +registrieren() HttpResponse
        +anmelden() HttpResponse
        +dashboard() HttpResponse
        +neue_aufgabe() HttpResponse
        +loesche_aufgabe(index : int) HttpResponse
        +neues_passwort() HttpResponse
        +abmelden() HttpResponse
    }

    class DatenLogik {
        <<gui/logik/daten_logik.py, Modul>>
        +preloading()
        +suche_lehrkraefte(benutzername : str) list
        +zahlung_starten(benutzername : str) bool
        +zahlung_abschliessen(benutzername : str, betrag : float) tuple
        -_sichern()
        -_hash(passwort : str) str
        -_naechste_id() str
        +benutzername_frei(benutzername : str) bool
        +benutzer_registrieren(form) tuple~bool,str~
        +benutzer_anmelden(benutzername : str, passwort : str) bool
        +daten_holen(benutzername : str) dict
        +aufgabe_hinzufuegen(benutzername : str, text : str)
        +aufgabe_loeschen(benutzername : str, index : int)
        +passwort_aendern(benutzername : str, neues_passwort : str)
        +suche_lehrkraefte(benutzername : str) list
    }

    class DatenLaden {
        <<daten/lehrkraft_laden.py, Modul>>
        +lade_und_filter_lehrer(dateipfad : str) list~dict~
    }

    class FlaskApp {
        <<gui/app.py>>
        +app : Flask
        +registriere(haupt_bp)
    }

    %% ================= BEZIEHUNGEN =================

    Person "1" *-- "1" Adresse : hat
    Lehrkraft --|> Person : erbt
    Nachhilfesuchender --|> Person : erbt
    Lehrkraft "1" o-- "*" Angebotsprofil : bietet an
    Lehrkraft "1" *-- "1" Zahlung : leistet
    Nachhilfesuchender "1" o-- "1" Suchprofil : sucht

    Vermittlung "1" o-- "1" Suchdienst
    Vermittlung "1" o-- "1" Lehrkraftdienst
    Vermittlung "1" o-- "1" Datenverwaltung
    Suchdienst ..> Suchprofil : verwendet
    Suchdienst ..> Angebotsprofil : findet
    Lehrkraftdienst ..> Lehrkraft : verwaltet
    Lehrkraftdienst ..> Zahlung : prüft
    Datenverwaltung ..> Person : speichert (dict)

    class FakeAccounts {
        <<daten/fake_accounts.py, Skript>>
        +erstelle_fake_accounts()
    }

    FakeAccounts ..> Datenverwaltung : füllt users.json

    FlaskApp "1" o-- "1" HauptRouten : registriert
    HauptRouten ..> DatenLogik : ruft auf
    DatenLogik ..> Vermittlung : nutzt
    DatenLogik ..> Adresse : erzeugt
    DatenLogik ..> Suchprofil : erzeugt
    DatenLogik ..> Angebotsprofil : erzeugt
    DatenLogik ..> Nachhilfesuchender : erzeugt
    DatenLogik ..> Lehrkraft : erzeugt
    DatenLaden ..> Lehrkraft : lädt/filtert
```

## Beziehungsübersicht

| Beziehung | Typ | Beschreibung |
|---|---|---|
| `Person` → `Adresse` | Komposition (1:1) | Person besitzt genau eine Adresse |
| `Lehrkraft` → `Person` | Vererbung | Lehrkraft ist eine Person |
| `Nachhilfesuchender` → `Person` | Vererbung | Nachhilfesuchender ist eine Person |
| `Lehrkraft` → `Angebotsprofile` | Aggregation (1:n) | Lehrkraft kann mehrere Angebotsprofile haben |
| `Lehrkraft` → `Zahlung` | Komposition (1:1) | Registrierungsgebühr |
| `Nachhilfesuchender` → `Suchprofil` | Aggregation (1:1) | enthält ein Suchprofil |
| `Vermittlung` → Dienste | Aggregation | bündelt Suchdienst, Lehrkraftdienst, Datenverwaltung |
| `Suchdienst` → `Suchprofil`/`Angebotsprofil` | Abhängigkeit | findet Treffer zwischen Such- und Angebotsprofilen |
| `HauptRouten` → `DatenLogik` | Abhängigkeit | GUI-Routen rufen die Logik-Funktionen auf |
| `DatenLogik` → `Vermittlung` | Abhängigkeit | nutzt die Verwaltungsschicht statt eigenes JSON-Handling |
| `DatenLogik` → `users.json` | Persistenz | Arbeitsspeicher wird parallel in JSON gesichert |

## Schichttrennung

| Schicht | Ordner | Aufgabe |
|---|---|---|
| Grafik | `gui/templates/`, `gui/static/` | HTML/CSS, keine Logik |
| GUI-Routen | `gui/routen/` | Flask-Blueprint, ruft nur `daten_logik` auf |
| GUI-Logik | `gui/logik/daten_logik.py` | klebt Formulare an Fachklassen, kein direktes JSON-Handling mehr |
| Verwaltung | `verwaltung/` | Datenverwaltung, Suchdienst, Lehrkraftdienst, Vermittlung |
| Fachklassen | `fachklassen/` | reine Objekte mit `alsDict()`/`ausDict()` |
| Daten | `daten/users.json` | Persistenz, Struktur unverändert |

## Noch offene Punkte

- `suche.html`/`zahlung.html` zeigen Ergebnisse; Zahlungsformular ist simuliert (kein echtes Payment).

- `tests/*.py` – alle leer, Tests könnten die neuen Fachklassen und den Suchdienst abdecken.
- `daten/lehrkraft_laden.py` – arbeitet noch direkt auf JSON, könnte künftig `Datenverwaltung.alleLehrkraefte()` nutzen.
- Kontaktart-Dropdown (TODO aus `lehrkraft.py`) im Registrierungsformular ergänzen.
