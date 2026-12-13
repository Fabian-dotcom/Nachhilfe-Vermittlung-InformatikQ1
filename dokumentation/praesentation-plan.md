# Präsentationsplan – SORGENLOS

Ziel: **mind. 6 Minuten Sprechtext pro Person** (gemeinsam ~12–14 min).
Regel: Man stellt vor, was man selbst im Dateikopf steht. In gemeinsamen
Dateien werden die Abschnitte unten genau zugewiesen.

- **FB** = Fabian Bormeister
- **AK** = Anton Kruppa

---

## Übersicht Dateiköpfe

| Datei                                | Autor(en) im Kopf                     |
| ------------------------------------ | ------------------------------------- |
| `main.py`                            | AK                                    |
| `main_tk.py`                         | AK                                    |
| `gui/app.py`                         | AK                                    |
| `gui/routen/haupt_routen.py`         | AK, FB (Anfragen, Chat, Zahlung)      |
| `gui/logik/daten_logik.py`           | FB, AK (Registrierung, Profil, Suche) |
| `gui_tk/hauptfenster.py`             | FB, AK                                |
| `fachklassen/person.py`              | AK                                    |
| `fachklassen/adresse.py`             | AK                                    |
| `fachklassen/angebotsprofil.py`      | AK                                    |
| `fachklassen/zahlung.py`             | AK                                    |
| `fachklassen/suchprofil.py`          | FB (Umkreis-Erweiterung: AK)          |
| `fachklassen/lehrkraft.py`           | FB                                    |
| `fachklassen/nachhilfesuchender.py`  | FB                                    |
| `verwaltung/datenverwaltung.py`      | FB                                    |
| `verwaltung/vermittlung.py`          | FB                                    |
| `verwaltung/suchdienst.py`           | AK (Umkreis-Filter), FB               |
| `verwaltung/lehrkraftdienst.py`      | FB                                    |
| `verwaltung/vermittlungsanfragen.py` | FB, AK (Zustellung nach Zahlung)      |
| `verwaltung/nachrichten.py`          | FB                                    |
| `verwaltung/geodienst.py`            | FB                                    |
| `verwaltung/mailprogramm.py`         | FB                                    |
| `verwaltung/fachverwaltung.py`       | FB                                    |
| `verwaltung/zahlung_verwalten.py`    | FB                                    |
| `tests/test_vermittlung.py`          | FB                                    |
| `tests/test_websiteserver.py`        | AK (Website-Tests), FB                |
| `daten/fake_accounts.py`             | FB                                    |

Bilanz: **AK allein 7 Dateien, FB allein 12 Dateien, gemeinsam 7 Dateien** –
Anton steht zusätzlich in mehreren gemeinsamen Dateien mit eigenen Abschnitten,
das gleicht die Bilanz aus.

---

## Präsentationsblock Fabian (~7 min)

### 1. Architektur + Datenverwaltung – `verwaltung/datenverwaltung.py` (~1,5 min)

- Schichtmodell: GUI → Logik → Verwaltung → Fachklassen (dieselbe Logik für Website und Tkinter!)
- Preloading: `users.json` beim Start komplett in den Arbeitsspeicher, jede Änderung sofort zurückgeschrieben
- Methoden zeigen: `laden()`, `speichern()`, `hinzufuegen()`, `existiert()`, `alleLehrkraefte()`
- Stolperstein erklärt (1.2 der Doku): Listen wie `anfragen`/`nachrichten` sind keine Nutzer → `isinstance(..., dict)`

### 2. Fachklassen Vererbung – `fachklassen/lehrkraft.py`, `fachklassen/nachhilfesuchender.py` (~1,5 min)

- Vererbung: `Lehrkraft` und `Nachhilfesuchender` erben von `Person` (Attribute + `holeVollstaendigenNamen()`)
- Komposition/Aggregation: `Lehrkraft` hat Angebotsprofile + `Zahlung`, `Nachhilfesuchender` hat `Suchprofil`
- `alsDict()`/`ausDict()` als Brücke zwischen Objekten und JSON
- Live: Registrierungsformular → Fachklassen-Objekte werden erzeugt → landen als dict in users.json

### 3. Vermittlungskern – `verwaltung/vermittlung.py` + `verwaltung/vermittlungsanfragen.py` (~1,5 min)

- `Vermittlung` als zentrale Steuerungsklasse (Fassade): bündelt Datenverwaltung, Suchdienst, Lehrkraftdienst, Anfragen, Nachrichten
- Anfrage-Lebenszyklus: offen → angenommen/abgelehnt
- `istKontaktErlaubt()`: nur bei angenommener Anfrage **und** bezahltem Schüler-Konto
- Zustellung nach Zahlung entsprechend Benachrichtigungsart (E-Mail/Telefon/Post) – Abschnitt **AK** kann hier kurz übernehmen, wenn zeitlich passt

### 4. Umkreissuche – `verwaltung/geodienst.py` (~1,5 min)

- Haversine-Formel erklärt (Luftlinie zwischen zwei Koordinaten)
- PLZ-Katalog + regionale Ersatzzentren (bewusst ohne externe Library)
- Fallback-Logik: unbekannte PLZ schließt niemanden aus
- Live: Schüler mit Umkreis 50 km PLZ 10115 → nur Berliner Lehrkräfte

### 5. Zahlungslogik – `verwaltung/lehrkraftdienst.py` (~1 min)

- 10 € Registrierung (fiktiv, direkt bei Registrierung), jährlich 10 €
- `istZahlungAktuell()`: Datum + 365 Tage → Ablaufdatum
- Automatische Deaktivierung + Zahlungsaufforderung (`pruefeAlleJaehrlicheZahlung()`)
- Konsolen-Werkzeug `zahlung_verwalten.py` demonstrieren (bezahlt/unbezahlt/status)

