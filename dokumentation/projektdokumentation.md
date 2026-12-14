

# Projektdokumentation — Nachhilfevermittlung SORGENLOS

**Projekt:** SORGENLOS — digitale Nachhilfevermittlung  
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

**SORGENLOS** ist ein Programm zur Vermittlung von Nachhilfe. Schüler/-innen, die Nachhilfe suchen, und Lehrkräfte können jeweils ein Profil erstellen. Das Programm vergleicht die Suchprofile der Schüler mit den Angeboten der Lehrkräfte. Wenn beide Seiten Interesse haben, können sie eine Anfrage austauschen und anschließend miteinander chatten.

Das Programm besitzt zwei Oberflächen, die auf dieselbe Logik zugreifen:

| Oberfläche | Technologie | Start |
|---|---|---|
| Website | Python + Flask (HTML-Templates, CSS) | `python main.py` → http://127.0.0.1:5000 |
| Desktop | Python + CustomTkinter | `python main_tk.py` |

Beide Oberflächen verwenden das Modul `gui/logik/daten_logik.py`. Dieses greift auf die Verwaltungsschicht (`verwaltung/`) und die Fachklassen (`fachklassen/`) zu. Dadurch müssen Funktionen wie die Suche oder die Anmeldung nicht für jede Oberfläche einzeln programmiert werden.

Die einzelnen Schritte von der Planung bis zur fertigen Anwendung haben wir an den üblichen Ablauf des Software-Engineerings angelehnt: Zuerst haben wir die Anforderungen betrachtet, dann die Klassen und die Struktur des Programms geplant. Danach folgte die Umsetzung der einzelnen Funktionen und zum Schluss wurden die Funktionen getestet und Fehler behoben (vgl. IT-Handbuch für Fachinformatiker, Kapitel Software-Engineering).

Für die Benutzeroberfläche der Website verwenden wir Flask. Dadurch konnten wir die einzelnen Seiten über verschiedene Routen aufrufen (siehe `gui/routen/haupt_routen.py`). Die eigentliche Verarbeitung der Daten findet getrennt von den HTML-Dateien statt. So bleibt die Oberfläche übersichtlich und die Programmlogik kann unabhängig davon bearbeitet werden.

Bei der Programmierung haben wir uns für einen objektorientierten Aufbau entschieden. Dabei werden zusammengehörige Daten und Funktionen in Klassen zusammengefasst. So gibt es beispielsweise die Klasse `Person`, von der die Klassen `Lehrkraft` und `Nachhilfesuchender` abgeleitet sind. Dadurch müssen gemeinsame Eigenschaften wie Name, Vorname und Geburtsdatum nicht mehrfach definiert werden.

---

## 2. Anforderungsdefinition (Benutzersicht)

### 2.1 Ausgangssituation

Schüler/-innen suchen Nachhilfe, die zu ihrem Fach, ihrer Klassenstufe, ihrem Schultyp und ihrem Preisrahmen passt. Lehrkräfte bieten Nachhilfe an. Ohne eine Vermittlungsplattform ist es für beide Seiten schwierig, passende Personen zu finden.

SORGENLOS soll diesen Vorgang vereinfachen, indem die Profile miteinander verglichen werden.

### 2.2 Benutzerrollen

| Rolle | Ziele | Rechte |
|---|---|---|
| Gast | Registrieren oder einloggen | Startseite, Registrierung, Login |
| Nachhilfesuchender (Schüler) | Passende Lehrkraft finden und Kontakt aufnehmen | Fächerübersicht, Suche, Anfragen, Vermittlungszahlung, Chat |
| Lehrkraft | Nachhilfeangebote einstellen und Schüler finden | Angebotsprofile, Gebührenzahlung, Anfragenübersicht, Chat |

Die einzelnen Rollen haben unterschiedliche Aufgaben:

- **Gast:** Kann ein Konto erstellen oder sich mit einem vorhandenen Konto anmelden.
- **Nachhilfesuchender:** Kann ein Suchprofil anlegen, passende Lehrkräfte suchen und Anfragen verschicken. Nach der Annahme einer Anfrage und der erforderlichen Zahlung können die Kontaktdaten freigeschaltet werden.
- **Lehrkraft:** Kann mehrere Nachhilfeangebote erstellen, Anfragen annehmen oder ablehnen und mit verbundenen Schülern chatten.

### 2.3 Fachliche Anforderungen (aus der Aufgabenstellung)

1. **Registrierung Schüler:** Es werden personenbezogene Daten wie Name, Vorname, Geburtsdatum, Geschlecht, Klassenstufe, Schultyp, Schulname, Adresse, Telefonnummer, E-Mail und Benachrichtigungsart gespeichert. Zusätzlich wird ein Suchprofil mit Fächern, Status, Geschlecht und Preisrahmen angelegt. Geschlecht und Status können auch auf „beliebig“ gesetzt werden.
2. **Registrierung Lehrkraft:** Lehrkräfte geben ihre personenbezogenen Daten, Kontaktart und ihren Status an. Außerdem können sie Nachhilfeangebote mit Fach, Klassenstufe, Schultyp, Geschlecht und Honorar erstellen. Klassenstufe und Schultyp gelten jeweils für das einzelne Angebot.
3. **Zuordnungsfunktion:** Das Programm soll passende Lehrkräfte finden und unter anderem Name, Fach und Kontaktinformationen anzeigen.
4. **Zahlungsmodell:** Die Registrierung einer Lehrkraft kostet 10 €. Nur bezahlte Lehrkräfte werden bei der Suche berücksichtigt. Für eine Vermittlung zahlt der Schüler ebenfalls 10 €. Danach wird die Trefferliste entsprechend der gewählten Benachrichtigungsart zugestellt.
5. **Umkreissuche:** Die Suche soll auf einen angegebenen Umkreis begrenzt werden können.
6. **Jährliche Zahlung:** Lehrkräfte zahlen jährlich 10 €. Wenn ein Jahr seit der letzten Zahlung vergangen ist, wird die Lehrkraft deaktiviert und eine Zahlungsaufforderung erstellt.
7. **E-Mail-Verkehr:** Der E-Mail-Verkehr soll über ein eigenes Programm laufen und nicht über einen externen E-Mail-Client.
8. **Chat:** Ein Chat soll möglich sein, sobald eine Anfrage angenommen wurde.

