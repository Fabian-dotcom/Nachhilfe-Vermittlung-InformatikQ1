# Projektdokumentation — Nachhilfevermittlung SORGENLOS

**Projekt:** SORGENLOS — digitale Nachhilfe-Vermittlung
**Autoren:** Fabian Bormeister, Anton Kruppa
**Version:** 1.0
**Datum:** 14.12.2026

---

## Inhaltsverzeichnis

1. [Einleitung](#1-einleitung)
2. [Anforderungsdefinition (Benutzersicht)](#2-anforderungsdefinition-benutzersicht)
3. [Diagramme des Software-Entwurfs](#3-diagramme-des-software-entwurfs)
4. [Begründung von Entwurfsentscheidungen](#4-begründung-von-entwurfsentscheidungen)
5. [Erläuterung von Algorithmen](#5-erläuterung-von-algorithmen)
6. [Spezifikation der Fachklassen](#6-spezifikation-der-fachklassen)
7. [GUI](#7-gui)
8. [Quelltext: Struktur und Dokumentation](#8-quelltext-struktur-und-dokumentation)
9. [Realisierung und Korrektheit](#9-realisierung-und-korrektheit)
10. [Testdesign und Testprotokoll](#10-testdesign-und-testprotokoll)
11. [Prozessdokumentation und Reflexion](#11-prozessdokumentation-und-reflexion)
12. [Präsentation des Programms](#12-präsentation-des-programms)
13. [Literatur](#13-literatur)

---

## 1. Einleitung

**SORGENLOS** ist ein objektorientiert entwickeltes Programm zur Vermittlung von
Nachhilfe. Schüler/-innen mit Nachhilfebedarf und Lehrkräfte legen Profile an,
die Vermittlung vergleicht beide Seiten, Anfragen und ein Chat ermöglichen das
Kennenlernen nachdem beide Seiten eingewilligt habnen.

Das Programm existiert in **zwei Oberflächen**, die dieselbe Fachlogik nutzen:

| Oberfläche | Technologie | Start |
|---|---|---|
| Website | Python + Flask (HTML-Templates, CSS) | `python main.py` → http://127.0.0.1:5000 |
| Desktop | Python + CustomTkinter | `python main_tk.py` |

Beide rufen ausschließlich das Logik-Modul `gui/logik/daten_logik.py` auf,
das wiederum die Verwaltungsschicht (`verwaltung/`) und die Fachklassen
(`fachklassen/`) benutzt. Dadurch sind beide Oberflächen von der Verwendung gleich und können die gleichen Dateien nutzen.

Die Datenhaltung erfolgt ohne Datenbankserver in einer JSON-Datei
(`daten/users.json`), die beim Programmstart komplett in den Arbeitsspeicher
geladen („Preloading") und nach jeder Änderung zurückgeschrieben wird.
Der Daten verkehr und Nutzerprofile sind nicht gehasht, dass haben wir nur für die Passwörter gewählt, in einem realen Anwendungsfall würde dass ganze ohnehin nicht über eine json abgewickelt werden.

---

## 2. Anforderungsdefinition (Benutzersicht)

### 2.1 Ausgangssituation

Schüler/-innen suchen individuell passende Nachhilfe (Fach, Klassenstufe,
Schultyp, Preisrahmen, ggf. Umkreis). Lehrkräfte bieten Nachhilfe an. Beide
Seiten finden sich ohne externe Vermittlung schwer. SORGENLOS automatisiert das
Abgleichen der Profile.

### 2.2 Benutzerrollen

| Rolle | Ziele | Rechte |
|---|---|---|
| Gast | Registrieren oder Einloggen | Startseite, Registrierung, Login |
| Nachhilfesuchender (Schüler) | Passende Lehrkraft finden, anfragen, chatten | Fächer-/Suchseite, Anfragen, Vermittlungszahlung (10 €), Chat |
| Lehrkraft | Angebote anlegen, gefunden werden, Schüler annehmen | Angebotsprofile, Gebührenzahlung (10 € Registrierung + 10 €/Jahr), Anfragenübersicht, Chat |

### 2.3 Anwendungsfälle

```mermaid
flowchart LR
    subgraph Gast
        G1([Registrieren])
        G2([Einloggen])
    end
    subgraph Nachhilfesuchender
        S1([Suchprofil pflegen])
        S2([Fächerübersicht ansehen])
        S3([Lehrkräfte suchen\n+ filtern])
        S4([Vermittlungsanfrage senden])
        S5([Vermittlung bezahlen 10 €])
        S6([Kontaktdaten einsehen])
        S7([Chatten])
    end
    subgraph Lehrkraft
        L1([Angebotsprofile pflegen])
        L2([Registrierung 10 € / Jahresbeitrag zahlen])
        L3([Anfragen annehmen/ablehnen])
        L4([Chatten])
    end
    System((SORGENLOS-System))
    G1 --> System
    G2 --> System
    S1 --> System
    S2 --> System
    S3 --> System
    S4 --> System
    S5 --> System
    S6 --> System
    S7 --> System
    L1 --> System
    L2 --> System
    L3 --> System
    L4 --> System
```

### 2.4 Fachliche Anforderungen (aus der Aufgabenstellung)

1. **Registrierung Schüler** mit personenbezogenen Daten (Name, Vorname,
   Geburtsdatum, Geschlecht, Klassenstufe, Schultyp, Schulname, Adresse,
   Telefonnummer, Email, Benachrichtigungsart) und Wunschprofil (Fächer,
   Status, Geschlecht, Kostenspanne von/bis; Geschlecht und Status können
   „beliebig" sein).
2. **Registrierung Lehrkraft** mit personenbezogenen Daten, Kontaktart und
   Status sowie Nachhilfeangeboten (Fächer, Klassenstufe, Schultyp,
   Geschlecht, Honorar von/bis). Klassenstufe und Schultyp sind **fachbezogen**.
3. **Zuordnungsfunktion** liefert Liste potenzieller Lehrkräfte inkl. Name,
   Fach und Kontaktinformationen.
4. **Zahlungsmodell:** Registrierung der Lehrkraft kostet 10 € — nur bezahlte
   Lehrkräfte werden gefunden. Vermittlung kostet den Schüler 10 €; nach
   Zahlungseingang wird die Trefferliste entsprechend der Benachrichtigungsart
   (Telefon/Email/Post) zugestellt.
5. **Umkreissuche:** nur Lehrkräfte innerhalb eines angebbaren Umkreises.
6. **Jährliche Zahlung:** Lehrkräfte zahlen jährlich 10 €; ein Jahr nach dem
   letzten Zahlungseingang wird die Lehrkraft automatisch deaktiviert und ein
   Schreiben mit Zahlungsaufforderung erstellt.
7. **Email-Verkehr über ein eigenes Programm**, ohne Einbindung eines
   Email-Clients.
8. **Chat** sobald eine Anfrage angenommen wurde.

### 2.5 Nichtfunktionale Anforderungen

- Zwei Oberflächen mit **identischer** Logik (keine Doppelimplementierung).
- Passwörter werden nie im Klartext gespeichert (SHA-256).
- Sprechende, deutsche Bezeichner; jede Klasse in einer eigenen Datei mit
  Dateikopf (Dateiname, Autor, Version).
- Kein echter Geldfluss und kein echter Email-Server. Zahlung und Versand
  sind **simuliert**.

---

## 3. Diagramme des Software-Entwurfs

### 3.1 Architekturübersicht (Schichtenmodell)

```
+---------------------------------------------------------------+
|  Präsentation                                                 |
|  Website (Flask-Templates)      Desktop (CustomTkinter)       |
|  gui/templates + gui/routen     gui_tk/hauptfenster.py        |
+---------------------------+-----------------------------------+
                            |  ruft ausschließlich auf
                            v
+---------------------------------------------------------------+
|  GUI-Logik (Kleberschicht)                                    |
|  gui/logik/daten_logik.py                                     |
|  - benutzer_registrieren / benutzer_anmelden                  |
|  - suche_lehrkraefte / suche_lehrkraefte_nach_fach            |
|  - anfrage_senden / anfrage_bearbeiten / chat_verlauf         |
|  - zahlung_abschliessen / zahlungsstatus_lehrkraft            |
+---------------------------+-----------------------------------+
                            |
                            v
+---------------------------------------------------------------+
|  Verwaltungsschicht (verwaltung/)                             |
|  Vermittlung (Fassade)                                        |
|  +-- Datenverwaltung      (Arbeitsspeicher + users.json)      |
|  +-- Suchdienst           (Matching + Umkreis)                |
|  +-- Lehrkraftdienst      (Zahlungen, Status)                 |
|  +-- Vermittlungsanfragen (Lebenszyklus Anfrage)              |
|  +-- Nachrichten          (Chat)                              |
|  +-- Fachverwaltung       (zentrale Fachliste)                |
|  +-- GeoDienst            (Umkreissuche)                      |
|  +-- Mailprogramm         (fiktiver Email-Verkehr)            |
+---------------------------+-----------------------------------+
                            |  erzeugt/verwendet
                            v
+---------------------------------------------------------------+
|  Fachklassen (fachklassen/)                                   |
|  Person <- Lehrkraft, Nachhilfesuchender                      |
|  Adresse, Suchprofil, Angebotsprofil, Zahlung                 |
+---------------------------------------------------------------+
```

### 3.2 Klassendiagramm (OOD)

Vollständiges, wartbares Diagramm: [`uml-klassendiagramm.md`](uml-klassendiagramm.md).
Kern in Kurzform:

```mermaid
classDiagram
    direction LR
    class Person {
        <<abstrakt>>
        -name : str
        -vorname : str
        -geburtsdatum : str
        -geschlecht : str
        -adresse : Adresse
        -telefonnummer : str
        -email : str
        +holeVollstaendigenNamen() str
        +alsDict() dict
    }
    class Adresse {
        -strasse : str
        -hausnummer : str
        -plz : str
        -ort : str
        +holeVollstaendigeAdresse() str
        +istVollstaendig() bool
        +alsDict() dict
        +ausDict(daten) Adresse$
    }
    class Lehrkraft {
        -kontaktart : int
        -status : str
        -angebotsprofile : list~Angebotsprofil~
        -registrierungBezahlt : bool
        -zahlung : Zahlung
        +fuegeAngebotsprofilHinzu(profil)
        +entferneAngebotsprofil(index) bool
        +bezahleRegistrierung(betrag)
        +alsDict() dict
        +ausDict(daten) Lehrkraft$
    }
    class Nachhilfesuchender {
        -suchprofil : Suchprofil
        -benachrichtigungsart : str
        +holeSuchprofil() Suchprofil
        +alsDict() dict
    }
    class Suchprofil {
        -klassenstufe : int
        -schultyp : str
        -schulname : str
        -faecher : list~str~
        -preisVon : int
        -preisBis : int
        -umkreisKm : int
        -plz : str
        +passtFach(fach) bool
        +enthaeltPreis(honorar) bool
        +alsDict() dict
        +ausDict(daten) Suchprofil$
    }
    class Angebotsprofil {
        -fach : str
        -klassenstufe : list~int~
        -schultyp : str
        -honorarVon : int
        -honorarBis : int
        +passtKlassenstufe(k) bool
        +inPreisspanne(preis) bool
        +alsDict() dict
        +ausDict(daten) Angebotsprofil$
    }
    class Zahlung {
        -betrag : float
        -datum : str
        -status : str
        +STATUS_OFFEN$
        +STATUS_BEZAHLT$
        +bezahlen()
        +istBezahlt() bool
        +alsDict() dict
        +ausDict(daten) Zahlung$
    }
    class Vermittlung {
        -datenverwaltung : Datenverwaltung
        -suchdienst : Suchdienst
        -lehrkraftdienst : Lehrkraftdienst
        -anfragen : Vermittlungsanfragen
        -nachrichten : Nachrichten
        -fachverwaltung : Fachverwaltung
        -mailprogramm : Mailprogramm
        +registrieren(nutzer, eintrag) bool
        +findeTreffer(suchprofil) list
        +anfrageSenden(...) tuple
        +schuelerBezahltSetzen(...) tuple
        +jahresbeitragBezahlen(...) tuple
    }
    class Datenverwaltung {
        -dateipfad : str
        -nutzer : dict
        +laden() dict
        +speichern()
        +hinzufuegen(name, eintrag) bool
        +existiert(name) bool
        +alleLehrkraefte() list
    }
    class Suchdienst {
        -geodienst : GeoDienst
        +findeTreffer(suchprofil) list
        +istTreffer(suchprofil, angebot) bool
        +istImUmkreis(suchprofil, lehrkraft) bool
    }
    class Lehrkraftdienst {
        +JAHRHONORAR$ : float
        +GUELTIGKEIT_TAGE$ : int
        +pruefeZahlung(name) bool
        +istZahlungAktuell(eintrag) bool
        +bezahleRegistrierung(name) tuple
        +bezahleJahresbeitrag(name) tuple
        +pruefeAlleJaehrlicheZahlung() list
        +erstelleZahlungsaufforderung(...)
    }
    class Vermittlungsanfragen {
        +STATUS_OFFEN$
        +STATUS_ANGENOMMEN$
        +STATUS_ABGELEHNT$
        +anfrageSenden(...) tuple
        +anfrageAnnehmen(...) tuple
        +anfrageAblehnen(...) tuple
        +istKontaktErlaubt(...) bool
        +schuelerBezahltSetzen(...) tuple
    }
    class Nachrichten {
        +nachrichtSenden(a, b, text) tuple
        +chatVerlauf(a, b) list
        +chatPartner(name) list
    }
    class GeoDienst {
        -PLZ_KATALOG$ : dict
        +entfernungKm(plzA, plzB) float
        +istImUmkreis(zentrum, ziel, km) bool
    }
    class Mailprogramm {
        -postausgang : list
        +sendeMail(empf, betreff, text) dict
    }
    class Fachverwaltung {
        -faecher : list
        +istGueltigesFach(fach) bool
        +filterGueltigeFaecher(faecher) list
        +anzahlLehrkraefteProFach() dict
    }

    Person <|-- Lehrkraft : erbt
    Person <|-- Nachhilfesuchender : erbt
    Person "1" *-- "1" Adresse : hat
    Lehrkraft "1" o-- "*" Angebotsprofil : bietet
    Lehrkraft "1" *-- "1" Zahlung : leistet
    Nachhilfesuchender "1" o-- "1" Suchprofil : sucht
    Vermittlung "1" o-- "1" Datenverwaltung
    Vermittlung "1" o-- "1" Suchdienst
    Vermittlung "1" o-- "1" Lehrkraftdienst
    Vermittlung "1" o-- "1" Vermittlungsanfragen
    Vermittlung "1" o-- "1" Nachrichten
    Vermittlung "1" o-- "1" Fachverwaltung
    Vermittlung "1" o-- "1" Mailprogramm
    Suchdienst ..> Suchprofil : nutzt
    Suchdienst ..> Angebotsprofil : nutzt
    Suchdienst ..> GeoDienst : nutzt
    Lehrkraftdienst ..> Zahlung : verbucht
    Lehrkraftdienst ..> Mailprogramm : Aufforderung
    Vermittlungsanfragen ..> Mailprogramm : Zustellung
```

### 3.3 Sequenzdiagramm: komplettes Kennenlernen

```mermaid
sequenceDiagram
    actor S as Schüler
    participant W as Website/Tkinter
    participant L as daten_logik
    participant V as Vermittlung
    participant D as Datenverwaltung
    actor T as Lehrkraft
    actor M as Mailprogramm

    S->>W: Registrieren (Suchprofil)
    W->>L: benutzer_registrieren(form)
    L->>V: registrieren(eintrag)
    V->>D: hinzufuegen + speichern (users.json)
    T->>W: Registrieren (Angebotsprofil)
    W->>L: benutzer_registrieren(form)
    L->>V: bezahleRegistrierung (10 € fiktiv)
    V->>D: status="aktiv"

    S->>W: Suche
    W->>L: suche_lehrkraefte
    L->>V: findeTreffer(Suchprofil)
    V->>V: Suchdienst: Fach/Klasse/Schultyp/Honorar/Umkreis
    V-->>W: Trefferliste

    S->>W: Anfrage senden (+ Nachricht)
    W->>L: anfrage_senden
    L->>V: anfrageSenden → Status "offen"

    T->>W: Anfrage annehmen
    W->>L: anfrage_bearbeiten
    L->>V: anfrageAnnehmen → Status "angenommen"

    S->>W: Vermittlung bezahlen (10 €)
    W->>L: schueler_konto_bezahlen
    L->>V: schuelerBezahltSetzen
    V->>M: Zustellung Trefferliste (E-Mail/Telefon/Post)

    S->>W: Chat schreiben
    W->>L: nachricht_senden
    L->>V: nachrichtSenden (Verbindung geprüft)
    T->>W: Chat antworten
    L-->>W: chat_verlauf (inkl. Anfragenachricht)
```

---

## 4. Begründung von Entwurfsentscheidungen

| Entscheidung | Begründung |
|---|---|
| **Schichtenmodell (Präsentation / Logik / Verwaltung / Fachklassen)** | Beide Frontends (Web + Desktop) sollen exakt gleich funktionieren. Die Trennung verhindert Doppellte implementierung von den Inhatlten: GUI-Code enthält keine Vermittlungslogik, die Verwaltung kann widerum nicht auf HTML/Tkinter Details zugreifen. |
| **Fassade `Vermittlung`** | GUI muss nur eine Klasse kennen. Interne Änderungen (z. B.  ein neuer Dienst) zerstören die GUI nicht. |
| **Vererbung `Person → Lehrkraft/Nachhilfesuchender`** | Beide Rollen teilen dieselben personenbezogenen Daten (Anforderung 1/2). Gemeinsame Attribute und Methoden stehen genau einmal in `Person`. |
| **Aggregation Angebotsprofile (1:n)** | Die Aufgabenstellung fordert fachbezogene Angebote: Eine Lehrkraft kann Mathematik für Kl. 1–6 und Englisch für Kl. 7–10 anbieten. Ein einzelnes „Angebot"-Attribut würde das nicht abbilden. |
| **JSON als Hintergrundspeicher** | Für ein kleines Projet finden  wir das  angemessen: keine Installation eines DB-Servers, die Datei ist gut lesbar und präsentierbar, alle Operationen laufen im Arbeitsspeicher (durch Preloading) und sind dadurch schnell. Nachteil: keine Zwischensicherungen und gleichzeitige Bearbeitung — akzeptabel, da die AnwendungSingle-User-Lokal läuft. |
| **Hash statt Klartext-Passwort** | Auch in einem Schulprojekt möchten wir und sollten Passwörter nicht lesbar in Daten liegen. SHA-256 ist standardmäßig in Pythons `hashlib` enthalten (keine externe Abhängigkeit). |
| **Fiktive Zahlung / fiktives Mailprogramm** | Die Aufgabenstellung verlangt kein echtes Bezahlsystem und schreibt für den Email-Verkehr ein „eigenes Programm" vor. Unsere Simulation hält das Projekt lauffähig ohne Kontexte/Banken/SMTP. |
| **PLZ-Katalog statt Geo-API** | Offline-Fähigkeit und keine Registrierung bei einem externen Dienst. Die grobe Regionalauflösung reicht für die Demonstration der Umkreissuche (siehe Kapitel 5.1). |
| **Ein Zustellungs-/Chat-Datenmodell in derselben users.json** | Eine Datei pro Projekt macht Backups und Präsentation trivial. Getrennte Schlüssel (`anfragen`, `nachrichten`) innerhalb des Dictionaries halten die Rollen sauber getrennt. |
| **Honorarprüfung als Spannen-Überlappung** | Schüler gibt „10–20 €" an, Lehrkraft „15–25 €". Passt, wenn sich die Spannen schneiden — strengeres „Wert in Spanne" würde zu viele Treffer verlieren. |

---

## 5. Erläuterung von Algorithmen

### 5.1 Haversine-Formel (Umkreissuche) — `verwaltung/geodienst.py`

**Problem:** Entfernung zwischen zwei Punkten auf einer Kugel (Erde) aus
Breiten-/Längengraden berechnen.

**Herkunft:** Die Haversine-Formel ist ein Verfahren der
Sphärischen Trigonometrie; sie wird in dieser Form u. a. in
R. W. Sinnott, *Virtues of the Haversine*, Sky and Telescope **68** (1984) 159
beschrieben und ist in zahlreichen Fachbüchern der Informatik/Geoinformatik
referenziert (siehe [Literatur](#13-literatur), Abschnitt 13.1 und 13.3).
Die Implementierung im Projekt folgt der Standardformel wie in
„Haversine formula" dokumentiert (u. a. [Wikipedia: Haversine formula](https://en.wikipedia.org/wiki/Haversine_formula)).

**Idee:** Auf einer Kugel mit Radius R ist der Großkreis-Abstand zweier Punkte

```
a = sin²(Δφ/2) + cos(φ1) · cos(φ2) · sin²(Δλ/2)
c = 2 · atan2(√a, √(1−a))          (alternativ: 2·asin(√a))
d = R · c
```

mit Breitengraden φ (in Bogenmaß), Längengraden λ und Erdradius R ≈ 6371 km.

**Implementierung im Projekt:**

```python
def _entfernungKoordinaten(self, a: tuple, b: tuple) -> float:
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a_wert = (math.sin(dlat / 2) ** 2
              + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2)
    return 2 * self.ERD_RADIUS_KM * math.asin(math.sqrt(a_wert))
```

Wir haben die Mathematik dahinter am Anfang selbst nicht vollständig verstanden, um das Ziel jedoch umzusetzen mussten wir schließlich die Formeln aus dem Internet nutzen.
Im Nachfolgenden versuchen wir die Formel so zu erklären, wie wir sie verstanden haben.

**Erklärung Schritt für Schritt:**
1. Grade → Bogenmaß (`math.radians`), da trigonometrische Funktionen mit
   Radianten arbeiten.
2. `dlat`/`dlon` = Koordinatendifferenzen.
3. `a_wert` entspricht dem **haversin** des Zentrenwinkels: halbe
   Breitendifferenz quadriert plus Cosinus-Produkt mal quadrierte
   Längendifferenz.
4. `2·R·asin(√a)` = Bogenlänge = gesuchte Distanz in km.

**Warum Haversine?** Für kleine Distanzen (Städte innerhalb Deutschlands)
reichte auch eine planare Näherung, die Haversine ist aber numerisch stabil
auch bei sehr kleinen Distanzen (kein „Nah-Erdradius-Problem" wie bei
Kosinus-Formeln) und mit wenigen Zeilen implementiert.

**PLZ-Auflösung:** Der Geo-Dienst hält einen Katalog bekannter PLZ mit
Näherungskoordinaten (`PLZ_KATALOG`) welche wir von Wikipedia kopiert haben und regionale Ersatzzentren je
PLZ-Erststelle (`REGIONS_ZENTREN`). Ist eine PLZ unbekannt, liefert
`holeKoordinaten()` `None` — und `istImUmkreis()` **schließt den Ort nicht
aus** (keine Benachteiligung durch Datenlücken):

```python
def istImUmkreis(self, plz_zentrum, plz_ziel, umkreis_km) -> bool:
    if not umkreis_km or umkreis_km <= 0:
        return True
    entfernung = self.entfernungKm(plz_zentrum, plz_ziel)
    if entfernung is None:
        return True
    return entfernung <= float(umkreis_km)
```

### 5.2 Passwort-Hashing (SHA-256) — `gui/logik/daten_logik.py`

**Problem:** Passwörter dürfen nicht im Klartext in der `users.json` liegen.

**Verfahren:** SHA-256 (Secure Hash Algorithm, 256 Bit) ist eine
kryptographische Hashfunktion des US-amerikanischen NIST-Standards FIPS 180-4
([NIST FIPS 180-4](https://nvlpubs.nist.gov/nvlpubs/FIPS/NIST.FIPS.180-4.pdf)).
Sie ist eine **Einwegfunktion**: aus dem Hash ist das Passwort praktisch nicht
rekonstruierbar. Python stellt sie fertig in `hashlib` bereit.

**Registrieren** (Passwort wird gehasht und nur der Hash gespeichert):

```python
def _hash(passwort):
    return hashlib.sha256((passwort or "").encode("utf-8")).hexdigest()
```

**Login** (eingegebenes Passwort wird wieder gehasht, Hashes verglichen):

```python
def benutzer_anmelden(benutzername, passwort):
    eintrag = _vermittlung.holeNutzer(benutzername)
    if not eintrag:
        return False
    return eintrag.get("passwort") == _hash(passwort)
```

**Eigenschaft:** Der Vergleich `gespeicherter_hash == hash(eingabe)` gelingt
nur bei korrektem Passwort. Ein Blick in die JSON-Datei verrät kein Passwort.
(Bewusste Vereinfachung des Schulprojekts: kein „Salting"; für produktive
Systeme würde man salt + bcrypt/argon2 verwenden.)

### 5.3 Matching-Algorithmus (Suchdienst) — `verwaltung/suchdienst.py`

**Ablauf für jeden Lehrkraft-Eintrag:**

```
für jede aktive Lehrkraft:
    für jedes Angebotsprofil der Lehrkraft:
        1. Fach im Suchprofil?            (Fächer-Liste oder leer = egal)
        2. Klassenstufe angeboten?        (leere Liste = alle)
        3. Schultyp gleich?               (leer = egal)
        4. Honorar-Spanne überlappt Suchpreis-Spanne?
        5. Lehrkraft im Umkreis?
        → wenn 1–5 erfüllt: Treffer aufnehmen
```

**Spannen-Überlappung** (Schüler sucht 10–20 €, Lehrkraft bietet 15–25 € →
Treffer, weil sich 15–20 schneiden):

```python
if angebot.honorarVon > suchprofil.preisBis or angebot.honorarBis < suchprofil.preisVon:
    return False   # Spannen überlappen nicht
```

Komplexität: O(k·p) mit k = Anzahl Lehrkräfte, p = Profile pro Lehrkraft —
für die Größenordnung des Projekts (50 Nutzer, je 1–3 Profile) ungefährlich. Auf Leetcode habe ich angefangen zu versuchen die Komplexitäten und Laufzeiten zu optimieren, was ich auch hier fortführen wollte.

### 5.4 Jahreszahlung / automatische Deaktivierung — `verwaltung/lehrkraftdienst.py`

```
beim Programmstart (Vermittlung.__init__):
    für jede Lehrkraft mit registrierungBezahlt = True:
        ablaufdatum = letzte Zahrungsdatum + 365 Tage
        wenn heute > ablaufdatum:
            status = "inaktiv"
            registrierungBezahlt = False
            Zahlungsaufforderung erstellen (Mailprogramm/Postausgang)
```

Das Prüfen beim Start statt per Timer ist eine bewusste Vereinfachung: Nach
jedem Neustart ist der Zustand korrekt, ohne dass im Hintergrund ein
Zeitdienst laufen müsste.

---

## 6. Spezifikation der Fachklassen

Konvention: Alle Klassen speichern ihren Zustand in Attributen und bieten
`alsDict()` (Objekt → JSON-Dict) und `ausDict()` (JSON-Dict → Objekt) an.

### 6.1 Klasse `Person` (`fachklassen/person.py`, AK)

Basisklasse aller Beteiligten.

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `__init__` | name: str, vorname: str, geburtsdatum: str, geschlecht: str, adresse: Adresse, telefonnummer: str, email: str | — | Initialisiert alle personenbezogenen Attribute |
| `holeVollstaendigenNamen()` | — | str | „Vorname Nachname" |
| `alsDict()` | — | dict | Person als JSON-Dictionary (inkl. Adresse) |

### 6.2 Klasse `Adresse` (`fachklassen/adresse.py`, AK)

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `__init__` | strasse, hausnummer, plz, ort (str) | — | Initialisiert die Adressfelder |
| `holeVollstaendigeAdresse()` | — | str | „Strasse Hausnummer, PLZ Ort" |
| `istVollstaendig()` | — | bool | True, wenn alle vier Felder gefüllt sind |
| `alsDict()` | — | dict | Adresse als Dictionary |
| `ausDict(daten)` **(statisch)** | daten: dict | Adresse | Erzeugt Adresse aus Dictionary (fehlende Felder = `""`) |

### 6.3 Klasse `Suchprofil` (`fachklassen/suchprofil.py`, FB, Umkreis: AK)

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `__init__` | klassenstufe: int = 0, schultyp: str = "", schulname: str = "", faecher: list = None, preisVon: int = 0, preisBis: int = 0, umkreisKm: int = 0, plz: str = "" | — | Initialisiert das Suchprofil; 0/leer = keine Einschränkung |
| `passtFach(fach)` | fach: str | bool | True, wenn fach in `faecher` |
| `enthaeltPreis(honorar)` | honorar: int | bool | True, wenn preisVon ≤ honorar ≤ preisBis |
| `alsDict()` | — | dict | Suchprofil inkl. Umkreis/PLZ als Dictionary |
| `ausDict(daten)` **(statisch)** | daten: dict | Suchprofil | Erzeugt Suchprofil aus Dictionary |

### 6.4 Klasse `Angebotsprofil` (`fachklassen/angebotsprofil.py`, AK)

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `__init__` | fach: str = "", klassenstufe: list = None, schultyp: str = "", honorarVon: int = 0, honorarBis: int = 0 | — | Initialisiert ein Angebot; Klassenstufen-Liste darf leer (= alle) sein |
| `passtKlassenstufe(klassenstufe)` | klassenstufe: int | bool | True, wenn Klasse angeboten wird |
| `inPreisspanne(preis)` | preis: int | bool | True, wenn honorarVon ≤ preis ≤ honorarBis |
| `alsDict()` | — | dict | Angebot als Dictionary |
| `ausDict(daten)` **(statisch)** | daten: dict | Angebotsprofil | Erzeugt Angebot aus Dictionary |

### 6.5 Klasse `Zahlung` (`fachklassen/zahlung.py`, AK)

Konstanten: `STATUS_OFFEN = "offen"`, `STATUS_BEZAHLT = "bezahlt"`.

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `__init__` | betrag: float = 0.0, datum: str = "", status: str = STATUS_OFFEN | — | Initialisiert eine Zahlung im Status „offen" |
| `bezahlen()` | — | None | Setzt Status auf „bezahlt" und Datum auf heute |
| `istBezahlt()` | — | bool | True, wenn Status = „bezahlt" |
| `alsDict()` | — | dict | Zahlung als Dictionary |
| `ausDict(daten)` **(statisch)** | daten: dict | Zahlung | Erzeugt Zahlung aus Dictionary |

### 6.6 Klasse `Lehrkraft` (`fachklassen/lehrkraft.py`, FB) — erbt `Person`

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `__init__` | Personendaten, kontaktart: int (1=E-Mail, 2=Telefon, 3=Post, 0=offen), status: str | — | Ruft `Person.__init__` auf; angebotsprofile = [], registrierungBezahlt = False, zahlung = Zahlung() |
| `fuegeAngebotsprofilHinzu(profil)` | profil: Angebotsprofil | None | Hängt ein Angebot an |
| `entferneAngebotsprofil(index)` | index: int | bool | Löscht Angebot am Index; True bei Erfolg |
| `bezahleRegistrierung(betrag)` | betrag: float | None | Verbucht Zahlung (via Zahlung-Objekt) und setzt registrierungBezahlt = True |
| `alsDict()` | — | dict | Lehrkraft inkl. Angebote/Zahlung als Dictionary |
| `ausDict(daten)` **(statisch)** | daten: dict | Lehrkraft | Erzeugt Lehrkraft aus Dictionary (mit allen Angeboten) |

### 6.7 Klasse `Nachhilfesuchender` (`fachklassen/nachhilfesuchender.py`, FB) — erbt `Person`

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `__init__` | Personendaten, suchprofil: Suchprofil, benachrichtigungsart: str = "E-Mail" | — | Ruft `Person.__init__` auf |
| `holeSuchprofil()` | — | Suchprofil | Liefert das Suchprofil |
| `alsDict()` | — | dict | Suchender inkl. Suchprofil als Dictionary |

### 6.8 Verwaltungsklassen (Auswahl, alle FB)

**`Datenverwaltung`** — Arbeitsspeicher + Persistenz:

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `laden()` | — | dict | users.json lesen; legt leere Datei an, wenn fehlend |
| `speichern()` | — | None | Arbeitsspeicher → users.json (UTF-8, pretty-print) |
| `hinzufuegen(benutzername, eintrag)` | benutzername: str, eintrag: dict | bool | Fügt Nutzer hinzu, wenn Name frei; True bei Erfolg |
| `hole(benutzername)` | benutzername: str | dict | Nutzerdaten oder leeres dict |
| `existiert(benutzername)` | benutzername: str | bool | True, wenn Name belegt (nur dict-Einträge zählen) |
| `alleLehrkraefte()` | — | list | Alle Einträge mit rolle = „lehrkraft" |

**`Suchdienst`** — Matching (siehe 5.3):

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `findeTreffer(suchprofil)` | suchprofil: Suchprofil | list | Alle passenden Angebote (inkl. Name, Kontaktart, Profil) |
| `istTreffer(suchprofil, angebot)` | suchprofil, angebot | bool | Fach/Klassenstufe/Schultyp/Honorar-Prüfung |
| `istImUmkreis(suchprofil, lehrkraft_eintrag)` | … | bool | Delegiert an GeoDienst (siehe 5.1) |

**`Lehrkraftdienst`** — Zahlungen:

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `pruefeZahlung(benutzername)` | benutzername: str | bool | Registriert bezahlt **und** aktuell (≤ 1 Jahr) |
| `istZahlungAktuell(eintrag)` | eintrag: dict | bool | Letzte Zahlung ≤ 365 Tage her |
| `bezahleRegistrierung(benutzername, betrag=10.0)` | … | (bool, str) | Erstzahlung verbuchen → „aktiv" |
| `bezahleJahresbeitrag(benutzername, betrag=10.0)` | … | (bool, str) | Jahreszahlung verbuchen → wieder „aktiv" |
| `pruefeAlleJaehrlicheZahlung()` | — | list | Alle abgelaufenen Lehrkräfte deaktivieren + Aufforderung schreiben |
| `erstelleZahlungsaufforderung(...)` | benutzername, empfaenger, email | dict | Schreiben in Postausgang |

**`Vermittlungsanfragen`** — Lebenszyklus:

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `anfrageSenden(schuelername, lehrkraftname, fach, nachricht="")` | … | (bool, str) | Anfrage „offen" anlegen (Doppel-Offene verhindert) |
| `anfrageAnnehmen(lehrkraftname, anfrage_id)` | … | (bool, str) | Status → „angenommen" |
| `anfrageAblehnen(lehrkraftname, anfrage_id)` | … | (bool, str) | Status → „abgelehnt" |
| `anfragenFuerLehrkraft(name, status=None)` | … | list | Gefilterte Anfragenliste |
| `anfragenFuerSchueler(name)` | … | list | Anfragenliste des Schülers |
| `istKontaktErlaubt(schuelername, lehrkraftname)` | … | bool | Anfrage angenommen **und** Schüler bezahlt |
| `schuelerBezahltSetzen(name, betrag=10.0)` | … | (bool, str) | Vermittlungsgebühr verbuchen + Trefferliste zustellen |
| `anfrageMitId(anfrage_id)` | anfrage_id: str | dict | Einzelne Anfrage |

**`Nachrichten`** — Chat:

| Methode | Parameter | Rückgabe | Funktion |
|---|---|---|---|
| `nachrichtSenden(absender, empfaenger, text)` | … | (bool, str) | Nachricht speichern, nur bei bestehender Verbindung |
| `chatVerlauf(a, b)` | a, b: str | list | Alle Nachrichten zwischen beiden |
| `chatPartner(benutzername)` | benutzername: str | list | Alle Nutzer mit angenommener Anfrage |

**`GeoDienst`** — siehe 5.1: `holeKoordinaten(plz)`, `entfernungKm(plzA, plzB)`, `istImUmkreis(zentrum, ziel, km)`.

**`Fachverwaltung`**: `ladeFachliste()`, `istGueltigesFach(fach)`, `filterGueltigeFaecher(faecher)`, `anzahlLehrkraefteProFach()`.

**`Mailprogramm`**: `sendeMail(empfaenger, betreff, text) → dict`, `alleMails() → list`.

**`Vermittlung`** (Fassade, FB): `laden()`, `registrieren()`, `holeNutzer()`, `findeTreffer()`, `anfrageSenden()`, `anfrageAnnehmen()`, `anfrageAblehnen()`, `kontaktErlaubt()`, `schuelerBezahltSetzen()`, `jahresbeitragBezahlen()`, `nachrichtSenden()`, `chatVerlauf()`, `chatPartner()`, `faecherMitAnzahl()`.

---

## 7. GUI

### 7.1 Zwei Oberflächen, eine Logik

Beide Oberflächen nutzen dieselben Logik-Funktionen, deshalb sind Abläufe und
Meldungen identisch. Die Tkinter-Variante imitiert Flask-Formularobjekte mit
einer kleinen Helferklasse `_Form` (`get()`/`getlist()`), damit beide GUIs
denselben Code aufrufen können.

### 7.2 Screens (Website)

| Nr. | Screen | Route | Inhalt |
|---|---|---|---|
| 1 | Startseite | `/` | Hero, Feature-Kacheln, Login/Registrierung |
| 2A | Login | `/login` | Benutzername + Passwort |
| 2B | Registrierung | `/register` | Rollenauswahl, personenbezogene Daten, rollenspezifisches Profil |
| 3 | Dashboard | `/dashboard` | Navigationskacheln nach Rolle |
| 5 | Fächerübersicht | `/faecher` | Fachliste mit Anzahl aktiver Lehrkräfte; Schüler haken Fächer ab |
| 5a | Suche | `/suche` | Filterleiste (Profil/Alle/Fach), Trefferkarten mit Anfrage-Formular |
| 5b–d | Anfragen/Kontakt/Zahlung | `/meine_anfragen`, `/kontakt/...`, `/konto_bezahlen` | Statusverfolgung, Freischaltung |
| 6 | Anfragen Lehrkraft | `/anfragen_lehrkraft` | Offene Anfragen mit Annehmen/Ablehnen |
| 6z | Gebühren | `/zahlung` | Registrierung/Jahresbeitrag, Gültigkeit bis |
| 7 | Konto | `/konto` | Profildaten bearbeiten, Passwort ändern |
| 8 | Chat | `/chat`, `/chat/<name>` | Partnerliste, Verlauf, Eingabe |

### 7.3 Benutzungsführung

- **Status-Badges** (offen/angenommen/abgelehnt) farbcodiert.
- **Meldungen** (erfolg/fehler) nach jeder Aktion.
- **Filterleiste** verhindert die Verwirrung „Fächer-Seite zeigt 1 Lehrkraft,
  Suche 0" (Problemlösung 1.10 der Doku `schwierigkeiten-und-tests.md`).
- **Chat** zeigt die Anfragenachricht als erste Nachricht, wenn noch nichts
  geschrieben wurde (Erwartungserwartung des Nutzers).
- Desktop-GUI folgt denselben Screens (Seitenwechsel statt Routen).

### 7.4 Bedienungssicherheit

- Anfragen ohne Verbindung blockiert (`„Ihr seid noch nicht verbunden!“`).
- Zahlung nur nötig, wo die Aufgabenstellung es verlangt; Zustand wird immer
  angezeigt („Zahlung gültig bis …").
- Keine Sackgassen: leere Listen erklären, was zu tun ist.

---

## 8. Quelltext: Struktur und Dokumentation

### 8.1 Projektstruktur

```
Nachhilfe-Vermittlung-InformatikQ1/
├── main.py                     (AK) Flask-Start mit Preloading
├── main_tk.py                  (AK) Desktop-Start
├── gui/
│   ├── app.py                  (AK) Flask-App, Blueprint, 404
│   ├── logik/daten_logik.py    (FB+AK) Kleberschicht
│   ├── routen/haupt_routen.py  (AK+FB) alle Routen
│   ├── templates/*.html        Screens
│   └── static/css/style.css    Stylesheet
├── gui_tk/hauptfenster.py      (FB+AK) Desktop-GUI
├── verwaltung/                 (FB, 2× mit AK) Dienste
├── fachklassen/                (AK: 4, FB: 2, gemischt: 1)
├── daten/users.json            Persistenz
├── daten/fake_accounts.py      (FB) Testdaten
└── tests/                      Logik- + Website-Tests
```

### 8.2 Dokumentationsregeln im Quelltext (umgesetzt)

- **Dateikopf** in jeder Datei: Dateiname, Autor(en), Version.
- **Schnittstellenbeschreibung**: Jede öffentliche Methode trägt einen
  Docstring mit Funktion und Rückgabewert (vgl. Vorlage „istPrimzahl").
- **Sprechende deutsche Bezeichner**: `benutzer_anmelden`,
  `anzahlLehrkraefteProFach`, `istZahlungAktuell`, `postausgang`,
  `ablaufdatum`, `umkreisKm` …
- Konventionen: Variablen/Methoden klein mit Großbuchstaben pro Wortteil
  (`holeVollstaendigenNamen`), Klassen groß (`Datenverwaltung`), GUI-Klassen
  mit Endung GUI (in Tk: `Hauptfenster`).
- Kommentare nur dort, wo sich der Sinn nicht sofort erschließt (z. B.
  Haversine-Schritte, Spannen-Überlappung).

### 8.3 Quelltextanlage

Die Quelltexte liegen vollständig im Repository (digiatale Anlage):
`main.py`, `main_tk.py`, `gui/`, `gui_tk/`, `verwaltung/`, `fachklassen/`,
`tests/`, `daten/`. Start: `python main.py` (Website) bzw.
`python main_tk.py` (Desktop).

---

## 9. Realisierung und Korrektheit

### 9.1 Erfüllung der Anforderungen

| Anforderung | Umsetzung | Ort |
|---|---|---|
| Registrierung Schüler (alle Daten) | Formular → Fachklassen → users.json | daten_logik.py |
| Registrierung Lehrkraft + fachbezogene Angebote | Angebotsprofile-Liste | daten_logik.py, lehrkraft.py |
| Zuordnungsfunktion | Suchdienst mit 5 Kriterien + Umkreis | suchdienst.py |
| Liste mit Name/Fach/Kontakt | Treffer enthalten Name, Fach, Kontaktart, Honorar | suchdienst.py |
| Registrierung 10 €, nur bezahlt gefunden | Fiktive Zahlung bei Registrierung | lehrkraftdienst.py |
| Vermittlung 10 € + Zustellung nach Benachrichtigungsart | schuelerBezahltSetzen + Mailprogramm/Telefon/Post-Ausgabe | vermittlungsanfragen.py |
| Umkreissuche | GeoDienst (Haversine) | geodienst.py |
| Jährliche Zahlung + Auto-Deaktivierung + Schreiben | pruefeAlleJaehrlicheZahlung + Zahlungsaufforderung | lehrkraftdienst.py |
| Email-Verkehr eigenes Programm | Mailprogramm (Postausgang) | mailprogramm.py |
| Chat nach Annahme | Nachrichten-Klasse | nachrichten.py |

### 9.2 Anspruchsniveau

- Zwei vollständige Frontends auf **einer** Logikbasis (unüblich in
  Schulprojekten, erhöht aber Testbarkeit deutlich).
- Erweiterungen der Aufgabenstellung (Umkreis + Jahreszahlung) voll umgesetzt.
- Eigene Testsuiten (Logik + HTTP-Integration) mit 35 automatisierten Checks.

### 9.3 Korrektheit

- **Syntax:** Alle Dateien kompilieren (`python -m py_compile`), beide Testsuiten
  laufen grün (Logik 22/22, Website 13/13).
- **Semantik:** Regeln aus der Aufgabenstellung sind 1:1 abgebildet (siehe
  Tabelle 9.1). Randfälle (unbekannte PLZ, leere Spannen, doppelte Anfragen,
  Chat vor Annahme) werden abgefangen.
- Bekannte Vereinfachungen (dokumentiert): fiktive Zahlung, fiktiver
  Email-Verkehr, PLZ-Katalog begrenzt, kein Salting beim Passwort-Hash.

---

## 10. Testdesign und Testprotokoll

### 10.1 Testprozedere (und warum)

**Drei Ebenen:**

1. **Logik-Tests** (`tests/test_vermittlung.py`) — testen die Fachlogik direkt,
   unabhängig von GUI. Begründung: Änderungen an Templates/Tkinter dürfen die
   Kernregeln nicht brechen; schnelle Ausführung; nutzt eigene
   Test-JSON-Datei statt der echten Daten.
2. **Website-Integrationstests** (`tests/test_websiteserver.py`) — testen über
   den Flask-Testclient echte HTTP-Abläufe inkl. Session. Begründung: deckt
   Routing, Templates und Formularverarbeitung ab.
3. **Manuelle Zwei-Frontend-Durchspiele** — Registrierung/Login je Rolle in
   Website **und** Tkinter, komplettes Kennenlernen bis Chat. Begründung:
   prüft, dass beide Oberflächen dieselbe Logik aufrufen.

**Testdaten:** `daten/fake_accounts.py` erzeugt 30 Lehrkräfte + 22 Schüler
(Passwort `test123`), **alle unbezahlt** — so lassen sich Zahlung, Auffindbarkeit
und Deaktivierung realistisch durchspielen. Für automatische Tests wird die
users.json durch eine temporäre Datei ersetzt (`daten/test_users_website.json`),
damit echte Daten unberührt bleiben.

### 10.2 Testprotokoll Logik-Tests (Auswahl, Ergebnis: 22/22 OK)

| Nr. | Testfall | Erwartet | Ergebnis |
|---|---|---|---|
| 1 | Registrierung Lehrkraft (Web-Formularstruktur) | Account + 10 € fiktiv bezahlt | OK |
| 2 | Registrierung Schüler (Tkinter-Formularstruktur) | Account + Suchprofil | OK |
| 3a | Login korrekt (beide Rollen) | True | OK |
| 3b | Login falsches Passwort | False | OK |
| 3c | Login unbekannter Name | False | OK |
| 4 | Zahlungstatus nach Registrierung | pruefeZahlung = True | OK |
| 5 | Suche mit Suchprofil | Lehrkraft in Trefferliste | OK |
| 6 | Anfrage senden | Status „offen", Doppelanfrage blockiert | OK |
| 7 | Chat **vor** Annahme | abgelehnt („nicht verbunden") | OK |
| 8 | Anfrage annehmen | Status „angenommen" | OK |
| 9 | Schüler zahlt 10 € | kontoBezahlt + Zustellungs-Mail | OK |
| 10 | Chat nach Annahme | beide Nachrichten im Verlauf | OK |
| 11 | Chat-Partnerlisten beider Seiten | korrekt | OK |
| 12 | Kontodaten (beide Rollen) | Suchprofil/Zahlung, Angebot/Registrierung | OK |

### 10.3 Testprotokoll Website (Ergebnis: 13/13 OK)

| Nr. | Szenario (HTTP) | Erwartet | Ergebnis |
|---|---|---|---|
| 1 | Registrierung Lehrkraft/Schüler per POST /register | Login-Screen + Meldung „fiktiv bezahlt" | OK |
| 2 | Login beider Rollen → /dashboard | Rolle angezeigt | OK |
| 3 | POST /zahlung (Lehrkraft) | 200, Zahlung verbucht | OK |
| 4 | /suche (Schüler) | Lehrkraftname in Trefferliste | OK |
| 5 | POST /anfrage/<lehrkraft> | Meldung „Anfrage gesendet!" | OK |
| 6 | Lehrkraft: /anfragen_lehrkraft + Annahme | Anfrage sichtbar/angenommen | OK |
| 7 | Schüler zahlt → /kontakt/<lehrkraft> | Kontaktdaten sichtbar | OK |
| 8 | Chat POST beidseitig | beide Nachrichten im Verlauf | OK |
| 9 | /suche?modus=profil (Lehrkraft) | 0 Treffer (kein Suchprofil) | OK |

### 10.4 Manuelle Szenarien

| Szenario | Beobachtung |
|---|---|
| Umkreis 50 km, PLZ 10115 (Berlin) | Nur Berliner/nahe Lehrkräfte in Trefferliste |
| Umkreis 0 | Umkreisfilter aus, fachliche Treffer ohne Ortsfilter |
| Jahreszahlung rückdatiert (> 1 Jahr) | Beim Neustart: Lehrkraft „inaktiv", Zahlungsaufforderung im Postausgang/Konsole |
| Fachfilter aus Fächer-Seite | Anzahl auf Fächer-Seite = Trefferzahl in der Fachsuche |
| Tkinter Konto speichern | Kein Absturz (Bugfix 1.11), Änderungen in users.json |
| Anfragenachricht im Chat | Erscheint als erste Nachricht mit Hinweis „Anfragenachricht" |

---

## 11. Prozessdokumentation und Reflexion

### 11.1 Arbeitsschritte (Reihenfolge + Zeitbedarf)

| Phase | Arbeitsschritt | Zeitbedarf (ca.) |
|---|---|---|
| 1 | Anforderungsanalyse, Aufgabenstellung zerlegen, Requirements-Liste | 3 h |
| 2 | OOA/OOD: Fachklassen + Verwaltung entwerfen, Klassendiagramm | 4 h |
| 3 | Fachklassen implementieren (Person-Vererbungshierarchie, alsDict/ausDict) | 5 h |
| 4 | Verwaltungsschicht (Datenverwaltung, Dienste, Vermittlung-Fassade) | 8 h |
| 5 | Website (Flask, Templates, CSS) | 10 h |
| 6 | Desktop-GUI (CustomTkinter) auf derselben Logik | 6 h |
| 7 | Suchdienst + Matching-Regeln | 3 h |
| 8 | Zahlungsmodell (Registrierung/Vermittlung/Jahreszahlung) + Mailprogramm | 4 h |
| 9 | Umkreissuche (GeoDienst, Suchprofil-Erweiterung, GUI-Felder) | 4 h |
| 10 | Chat (Nachrichten-Klasse, beide GUIs, Anfragenachricht) | 4 h |
| 11 | Tests (Logik + Website-Integration) schreiben und laufen lassen | 5 h |
| 12 | Bugfixes aus Tests (Fächer/Suche-Inkonsistenz, UnboundLocalError, Chat-Größe) | 4 h |
| 13 | Dokumentation (UML, Schwierigkeiten, Projekt-Doku, Präsentationsplan) | 6 h |
| **Σ** | | **≈ 66 h** |

Arbeitsverteilung: Fabian Bormeister vor allem Verwaltungsschicht, Fachklassen
Kern, Tests, Geodienst/Zahlung; Anton Kruppa vor allem Web-Grundgerüst,
Templates, Registrierung/Suchprofil-Abschnitte, Desktop-GUI-Abschnitte und
Website-Tests. Details: [`praesentation-plan.md`](praesentation-plan.md).

### 11.2 Lernfortschritt / Reflexion

**Was gut lief**
- Die frühe Entscheidung „eine Logik, zwei Frontends" hat sich mehrfach
  ausgezahlt: Jede neue Funktion (Umkreis, Chat, Filter) musste nur **einmal**
  implementiert werden und war sofort in beiden GUIs da.
- Tests von Anfang an mitzuführen hat mehrere Regressionen sofort sichtbar
  gemacht (z. B. Zahlungsregeln nach Umbau auf 10 €).

**Was schwierig war**
- **Datenhaltung ohne DB:** Das „Nutzer-dict mit eingebetteten Listen"
  (anfragen/nachrichten) führte anfangs zu Fehlern, weil Listen als
  „Benutzernamen" galten — gelöst mit Typ-Check in `existiert()`.
- **Grenzen zwischen GUI und Logik halten:** Versuchung, direkt auf users.json
  zuzugreifen; sauber wurde es erst mit der `_Form`-Hilfsklasse und der
  Fassade.
- **Konsistenz GUI-Darstellung:** „Fächer-Seite zählt 1, Suche zeigt 0" war ein
  echtes Designproblem (unterschiedliche Filter), nicht nur ein Bug — gelöst
  durch explizite Such-Modi.
- **Tkinter-Scoping-Bug:** Zwei gleichnamige lokale Variablen (`schultyp_menu`)
  in unterschiedlichen GUI-Zweigen erzeugten einen UnboundLocalError beim
  Speichern — sichtbar erst beim echten Bedienen, deshalb jetzt im Testablauf
  verankert.

**Was wir gelernt haben**
- Hashing vs. Verschlüsselung (Einwegfunktion, warum Hashes reichen).
- Haversine/Geodaten und die Frage „wie gehe ich mit unbekannten Daten um?".
- Lebenszyklen als Zustandsmaschinen (Anfrage: offen → angenommen/abgelehnt).
- Test-Isolation durch temporäre Datenfiles.
- Designentscheidungen **dokumentieren**, bevor man sie vergisst.

**Was wir anders machen würden**
- Passwort-Hashing mit Salt von Anfang an (auch wenn es nur Übung ist).
- Frühzeitig ein kleines Logging statt `print`-Ausgaben.
- Die GUI-Screens vor der Implementation als Skizze abstimmen (spart
  Nacharbeiten im CSS/Tkinter-Layout).

---

## 12. Präsentation des Programms

Aufbereiteter Präsentationsplan mit Sprechanteilen, Abschnittsverweisen und
Timing: [`praesentation-plan.md`](praesentation-plan.md).

Kurzüberblick:
- **Benutzersicht:** Startseite → Registrierung (beide Rollen) → Fächer/Suche
  mit Filter → Anfrage → Annahme → Zahlung → Chat. Gezeigt werden Website und
  Desktop parallel (dieselbe Logik, gleiche Meldungen).
- **Entwicklersicht:** Schichtenmodell, Vererbung Person → Lehrkraft/
  Nachhilfesuchender, Fassade Vermittlung, Haversine-Ausschnitt, Hashing,
  Jahreszahlungs-Prüfung — jeweils an der Datei, deren Autor man ist.
- **Probleme & Lösungen:** JSON-Datenmodell, Fächer/Suche-Inkonsistenz,
  Tkinter-Scoping-Bug, Anfragenachricht im Chat (siehe
  [`schwierigkeiten-und-tests.md`](schwierigkeiten-und-tests.md)).

---

## 13. Literatur

### 13.1 Verwendete Algorithmen und Standards

1. Sinnott, R. W.: *Virtues of the Haversine*. Sky and Telescope, Vol. 68,
   Nr. 2 (1984), S. 159. (Herkunft der Haversine-Formel für Großkreis-Distanzen.)
2. National Institute of Standards and Technology (NIST): *Secure Hash Standard
   (SHS)*, FIPS PUB 180-4, August 2015.
   https://nvlpubs.nist.gov/nvlpubs/FIPS/NIST.FIPS.180-4.pdf (Stand: 14.12.2026).
   (SHA-256, Grundlage des Passwort-Hashings.)
3. Wikipedia-Autoren: *Haversine formula*. In: Wikipedia, The Free
   Encyclopedia. https://en.wikipedia.org/wiki/Haversine_formula
   (abgerufen am 14.12.2026). (Referenzformulierung der Formel, an der sich die
   Implementierung orientiert.)
4. Python Software Foundation: *hashlib — Secure hashes and message digests*.
   Python 3 Dokumentation. https://docs.python.org/3/library/hashlib.html
   (abgerufen am 14.12.2026).

### 13.2 Fachbücher (Konzept-/Designgrundlagen)

5. Wied, Alexander; Theis, Thomas: *Einstieg in Python* — Rheinwerk Computing,
   10., aktualisierte und überarbeitete Auflage 2026, Rheinwerk Verlag, Bonn.
   (Objektorientierung, Vererbung, `hashlib`, JSON-Handling in Python.)
6. Theis, Thomas: *Python 3 — Das umfassende Handbuch* — Rheinwerk Computing,
   Rheinwerk Verlag, Bonn. (Flask/Programmstruktur, Exception-Behandlung,
   Modulorganisation.)
7. Shiffman, Daniel: *The Nature of Code* — self published
   (natureofcode.com), Kapitel „Vectors" und „Angles/Trigonometry".
   https://natureofcode.com/vectors/ (abgerufen am 14.12.2026).
   (Anschauliche Erklärung von Winkeln, Bogenmaß und Distanzberechnung auf
   Koordinaten — didaktische Grundlage für die Haversine-Erklärung in 5.1.)

### 13.3 Weitere Quellen

8. Mozilla Developer Network: *HTTP cookies / Session management*.
   https://developer.mozilla.org/en-US/docs/Web/HTTP/Session
   (abgerufen am 14.12.2026). (Grundlagen für die Flask-Session im Login.)
9. Flask-Dokumentation: *Blueprints*, *Testing*.
   https://flask.palletsprojects.com/ (abgerufen am 14.12.2026).
   (Blueprint-Struktur von `gui/routen/haupt_routen.py`, Testclient der
   Website-Tests.)

Alle nicht explizit als Quelle angegebenen Programmteile (Fachklassen,
Verwaltungsschicht, GUIs, Tests) wurden von den Autoren selbst entwickelt;
standardmäßig in Python enthaltene Bibliotheken (`json`, `os`, `math`,
`hashlib`, `datetime`) wurden unverändert verwendet.

---

*Ende der Dokumentation. Quelltexte in digitaler Form: siehe Repository.*