### 6. Chat-Sperre + Passwort-Hashing – `verwaltung/nachrichten.py`, `gui/logik/daten_logik.py` (~1 min)

- Chat nur bei angenommener Anfrage (`_verbindungVon()`)
- SHA-256-Hashing: Passwort wird nie im Klartext gespeichert, Login vergleicht nur Hashes

**Reserve (falls Zeit übrig):** `daten/fake_accounts.py` (Testdaten, alle unbezahlt), `tests/test_vermittlung.py` (22/22).

---

## Präsentationsblock Anton (~7 min)

### 1. Start & Web-Grundgerüst – `main.py`, `gui/app.py` (~1 min)

- Preloading beim Start (`preloading()`), dann Flask-Start
- Blueprint-Registrierung, Session-Secret für Login, 404-Handler

### 2. Fachklassen-Basis – `fachklassen/person.py`, `fachklassen/adresse.py` (~1 min)

- `Person` als Basisklasse: Attribute, `holeVollstaendigenNamen()`, `alsDict()`
- `Adresse`: `istVollstaendig()`, `holeVollstaendigeAdresse()` – zeigt Validierung in Fachklassen
- Überleitung: Anton hat hier die Basisklassen, Fabian die beiden erbenden Klassen (gut als gemeinsamer Bogen erzählbar)

### 3. Registrierung & Suchprofil – `gui/logik/daten_logik.py` (Abschnitte: `benutzer_registrieren`, `suchprofil*`) (~1,5 min)

- Rollenauswahl Schüler/Lehrkraft, Formular → Fachklassen → JSON
- `_Form`-Helfer: Tkinter imitiert Flask-Formulare → **eine** Logik für beide Frontends
- Fächerfilter über `Fachverwaltung` (keine Tippfehler möglich)

### 4. Website-Routen & Templates – `gui/routen/haupt_routen.py` (Abschnitte: Login, Dashboard, Fächer, Suche) + `gui/templates/` (~1,5 min)

- Session-Login (`session["aktueller_benutzer"]`), Login-/Dashboard-/Fächer-/Suche-Route vorstellen
- Filterleiste auf der Suchseite: „Zum Profil passend" vs. „Alle Lehrkräfte" vs. Fach-Filter (`suche_lehrkraefte_nach_fach()`)
- Suche-Verknüpfung: Fächer-Seite zählt aktive Lehrkräfte, Button übergibt Fach → konsistente Ergebnisse (Problem 1.10 der Doku)

### 5. Umkreis im Suchprofil – `fachklassen/suchprofil.py` (Abschnitt: umkreisKm/plz) + `verwaltung/suchdienst.py` (Abschnitt: `istImUmkreis`) (~1 min)

- Erweiterung des Suchprofils um `umkreisKm` + `plz`
- Treffer-Prüfung: Fach, Klassenstufe, Schultyp, Honorar-Überlappung, Umkreis
- Tkinter-Seite mit gleichem Filter demonstrieren

### 6. Desktop-GUI – `main_tk.py`, `gui_tk/hauptfenster.py` (Abschnitte: Suchseite mit Filter, Suchprofil-Bearbeitung) (~1 min)

- CustomTkinter-Seitenaufbau (Seitenwechsel wie in der Web-Version)
- Gleiche Logik-Funktionen wie Website – live parallel zeigen

### 7. Website-Tests – `tests/test_websiteserver.py` (~1 min)

- Flask-Testclient: komplettes Kennenlernen über HTTP (13/13 OK)
- Registrierung → Login beider Rollen → Zahlung → Anfrage → Annahme → Kontaktdaten → Chat
- Ergebnis-Doku: `dokumentation/schwierigkeiten-und-tests.md`

**Reserve (falls Zeit übrig):** Jahreszahlungs-UI in Tkinter (`gui_tk/hauptfenster.py`, Zahlung-Screen), Anfragenachricht im Chat.

---

## Gemeinsame Übergaben (gut für flüssige Präsentation)

| Thema         | FB sagt                                                                       | AK sagt                                                               |
| ------------- | ----------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Registrierung | „Die Fachklassen-Objekte entstehen hier" (lehrkraft.py/nachhilfesuchender.py) | „Ich zeige, wie das Formular befüllt wird" (daten_logik-Abschnitt)    |
| Umkreissuche  | „So rechnet der Geo-Dienst die Entfernung" (geodienst.py)                     | „So filtert der Suchdienst damit" (suchdienst-Abschnitt)              |
| Zahlung       | „So wird verbucht und deaktiviert" (lehrkraftdienst.py)                       | „So sieht die Lehrkraft das auf der Zahlungsseite" (routen/templates) |

## Timing-Plan (13 min gesamt, 6,5 min pro Person)

| Zeit        | Wer | Block                                    |
| ----------- | --- | ---------------------------------------- |
| 0:00–1:00   | AK  | Start + Grundgerüst                      |
| 1:00–2:30   | FB  | Architektur + Datenverwaltung            |
| 2:30–3:30   | AK  | Fachklassen-Basis (Person/Adresse)       |
| 3:30–5:00   | FB  | Vererbung (Lehrkraft/Nachhilfesuchender) |
| 5:00–6:30   | AK  | Registrierung + Suchprofil               |
| 6:30–8:00   | FB  | Vermittlungskern + Anfragen              |
| 8:00–9:30   | AK  | Website-Routen + Templates               |
| 9:30–11:00  | FB  | Umkreissuche (Geo-Dienst)                |
| 11:00–12:00 | AK  | Umkreis-Filter + Desktop-GUI + Tests     |
| 12:00–13:00 | FB  | Zahlungslogik + Chat/Hashing (Abschluss) |