### 2.4 Nichtfunktionale Anforderungen

- Website und Desktop-Version sollen dieselbe Logik verwenden.
- Passwörter sollen nicht im Klartext gespeichert werden. Im Projekt verwenden wir dafür SHA-256.
- Die Bezeichner im Quelltext sollen möglichst verständlich und deutsch sein.
- Jede Klasse soll in einer eigenen Datei liegen und einen Dateikopf mit Dateiname, Autor und Version besitzen.
- Es gibt keine echte Zahlungsabwicklung und keinen echten E-Mail-Server. Diese Funktionen werden im Programm simuliert.

---

## 3. Diagramme des Software-Entwurfs

### 3.1 Architekturübersicht (Schichtenmodell)

Wir haben das Programm in mehrere Schichten aufgeteilt. Die beiden Oberflächen greifen auf dieselbe GUI-Logik zu. Darunter liegen die Verwaltungsdienste und die Fachklassen.

```mermaid
flowchart TD
    subgraph P["Präsentation"]
        W["Website<br/>Flask, HTML und CSS"]
        T["Desktop<br/>CustomTkinter"]
    end

    L["GUI-Logik<br/>gui/logik/daten_logik.py"]

    subgraph V["Verwaltungsschicht"]
        VM["Vermittlung (Fassade)"]
        DV["Datenverwaltung"]
        SD["Suchdienst"]
        LD["Lehrkraftdienst"]
        VA["Vermittlungsanfragen"]
        N["Nachrichten"]
        FV["Fachverwaltung"]
        G["GeoDienst"]
        M["Mailprogramm"]
    end

    subgraph F["Fachklassen"]
        PERS["Person"]
        LK["Lehrkraft"]
        NS["Nachhilfesuchender"]
        SP["Suchprofil"]
        AP["Angebotsprofil"]
        Z["Zahlung"]
        A["Adresse"]
    end

    W --> L
    T --> L
    L --> VM
    VM --> DV
    VM --> SD
    VM --> LD
    VM --> VA
    VM --> N
    VM --> FV
    SD --> G
    LD --> M
    VA --> M
    VM --> F
```

Die Schichten haben folgende Aufgaben:

- **Präsentation:** Hier befinden sich die Website und die Desktop-Oberfläche. Sie nehmen Eingaben entgegen und zeigen Ergebnisse an.
- **GUI-Logik:** `daten_logik.py` verbindet die Oberflächen mit der Verwaltungsschicht.
- **Verwaltungsschicht:** Hier liegen die Funktionen für Suche, Zahlungen, Anfragen, Nachrichten und Datenhaltung.
- **Fachklassen:** Sie bilden die Objekte und Daten des Programms ab, zum Beispiel Personen, Suchprofile und Zahlungen.

### 3.2 Klassendiagramm (OOD)

Das vollständige Klassendiagramm liegt in einer eigenen Datei: [`uml-klassendiagramm.md`](uml-klassendiagramm.md).

Die wichtigsten Beziehungen sind:

- `Lehrkraft` und `Nachhilfesuchender` erben von der gemeinsamen Klasse `Person`.
- Eine Person besitzt eine Adresse.
- Eine Lehrkraft kann mehrere Angebotsprofile besitzen.
- Ein Nachhilfesuchender besitzt ein Suchprofil.
- Die Klasse `Vermittlung` verbindet die verschiedenen Verwaltungsdienste miteinander.
- Der `Suchdienst` verwendet Suchprofile, Angebotsprofile und den `GeoDienst`, um passende Lehrkräfte zu finden.

### 3.3 Sequenzdiagramm: Ablauf einer Vermittlung

Das folgende Diagramm zeigt den grundsätzlichen Ablauf vom Registrieren bis zum Chat.

```mermaid
sequenceDiagram
    actor S as Schüler
    participant W as Website/Desktop
    participant L as daten_logik
    participant V as Vermittlung
    participant D as Datenverwaltung
    actor T as Lehrkraft
    participant M as Mailprogramm

    S->>W: Registrieren und Suchprofil anlegen
    W->>L: benutzer_registrieren(form)
    L->>V: registrieren(eintrag)
    V->>D: Daten speichern

    T->>W: Registrieren und Angebotsprofil anlegen
    W->>L: benutzer_registrieren(form)
    L->>V: Registrierung verbuchen
    V->>D: Status speichern

    S->>W: Lehrkräfte suchen
    W->>L: suche_lehrkraefte
    L->>V: findeTreffer(Suchprofil)
    V-->>W: Trefferliste

    S->>W: Anfrage senden
    W->>L: anfrage_senden
    L->>V: anfrageSenden
    V->>D: Anfrage speichern

    T->>W: Anfrage annehmen
    W->>L: anfrage_bearbeiten
    L->>V: anfrageAnnehmen

    S->>W: Vermittlung bezahlen
    W->>L: schueler_konto_bezahlen
    L->>V: schuelerBezahltSetzen
    V->>M: Trefferliste zustellen

    S->>W: Chatnachricht senden
    W->>L: nachricht_senden
    L->>V: nachrichtSenden
    V->>D: Nachricht speichern
```

---

## 4. Begründung von Entwurfsentscheidungen

| Entscheidung | Begründung |
|---|---|
| **Schichtenmodell** | Website und Desktop-Version sollen dieselben Funktionen verwenden. Durch die Aufteilung müssen wir die Vermittlungslogik nicht doppelt programmieren. |
| **Fassade `Vermittlung`** | Die GUI muss nur mit einer zentralen Klasse arbeiten. Die einzelnen Verwaltungsdienste bleiben dadurch voneinander getrennt. |
| **Vererbung `Person → Lehrkraft/Nachhilfesuchender`** | Beide Rollen haben viele gemeinsame personenbezogene Daten. Diese müssen dadurch nur einmal in `Person` definiert werden. |
| **Mehrere Angebotsprofile pro Lehrkraft** | Eine Lehrkraft kann verschiedene Fächer und Klassenstufen anbieten. Deshalb reicht ein einzelnes Angebotsattribut nicht aus. |
| **JSON als Datenspeicher** | Für unser Projekt ist JSON einfach zu verwenden und benötigt keinen zusätzlichen Datenbankserver. Die Daten lassen sich außerdem gut ansehen. Nachteile sind unter anderem die eingeschränkte Eignung für gleichzeitige Zugriffe und fehlende Datenbankfunktionen. |
| **Hash statt Klartext-Passwort** | Passwörter sollen nicht direkt in der Datei lesbar sein. Dafür verwenden wir die Python-Bibliothek `hashlib`. |
| **Fiktive Zahlung und E-Mail** | Die Aufgabenstellung verlangt keine echte Zahlungsabwicklung und keinen echten E-Mail-Server. Deshalb simulieren wir diese Funktionen im Programm. |
| **PLZ-Katalog statt Geo-API** | Der Geo-Dienst soll ohne Internetverbindung funktionieren. Dafür verwenden wir einen eigenen Katalog mit Näherungskoordinaten. |
| **Eine gemeinsame JSON-Datei** | Die Datenhaltung bleibt dadurch übersichtlich. Nutzer, Anfragen und Nachrichten werden in derselben Datei verwaltet. |
| **Honorarprüfung über überlappende Spannen** | Wenn ein Schüler 10–20 € angibt und eine Lehrkraft 15–25 € verlangt, passen die beiden Profile zusammen, weil sich die Preisbereiche überschneiden. |

---

## 5. Erläuterung von Algorithmen

### 5.1 Haversine-Formel (Umkreissuche) — `verwaltung/geodienst.py`

Für die Umkreissuche müssen wir berechnen, wie weit zwei Orte voneinander entfernt sind. Dafür verwenden wir die Haversine-Formel. Sie berechnet die Entfernung zwischen zwei Punkten auf der Erdoberfläche anhand ihrer geografischen Koordinaten.

Die Formel lautet:

```text
a = sin²(Δφ/2) + cos(φ1) · cos(φ2) · sin²(Δλ/2)
c = 2 · atan2(√a, √(1−a))
d = R · c
```

Dabei stehen:

- `φ1` und `φ2` für die Breitengrade der beiden Orte.
- `λ1` und `λ2` für die Längengrade.
- `Δφ` und `Δλ` für die Unterschiede zwischen den Koordinaten.
- `R` für den Erdradius, ungefähr 6371 km.
- `d` für die gesuchte Entfernung.

**Implementierung im Projekt:**

```python
def _entfernungKoordinaten(self, a: tuple, b: tuple) -> float:
    lat1, lon1 = math.radians(a[0]), math.radians(a[1])
    lat2, lon2 = math.radians(b[0]), math.radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a_wert = (math.sin(dlat / 2) ** 2
              + math.cos(lat1) * math.cos(lat2)
              * math.sin(dlon / 2) ** 2)
    return 2 * self.ERD_RADIUS_KM * math.asin(math.sqrt(a_wert))
```

Wir haben die Formel nicht selbst entwickelt, sondern uns bei der Umsetzung an vorhandenen Erklärungen und Beispielen orientiert. Die einzelnen Schritte verstehen wir folgendermaßen:

1. Zuerst werden die Koordinaten mit `math.radians()` von Grad in Bogenmaß umgerechnet. Das ist nötig, weil die trigonometrischen Funktionen in Python mit Bogenmaß arbeiten.
2. Danach werden die Unterschiede zwischen den Koordinaten berechnet.
3. Aus diesen Unterschieden wird der Wert `a_wert` berechnet.
4. Mit `asin()` und dem Erdradius wird daraus die Entfernung in Kilometern berechnet.

Wir haben die Haversine-Formel gewählt, weil sie für Entfernungen auf der Erdoberfläche geeignet ist und sich mit wenigen Zeilen umsetzen lässt.

**Umgang mit Postleitzahlen:**

Der Geo-Dienst verwendet einen Katalog mit bekannten Postleitzahlen und deren ungefähren Koordinaten (`PLZ_KATALOG`). Zusätzlich gibt es regionale Ersatzzentren (`REGIONS_ZENTREN`). Ist eine Postleitzahl nicht bekannt, kann keine genaue Entfernung berechnet werden. In diesem Fall wird der Ort durch die Umkreissuche nicht automatisch ausgeschlossen.

### 5.2 Passwort-Hashing

Passwörter werden nicht im Klartext gespeichert. Stattdessen wird mit `hashlib` ein SHA-256-Hash berechnet. Beim Login wird das eingegebene Passwort ebenfalls gehasht und mit dem gespeicherten Hash verglichen.

Ein Hash ist keine Verschlüsselung. Er ist dafür gedacht, dass sich der ursprüngliche Wert nicht einfach wiederherstellen lässt. Unsere Umsetzung verwendet allerdings kein Salt. Für eine echte Anwendung wäre ein speziell für Passwörter entwickeltes Verfahren mit Salt, beispielsweise Argon2 oder bcrypt, besser geeignet.

### 5.3 Such- und Matching-Algorithmus

Der Suchdienst vergleicht das Suchprofil eines Schülers mit den Angebotsprofilen der Lehrkräfte. Dabei werden mehrere Bedingungen geprüft:

- Das angebotene Fach muss zum Suchprofil passen.
- Die Klassenstufe muss abgedeckt sein.
- Der Schultyp muss passen, sofern er eingeschränkt wurde.
- Die Honorarspanne muss sich mit dem Preisrahmen des Schülers überschneiden.
- Wenn ein Umkreis angegeben wurde, wird zusätzlich die Entfernung geprüft.
- Lehrkräfte müssen die erforderlichen Zahlungsbedingungen erfüllen, damit sie bei der Suche berücksichtigt werden.

Eine Lehrkraft kann mehrere Angebotsprofile besitzen. Deshalb wird jedes passende Angebot einzeln geprüft. Die Ergebnisse werden anschließend als Trefferliste zurückgegeben.

---

## 6. Spezifikation der Fachklassen

Die Fachklassen bilden die wichtigsten Objekte des Programms ab. Sie enthalten die dazugehörigen Daten und Methoden.

### 6.1 `Person`

`Person` ist die gemeinsame Oberklasse für Lehrkräfte und Nachhilfesuchende. Sie enthält die gemeinsamen personenbezogenen Daten.

**Wichtige Attribute:**

- `name`
- `vorname`
- `geburtsdatum`
- `geschlecht`
- `adresse`
- `telefonnummer`
- `email`

**Wichtige Methoden:**

- `holeVollstaendigenNamen()`
- `alsDict()`

### 6.2 `Lehrkraft`

Die Klasse `Lehrkraft` erbt von `Person`. Zusätzlich speichert sie die Daten, die für eine Lehrkraft wichtig sind.

**Wichtige Attribute:**

- `kontaktart`
- `status`
- `angebotsprofile`
- `registrierungBezahlt`
- `zahlung`

**Wichtige Methoden:**

- `fuegeAngebotsprofilHinzu(profil)`
- `entferneAngebotsprofil(index)`
- `bezahleRegistrierung(betrag)`
- `alsDict()`
- `ausDict(daten)`

### 6.3 `Nachhilfesuchender`

Auch `Nachhilfesuchender` erbt von `Person`. Die Klasse enthält zusätzlich das Suchprofil und die gewählte Benachrichtigungsart.

**Wichtige Attribute:**

- `suchprofil`
- `benachrichtigungsart`

**Wichtige Methoden:**

- `holeSuchprofil()`
- `alsDict()`

### 6.4 `Adresse`

Die Klasse `Adresse` speichert die Adresse einer Person.

**Wichtige Attribute:**

- `strasse`
- `hausnummer`
- `plz`
- `ort`

**Wichtige Methoden:**

- `holeVollstaendigeAdresse()`
- `istVollstaendig()`
- `alsDict()`
- `ausDict(daten)`

### 6.5 `Suchprofil`

Das Suchprofil beschreibt, welche Nachhilfe ein Schüler sucht.

**Wichtige Attribute:**

- `klassenstufe`
- `schultyp`
- `schulname`
- `faecher`
- `preisVon`
- `preisBis`
- `umkreisKm`
- `plz`

**Wichtige Methoden:**

- `passtFach(fach)`
- `enthaeltPreis(honorar)`
- `alsDict()`
- `ausDict(daten)`

### 6.6 `Angebotsprofil`

Ein Angebotsprofil beschreibt ein einzelnes Nachhilfeangebot einer Lehrkraft.

**Wichtige Attribute:**

- `fach`
- `klassenstufe`
- `schultyp`
- `honorarVon`
- `honorarBis`

**Wichtige Methoden:**

- `passtKlassenstufe(k)`
- `inPreisspanne(preis)`
- `alsDict()`
- `ausDict(daten)`

### 6.7 `Zahlung`

Die Klasse `Zahlung` speichert Informationen zu einer Zahlung.

**Wichtige Attribute:**

- `betrag`
- `datum`
- `status`

**Wichtige Methoden:**

- `bezahlen()`
- `istBezahlt()`
- `alsDict()`
- `ausDict(daten)`

### 6.8 Verwaltungsklassen

Neben den Fachklassen gibt es mehrere Klassen in der Verwaltungsschicht:

| Klasse | Aufgabe |
|---|---|
| `Vermittlung` | Verbindet die Verwaltungsdienste und stellt der GUI eine zentrale Schnittstelle bereit. |
| `Datenverwaltung` | Lädt und speichert die Daten in `users.json`. |
| `Suchdienst` | Vergleicht Such- und Angebotsprofile. |
| `Lehrkraftdienst` | Verwaltet Registrierung, Jahresbeiträge und Zahlungsstatus. |
| `Vermittlungsanfragen` | Verwaltet Anfragen und deren Status. |
| `Nachrichten` | Speichert Nachrichten und stellt Chatverläufe bereit. |
| `GeoDienst` | Berechnet Entfernungen und prüft den Umkreis. |
| `Mailprogramm` | Simuliert den E-Mail-Versand und verwaltet den Postausgang. |
| `Fachverwaltung` | Verwaltet die Fachliste und prüft gültige Fächer. |

**Beispiele wichtiger Methoden:**

| Klasse | Methode | Aufgabe |
|---|---|---|
| `Datenverwaltung` | `laden()` | Liest die JSON-Datei ein. |
| `Datenverwaltung` | `speichern()` | Schreibt die aktuellen Daten in die JSON-Datei. |
| `Datenverwaltung` | `hinzufuegen(name, eintrag)` | Fügt einen Nutzer hinzu, wenn der Name noch frei ist. |
| `Suchdienst` | `findeTreffer(suchprofil)` | Sucht passende Angebote. |
| `Lehrkraftdienst` | `pruefeZahlung(name)` | Prüft, ob die Zahlung gültig ist. |
| `Lehrkraftdienst` | `pruefeAlleJaehrlicheZahlung()` | Prüft abgelaufene Jahresbeiträge. |
| `Vermittlungsanfragen` | `anfrageSenden(...)` | Erstellt eine neue Anfrage. |
| `Vermittlungsanfragen` | `anfrageAnnehmen(...)` | Nimmt eine Anfrage an. |
| `Vermittlungsanfragen` | `anfrageAblehnen(...)` | Lehnt eine Anfrage ab. |
| `Nachrichten` | `nachrichtSenden(...)` | Speichert eine Nachricht. |
| `Nachrichten` | `chatVerlauf(a, b)` | Gibt den Chatverlauf zweier Nutzer zurück. |
| `GeoDienst` | `entfernungKm(plzA, plzB)` | Berechnet die Entfernung zwischen zwei Postleitzahlen. |
| `Mailprogramm` | `sendeMail(...)` | Erstellt eine simulierte E-Mail. |
| `Fachverwaltung` | `istGueltigesFach(fach)` | Prüft, ob ein Fach in der Fachliste enthalten ist. |

---

## 7. GUI

### 7.1 Zwei Oberflächen, eine Logik

Wir haben zwei Oberflächen entwickelt: eine Website mit Flask und eine Desktop-Version mit CustomTkinter.

Beide verwenden dieselben Funktionen aus `daten_logik.py`. Dadurch müssen wir Änderungen an der eigentlichen Vermittlungslogik nicht zweimal durchführen.

In der Tkinter-Version gibt es eine kleine Hilfsklasse namens `_Form`. Sie stellt unter anderem die Methoden `get()` und `getlist()` bereit. Damit können die beiden Oberflächen dieselben Logik-Funktionen aufrufen, obwohl sie unterschiedliche GUI-Technologien verwenden.

### 7.2 Screens der Website

| Nr. | Screen | Route | Inhalt |
|---|---|---|---|
| 1 | Startseite | `/` | Einführung, Funktionen, Login und Registrierung |
| 2A | Login | `/login` | Benutzername und Passwort |
| 2B | Registrierung | `/register` | Rollenauswahl und Profildaten |
| 3 | Dashboard | `/dashboard` | Navigation abhängig von der Rolle |
| 5 | Fächerübersicht | `/faecher` | Fachliste und Anzahl aktiver Lehrkräfte |
| 5a | Suche | `/suche` | Suchfilter und Trefferkarten |
| 5b–d | Anfragen/Kontakt/Zahlung | `/meine_anfragen`, `/kontakt/...`, `/konto_bezahlen` | Anfragen und Freischaltung |
| 6 | Anfragen Lehrkraft | `/anfragen_lehrkraft` | Anfragen annehmen oder ablehnen |
| 6z | Gebühren | `/zahlung` | Registrierung und Jahresbeitrag |
| 7 | Konto | `/konto` | Profildaten bearbeiten und Passwort ändern |
| 8 | Chat | `/chat`, `/chat/<name>` | Chatpartner und Nachrichtenverlauf |

### 7.3 Benutzungsführung

Wir haben bei der Gestaltung der Website darauf geachtet, dass die Nutzer erkennen können, was gerade passiert.

- Anfragen werden mit ihrem Status angezeigt: offen, angenommen oder abgelehnt.
- Nach Aktionen werden Erfolgs- oder Fehlermeldungen angezeigt.
- Die Suche besitzt verschiedene Filtermöglichkeiten.
- Im Chat wird die ursprüngliche Anfragenachricht angezeigt, wenn noch keine weiteren Nachrichten geschrieben wurden.
- Die Desktop-Version bietet dieselben grundlegenden Funktionen wie die Website. Dort wechselt man zwischen den einzelnen Seiten, statt verschiedene Web-Routen aufzurufen.

### 7.4 Bedienungssicherheit

Bestimmte Aktionen sind nur möglich, wenn die Voraussetzungen erfüllt sind.

- Ohne angenommene Anfrage ist der Chat nicht freigeschaltet.
- Zahlungen werden nur dort verlangt, wo es die Aufgabenstellung vorsieht.
- Der Zahlungsstatus wird angezeigt.
- Wenn eine Liste leer ist, erhält der Nutzer eine entsprechende Meldung.

---

## 8. Quelltext: Struktur und Dokumentation

### 8.1 Projektstruktur

```text
Nachhilfe-Vermittlung-InformatikQ1/
├── main.py                     Flask-Start
├── main_tk.py                  Desktop-Start
├── gui/
│   ├── app.py                  Flask-App
│   ├── logik/
│   │   └── daten_logik.py      Gemeinsame GUI-Logik
│   ├── routen/
│   │   └── haupt_routen.py    Website-Routen
│   ├── templates/              HTML-Seiten
│   └── static/css/             Stylesheet
├── gui_tk/
│   └── hauptfenster.py        Desktop-GUI
├── verwaltung/                 Verwaltungsdienste
├── fachklassen/                Fachklassen
├── daten/
│   ├── users.json              Gespeicherte Daten
│   └── fake_accounts.py        Testdaten
└── tests/                      Automatisierte Tests
```

### 8.2 Dokumentationsregeln im Quelltext

Wir haben bei der Programmierung auf einige Regeln geachtet:

- Jede Datei besitzt einen Dateikopf mit Dateiname, Autor und Version.
- Öffentliche Methoden haben Docstrings, die ihre Funktion beschreiben.
- Die Bezeichner sollen möglichst verständlich sein, zum Beispiel `benutzer_anmelden`, `istZahlungAktuell` oder `anzahlLehrkraefteProFach`.
- Variablen und Methoden beginnen normalerweise mit Kleinbuchstaben. Klassen beginnen mit Großbuchstaben.
- Kommentare verwenden wir vor allem dort, wo die Funktionsweise nicht direkt aus dem Code hervorgeht, zum Beispiel bei der Haversine-Formel.

### 8.3 Quelltextanlage

Der vollständige Quelltext liegt im Repository. Dazu gehören `main.py`, `main_tk.py`, die Ordner `gui/`, `gui_tk/`, `verwaltung/`, `fachklassen/`, `tests/` und `daten/`.

Die Website wird mit `python main.py` gestartet. Die Desktop-Version startet mit `python main_tk.py`.

---

## 9. Realisierung und Korrektheit

### 9.1 Erfüllung der Anforderungen

| Anforderung | Umsetzung | Ort |
|---|---|---|
| Registrierung Schüler | Formular, Fachklassen und Speicherung in JSON | `daten_logik.py` |
| Registrierung Lehrkraft mit Angeboten | Mehrere Angebotsprofile pro Lehrkraft | `daten_logik.py`, `lehrkraft.py` |
| Zuordnungsfunktion | Suchdienst mit mehreren Matching-Kriterien | `suchdienst.py` |
| Trefferliste mit Name, Fach und Kontakt | Treffer enthalten die entsprechenden Informationen | `suchdienst.py` |
| Registrierungskosten von 10 € | Simulierte Zahlung bei Registrierung | `lehrkraftdienst.py` |
| Vermittlungsgebühr von 10 € | Zahlung und anschließende Zustellung | `vermittlungsanfragen.py` |
| Umkreissuche | Geo-Dienst mit Haversine-Formel | `geodienst.py` |
| Jährliche Zahlung | Prüfung und Deaktivierung abgelaufener Zahlungen | `lehrkraftdienst.py` |
| E-Mail-Verkehr | Eigenes Mailprogramm mit Postausgang | `mailprogramm.py` |
| Chat nach Annahme | Nachrichtenverwaltung | `nachrichten.py` |

### 9.2 Umfang der Umsetzung

Wir haben zwei Oberflächen entwickelt, die dieselbe Logik verwenden. Zusätzlich zu den grundlegenden Funktionen aus der Aufgabenstellung haben wir eine Umkreissuche, die jährliche Zahlung und einen Chat umgesetzt.

Für die Überprüfung gibt es Tests für die Verwaltungslogik und für die Website. Insgesamt wurden 35 automatisierte Tests dokumentiert.

### 9.3 Korrektheit

Bei der Überprüfung haben wir unter anderem Folgendes getestet:

- Die Python-Dateien lassen sich kompilieren.
- Die Logiktests laufen mit 22 von 22 erfolgreichen Tests durch.
- Die Website-Tests laufen mit 13 von 13 erfolgreichen Tests durch.
- Wichtige Randfälle wie unbekannte Postleitzahlen, doppelte Anfragen und Chatversuche vor einer Annahme werden berücksichtigt.

Es gibt außerdem einige Vereinfachungen, die wir bei einer späteren Weiterentwicklung verbessern würden:

- Zahlungen sind nur simuliert.
- Der E-Mail-Versand ist ebenfalls simuliert.
- Der Postleitzahlenkatalog ist nicht vollständig.
- Beim Passwort-Hashing wird kein Salt verwendet.

---

## 10. Testdesign und Testprotokoll

### 10.1 Testverfahren

Wir haben die Tests in drei Bereiche aufgeteilt.

1. **Logiktests (`tests/test_vermittlung.py`):** Hier wird die Verwaltungslogik direkt getestet, ohne eine GUI zu starten. Dadurch können wir prüfen, ob die Kernfunktionen unabhängig von der Oberfläche funktionieren.
2. **Website-Integrationstests (`tests/test_websiteserver.py`):** Diese Tests verwenden den Flask-Testclient. Damit prüfen wir unter anderem Routen, Formulare und Sessions.
3. **Manuelle Tests beider Oberflächen:** Wir haben die Registrierung und Anmeldung für beide Rollen in der Website und in der Desktop-Version ausprobiert. Anschließend haben wir den Ablauf bis zum Chat getestet.

**Testdaten:** `daten/fake_accounts.py` erzeugt 30 Lehrkräfte und 22 Schüler. Das Testpasswort lautet `test123`. Die Testaccounts sind zunächst unbezahlt, damit sich die Zahlungsfunktionen ebenfalls prüfen lassen.

Für automatische Tests wird eine separate Testdatei verwendet. Dadurch werden die normalen Nutzerdaten nicht verändert.

### 10.2 Testprotokoll Logiktests

Ergebnis laut Testlauf: 22 von 22 Tests erfolgreich.

| Nr. | Testfall | Erwartetes Ergebnis | Ergebnis |
|---|---|---|---|
| 1 | Registrierung Lehrkraft | Account wird angelegt, Zahlung simuliert | OK |
| 2 | Registrierung Schüler | Account und Suchprofil werden angelegt | OK |
| 3a | Login mit richtigem Passwort | Anmeldung erfolgreich | OK |
| 3b | Login mit falschem Passwort | Anmeldung abgelehnt | OK |
| 3c | Login mit unbekanntem Namen | Anmeldung abgelehnt | OK |
| 4 | Zahlungsstatus nach Registrierung | Zahlung wird als gültig erkannt | OK |
| 5 | Suche mit Suchprofil | Passende Lehrkraft wird gefunden | OK |
| 6 | Anfrage senden | Anfrage wird erstellt, doppelte offene Anfrage verhindert | OK |
| 7 | Chat vor Annahme | Nachricht wird abgelehnt | OK |
| 8 | Anfrage annehmen | Status wird geändert | OK |
| 9 | Schüler zahlt 10 € | Zahlung wird verbucht und Zustellung ausgelöst | OK |
| 10 | Chat nach Annahme | Nachrichten erscheinen im Verlauf | OK |
| 11 | Chatpartnerlisten | Richtige Partner werden angezeigt | OK |
| 12 | Kontodaten beider Rollen | Profildaten werden korrekt geladen | OK |

### 10.3 Testprotokoll Website

Ergebnis laut Testlauf: 13 von 13 Tests erfolgreich.

| Nr. | Szenario | Erwartetes Ergebnis | Ergebnis |
|---|---|---|---|
| 1 | Registrierung per POST `/register` | Account wird erstellt und Meldung angezeigt | OK |
| 2 | Login beider Rollen | Weiterleitung zum Dashboard | OK |
| 3 | POST `/zahlung` | Zahlung wird verbucht | OK |
| 4 | `/suche` als Schüler | Lehrkraft erscheint in Trefferliste | OK |
| 5 | POST `/anfrage/<lehrkraft>` | Anfrage wird gesendet | OK |
| 6 | Lehrkraft nimmt Anfrage an | Anfrage wird als angenommen angezeigt | OK |
| 7 | Schüler bezahlt | Kontaktdaten werden freigeschaltet | OK |
| 8 | Chatnachrichten senden | Nachrichten erscheinen im Verlauf | OK |
| 9 | Suche mit Profilmodus als Lehrkraft | Keine Treffer, da kein Suchprofil vorhanden ist | OK |

### 10.4 Manuelle Tests

| Szenario | Beobachtung |
|---|---|
| Umkreis 50 km, PLZ 10115 (Berlin) | Es werden Berliner und nahe gelegene Lehrkräfte gefunden. |
| Umkreis 0 | Der Umkreisfilter ist ausgeschaltet. |
| Jahreszahlung liegt mehr als ein Jahr zurück | Lehrkraft wird beim Neustart deaktiviert und eine Zahlungsaufforderung erstellt. |
| Fachfilter auf der Fächerseite | Die angezeigte Anzahl stimmt mit der Fachsuche überein. |
| Konto in Tkinter speichern | Änderungen werden in `users.json` gespeichert. |
| Anfragenachricht im Chat | Die ursprüngliche Nachricht erscheint am Anfang des Chatverlaufs. |

---

## 11. Prozessdokumentation und Reflexion

### 11.1 Arbeitsschritte und Zeitbedarf

| Phase | Arbeitsschritt | Zeitbedarf (ca.) |
|---|---|---|
| 1 | Aufgabenstellung analysieren und Anforderungen sammeln | 3 h |
| 2 | Fachklassen und Verwaltung entwerfen, Klassendiagramm erstellen | 4 h |
| 3 | Fachklassen implementieren | 5 h |
| 4 | Verwaltungsschicht entwickeln | 8 h |
| 5 | Website mit Flask, Templates und CSS erstellen | 10 h |
| 6 | Desktop-GUI mit CustomTkinter erstellen | 6 h |
| 7 | Suchdienst und Matching-Regeln umsetzen | 3 h |
| 8 | Zahlungsmodell und Mailprogramm umsetzen | 4 h |
| 9 | Umkreissuche entwickeln | 4 h |
| 10 | Chat in beiden Oberflächen umsetzen | 4 h |
| 11 | Tests schreiben und ausführen | 5 h |
| 12 | Fehler aus den Tests beheben | 4 h |
| 13 | Dokumentation erstellen | 6 h |
| **Gesamt** | | **ca. 66 h** |

Die Arbeit wurde zwischen Fabian Bormeister und Anton Kruppa aufgeteilt. Fabian hat vor allem an der Verwaltungsschicht, den Fachklassen, den Tests, dem Geo-Dienst und den Zahlungsfunktionen gearbeitet. Anton hat vor allem das Web-Grundgerüst, die Templates, Teile der Registrierung, die Desktop-GUI und die Website-Tests bearbeitet.

Weitere Details stehen im [`praesentation-plan.md`](praesentation-plan.md).

### 11.2 Lernfortschritt und Reflexion

**Was gut lief**

Die Entscheidung, eine gemeinsame Logik für zwei Oberflächen zu verwenden, hat sich im Laufe des Projekts als sinnvoll herausgestellt. Neue Funktionen wie die Umkreissuche oder der Chat mussten nur einmal in der Logik umgesetzt werden.

Auch die Tests waren hilfreich. Durch sie sind Fehler aufgefallen, die wir beim normalen Ausprobieren möglicherweise übersehen hätten.

**Was schwierig war**

- **Umkreissuche / Geo-Dienst:** Die Umkreissuche mit der Haversine-Formel war der schwierigste Teil des Projekts für mich. Ich habe die Mathe hinter der Formel nicht komplett verstanden und deshalb die Lösung nicht selbst entwickelt. Die Umsetzung stammt aus dem Internet (Erklärungen und Beispiele zur Haversine-Formel, siehe Literatur). Ich habe sie an unser Projekt angepasst und kann die einzelnen Schritte inzwischen nachvollziehen, entwickelt habe ich sie aber nicht selbst.
- **Datenhaltung ohne Datenbank:** Am Anfang war es nicht immer einfach, die Nutzerdaten und die zusätzlichen Listen für Anfragen und Nachrichten in einer JSON-Datei zu verwalten. Dabei gab es unter anderem Probleme, weil nicht jeder Eintrag in der Datei ein Benutzerkonto ist.
- **Trennung von GUI und Logik:** Wir mussten darauf achten, dass die Oberflächen nicht direkt auf die JSON-Datei zugreifen. Die gemeinsame Logik und die Fassade haben dabei geholfen.
- **Unterschiedliche Suchergebnisse:** Zwischen der Fächerübersicht und der eigentlichen Suche gab es zeitweise Unterschiede bei den angezeigten Zahlen. Das lag an unterschiedlichen Filtern. Wir haben die Suchmodi daraufhin vereinheitlicht.
- **Fehler in der Tkinter-GUI:** Beim Speichern gab es einen Fehler durch gleichnamige lokale Variablen (`schultyp_menu`). Dieser Fehler ist erst beim tatsächlichen Bedienen der Oberfläche aufgefallen.

**Was wir gelernt haben**

- Der Unterschied zwischen Hashing und Verschlüsselung.
- Wie geografische Koordinaten und die Haversine-Formel funktionieren.
- Wie man Zustände verwaltet, zum Beispiel bei einer Anfrage mit den Statuswerten offen, angenommen und abgelehnt.
- Warum Tests mit getrennten Testdaten sinnvoll sind.
- Warum es hilfreich ist, wichtige Entwurfsentscheidungen direkt zu dokumentieren.

**Was wir beim nächsten Mal anders machen würden**

- Beim Passwort-Hashing von Anfang an ein Salt beziehungsweise ein geeignetes Passwort-Hashing-Verfahren verwenden.
- Früher ein Logging einbauen, statt hauptsächlich mit `print`-Ausgaben zu arbeiten.
- Die GUI-Seiten vor der Umsetzung genauer skizzieren, damit weniger Änderungen am Layout nötig sind.

---

## 12. Präsentation des Programms

Der ausführliche Präsentationsplan mit Sprechanteilen und Zeitangaben steht in [`praesentation-plan.md`](praesentation-plan.md).

Für die Präsentation planen wir zwei Teile:

- **Benutzersicht:** Wir zeigen die Startseite, die Registrierung beider Rollen, die Fächerübersicht, die Suche, eine Anfrage, deren Annahme, die Zahlung und anschließend den Chat. Dabei können wir die Website und die Desktop-Version vergleichen.
- **Entwicklersicht:** Wir erklären den Aufbau mit den verschiedenen Schichten, die Vererbung von `Person`, die Fassade `Vermittlung`, die Umkreissuche und das Passwort-Hashing.

Außerdem können wir auf Probleme eingehen, die während der Entwicklung aufgetreten sind. Dazu gehören die Datenhaltung mit JSON, die unterschiedlichen Suchergebnisse und der Fehler beim Speichern in der Tkinter-Oberfläche. Weitere Informationen stehen in [`schwierigkeiten-und-tests.md`](schwierigkeiten-und-tests.md).

---

## 13. Literatur

### 13.1 Verwendete Algorithmen und Standards

1. Sinnott, R. W.: *Virtues of the Haversine*. Sky and Telescope, Vol. 68, Nr. 2 (1984), S. 159. (Hintergrund zur Berechnung von Großkreis-Distanzen.)
2. National Institute of Standards and Technology (NIST): *Secure Hash Standard (SHS)*, FIPS PUB 180-4, August 2015.  
   https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf  
   (Grundlage für SHA-256.)
3. Wikipedia-Autoren: *Haversine formula*.  
   https://en.wikipedia.org/wiki/Haversine_formula  
   (Erklärung der verwendeten Entfernungsformel.)
4. Python Software Foundation: *hashlib — Secure hashes and message digests*.  
   https://docs.python.org/3/library/hashlib.html  
   (Dokumentation der Python-Bibliothek für Hashfunktionen.)

### 13.2 Fachbücher und weitere Grundlagen

5. Wied, Alexander; Theis, Thomas: *Einstieg in Python*. Rheinwerk Computing, 10. Auflage, 2026. (Grundlagen zu Python und objektorientierter Programmierung.)
6. Theis, Thomas: *Python 3 — Das umfassende Handbuch*. Rheinwerk Computing. (Grundlagen zu Python und Programmstruktur.)
7. Shiffman, Daniel: *The Nature of Code*.  
   https://natureofcode.com/vectors/  
   (Erklärungen zu Vektoren, Winkeln und Trigonometrie.)
8. Rheine, Raffael; Kofler, Michael; u. a.: *IT-Handbuch für Fachinformatiker — Der Ausbildungsbegleiter*. Rheinwerk Computing, 10. Auflage. 
   (Kapitel Software-Engineering: Entwicklungszyklus, Planung, Analyse, Entwurf, Implementierung und Test; UML und objektorientierte Programmierung; Unit-Tests und Testverfahren; Server für Webanwendungen sowie Datei- und Datenformate.)

### 13.3 Weitere Quellen

9. Mozilla Developer Network: *HTTP cookies / Session management*.  
   https://developer.mozilla.org/en-US/docs/Web/HTTP/Session  
   (Grundlagen zur Verwaltung von Sessions.)
10. Flask-Dokumentation: *Blueprints* und *Testing*.  
    https://flask.palletsprojects.com/  
    (Grundlagen zur Strukturierung der Flask-Anwendung und zum Testclient.)

---

Die Programmteile, die nicht ausdrücklich mit einer externen Quelle gekennzeichnet sind, wurden von uns selbst entwickelt. Für Standardfunktionen haben wir unter anderem die Python-Bibliotheken `json`, `os`, `math`, `hashlib` und `datetime` verwendet.

*Ende der Dokumentation. Die Quelltexte befinden sich im Repository.*
