# Besondere Schwierigkeiten, Lösungsansätze, Testszenarien und -ergebnisse

Projekt: Nachhilfevermittlung **SORGENLOS** (Website mit Flask + Desktop-GUI mit CustomTkinter)

---

## 1. Besondere Schwierigkeiten und entsprechende Lösungsansätze

### 1.1 Zwei Frontends, eine Logik

**Schwierigkeit:** Die Anwendung sollte einmal als Website (Flask) und einmal als
Desktop-GUI (CustomTkinter) funktionieren – ohne dass die Vermittlungslogik doppelt
geschrieben wird. Zwei parallele Implementierungen hätten sich mit der Zeit
unterschiedlich entwickelt (z. B. unterschiedliche Berechnungen oder Statusregeln).

**Lösungsansatz:**

- Die komplette Fachlogik liegt in der Verwaltungsschicht (`verwaltung/`) und den
  Fachklassen (`fachklassen/`).
- Beide Frontends rufen ausschließlich das Modul `gui/logik/daten_logik.py` auf.
- Die Tkinter-GUI imitiert ein Flask-Formular mit einer kleinen Helferklasse `_Form`
  (Methoden `get()` und `getlist()`), damit dieselben Funktionen mit denselben
  Formularobjekten arbeiten können.

**Ergebnis:** Website und Desktop-Anmeldung, Suche, Anfragen und Chat verhalten sich
exakt gleich, weil sie denselben Code ausführen. Das wurde mit Tests gegen die
gemeinsame Logikschicht nachgewiesen (`tests/test_vermittlung.py`, 22/22 OK).

### 1.2 Datenhaltung: JSON statt Datenbank

**Schwierigkeit:** Eine Datenbank war für das Projekt nicht vorgesehen. Gleichzeitig
mussten Nutzer, Anfragen und Chat-Nachrichten dauerhaft gespeichert werden.

**Lösungsansatz:**

- Eine einzige Datei `daten/users.json` als zentrale Datenhaltung.
- Die Struktur ist ein Dictionary: Benutzername → Nutzerdaten; Listen wie
  `anfragen` und `nachrichten` liegen als eigene Schlüssel daneben.
- Beim Programmstart wird alles in den Arbeitsspeicher geladen (Preloading),
  jede Änderung wird sofort zurückgeschrieben (`Datenverwaltung.speichern()`).

```json
# File: daten/users.json   (Auszug, stark verkürzt)
{
    "lehrkraft01": {
        "id": "002",
        "passwort": "<sha256-hash>",
        "rolle": "lehrkraft",
        "person": { "name": "Müller", "vorname": "Anna", "adresse": { "plz": "10115", ... } },
        "status": "inaktiv",
        "registrierungBezahlt": false,
        "angebotsprofile": [ { "fach": "Mathe", "klassenstufe": [5, 6], ... } ]
    },
    "schueler01": {
        "rolle": "schueler",
        "suchprofil": { "faecher": ["Mathe"], "umkreisKm": 50, "plz": "10115", ... }
    },
    "anfragen": [ { "id": "0001", "schueler": "...", "lehrkraft": "...", "status": "offen" } ],
    "nachrichten": [ { "von": "...", "an": "...", "text": "...", "datum": "..." } ]
}
```

**Problem dabei:** Listenobjekte (`anfragen`, `nachrichten`) sind keine Nutzer.
`Datenverwaltung.existiert()` prüft deshalb mit `isinstance(..., dict)`, so dass
Listen nicht als "belegter Benutzername" gelten.

### 1.3 Chat erst nach gegenseitigem Einverständnis

**Schwierigkeit:** Chat sollte erst möglich sein, wenn der Schüler angefragt hat
**und** die Lehrkraft angenommen hat. Dafür fehlte anfangs eine Datenstruktur.

**Lösungsansatz:** Die Fachklasse `Nachrichten` prüft vor jeder Mail, ob eine
Anfrage mit Status `angenommen` zwischen beiden Nutzern existiert
(`_verbindungVon()`). Ohne Verbindung wird die Nachricht abgelehnt
("Ihr seid noch nicht verbunden!").

### 1.4 Umkreissuche ohne Geo-Bibliothek

**Schwierigkeit:** Lehrkräfte sollten nur innerhalb eines vom Schüler angegebenen
Umkreises vermittelt werden – ohne externe Geo-API oder Library, die man installieren
müsste.

**Lösungsansatz:**

- `verwaltung/geodienst.py` enthält einen kleinen PLZ-Katalog mit Näherungskoordinaten
  ausgewählter Städte undregionale Ersatzzentren je PLZ-Erststelle.
- Entfernungsberechnung mit der **Haversine-Formel** (Luftlinie, km).
- Das `Suchprofil` wurde um `umkreisKm` und `plz` erweitert; der `Suchdienst` filtert
  die Trefferliste entsprechend.
- Ist eine PLZ unbekannt oder `umkreisKm = 0`, wird der Ort **nicht** ausgeschlossen
  (keine falsche Aussortierung durch fehlende Daten).

### 1.5 Jährliche Zahlung und automatische Deaktivierung

**Schwierigkeit:** Lehrkräfte müssen jährlich 10 € zahlen; ein Jahr nach dem letzten
Zahlungseingang soll das Profil automatisch deaktiviert und ein Schreiben mit
Zahlungsaufforderung erstellt werden.

**Lösungsansatz:**

- `Lehrkraftdienst.istZahlungAktuell()` vergleicht das Datum der letzten Zahlung
  mit dem heutigen Datum (`date.today() - 365 Tage` als Ablaufdatum).
- `pruefeAlleJaehrlicheZahlung()` läuft bei jedem Programmstart über alle Lehrkräfte,
  setzt abgelaufene Profile auf `inaktiv` und erzeugt automatisch eine
  Zahlungsaufforderung.
- Auf der Zahlenseite sieht die Lehrkraft, bis wann ihre Zahlung gültig ist, und kann
  den Jahresbeitrag auch im Voraus zahlen.

### 1.6 Email-Verkehr ohne Email-Client

**Schwierigkeit:** Der Email-Verkehr sollte über ein eigenes Programm abgewickelt
werden, ohne einen echten Email-Client einzubinden – für ein Schulprojekt ohne Server.

**Lösungsansatz:** Die Fachklasse `Mailprogramm` simuliert den Versand: Mails und
Zahlungsaufforderungen landen in einem Postausgang und werden in der Konsole
ausgegeben (`[MAIL-PROGRAMM] ...`). Nach der Vermittlungszahlung des Schülers wird
die Trefferliste entsprechend der gewählten Benachrichtigungsart (E-Mail / Telefon /
Post) "zugestellt".

### 1.7 Zahlungsregeln korrekt umsetzen

**Schwierigkeit:** Die Projektbeschreibung verlangt: Registrierung der Lehrkraft
kostet 10 € (nur bezahlt = auffindbar), Vermittlung für den Schüler kostet 10 €
(nur bezahlt = Kontaktdaten sichtbar), jährlich erneut 10 €.

**Lösungsansatz:**

- Bei der **Registrierung** zahlt die Lehrkraft die 10 € fiktiv sofort – der Account
  ist ab dem ersten Login auffindbar. Die Zahlung wird über
  `Lehrkraftdienst.bezahleRegistrierung()` verbucht.
- Der **Schüler** zahlt 10 € über die Vermittlungsgebühr
  (`schuelerBezahltSetzen()`), erst danach werden Kontaktdaten freigeschaltet.
- Der Betrag ist zentral als `JAHRHONORAR = 10.0` definiert, keine verteilten
  Magic Numbers.

### 1.8 Design der Website

**Schwierigkeit:** Das alte Design bestand aus einer zentrierten Card ohne echte
Navigation – für eine "Produkt-Website" zu schlicht.

**Lösungsansatz:** Neues Layout mit fixer Kopfzeile (Logo, Navigation, Benutzername),
Hero-Bereich auf der Startseite, Feature-Kacheln, Fußzeile mit Gebühreninfo, moderne
Schriftart (Inter) und weiche Schatten/Rundungen. Die Inhaltsseiten bleiben
übersichtlich (Karten, Tabellen, Status-Badges).

### 1.9 Sichereres Passwort-Hashing statt Klartext

**Schwierigkeit:** Passwörter dürfen aus Datenschutzgründen nicht im Klartext in
der `users.json` gespeichert werden.

**Lösungsansatz:** Beim Registrieren wird das Passwort mit dem Hash-Verfahren
**SHA-256** (`hashlib.sha256(...).hexdigest()`) umgewandelt und nur dieser Hash
gespeichert. Beim Login wird das eingegebene Passwort gleich wieder gehasht und
nur die beiden Hash-Werte verglichen (`benutzer_anmelden()` in `daten_logik.py`).
Ein Blick in die JSON-Datei verrät daher kein Passwort.

### 1.10 Fächer-Auswahl und Suche zeigten unterschiedliche Ergebnisse

**Schwierigkeit:** Die Fächerübersicht zählte z. B. "1 Lehrkraft im Fach Mathe",
der Button führte aber zur Suche mit dem **kompletten Suchprofil** (Klassenstufe,
Schultyp, Preis, Umkreis). Dort fiel dieselbe Lehrkraft dann wieder raus
("keine Treffer") - für den Nutzer inkonsistent.

**Lösungsansatz:** Der Button "Lehrkräfte anzeigen" übergibt jetzt das **Fach**
(`/suche?fach=Mathe`) und die Suche zeigt dann alle aktiven Lehrkräfte genau
dieses Fachs (neue Logik-Funktion `suche_lehrkraefte_nach_fach()`). Zusätzlich
gibt es eine Filterleiste mit zwei Modi: "Zum Profil passend" (volle
Suchprofil-Prüfung) und "Alle Lehrkräfte" (nur Fach, optional). Beide
Frontends nutzen dieselben Funktionen.

### 1.11 UnboundLocalError beim Speichern des Tkinter-Kontos

**Schwierigkeit:** Im Tkinter-Konto-Formular hieß die Variable für den Schultyp
im Schüler-Zweig `schultyp_menu` und im Lehrkraft-Zweig ebenfalls - die innere
Funktion `speichern()` griff aber außerhalb ihres Gültigkeitsbereichs darauf zu
(`UnboundLocalError: cannot access local variable 'schultyp_menu'`).

**Lösungsansatz:** Die Variable im Lehrkraft-Zweig umbenannt in
`schultyp_profil_menu`, so dass beide Zweige unterschiedliche Namen nutzen und
der Zugriff in `speichern()` eindeutig ist.

### 1.12 Anfragenachricht erschien nicht im Chat

**Schwierigkeit:** Der Schüler kann beim Anfragen eine Nachricht mitschicken -
nach dem Annehmen stand der Chat aber leer, die Nachricht war "verschwunden".

**Lösungsansatz:** `chat_verlauf()` prüft jetzt: Gibt es noch **keine**
Chat-Nachrichten zwischen beiden, wird die Nachricht aus der Vermittlungsanfrage
als erste Nachricht angezeigt (mit dem Hinweis "Anfragenachricht"). Sobald
echte Chat-Nachrichten existieren, zeigt der Chat nur noch diese.

---

## 2. Testszenarien und -ergebnisse

### 2.1 Testsuite 1: Logik-Ebene (`tests/test_vermittlung.py`)

Testet die gemeinsame Logikschicht, die Website **und** Tkinter benutzen
(22 Prüfschritte, Ergebnis: **22/22 OK**):

| #   | Szenario                                                                            | Erwartung                                                                  | Ergebnis |
| --- | ----------------------------------------------------------------------------------- | -------------------------------------------------------------------------- | -------- |
| 1   | Registrierung Lehrkraft (Web-Formularstruktur)                                      | Account wird erstellt                                                      | OK       |
| 2   | Registrierung Schüler (Tkinter-Formularstruktur)                                    | Account wird erstellt                                                      | OK       |
| 3   | Login Lehrkraft / Schüler korrekt, falsches Passwort und unbekannter Name abgelehnt | 4 Einzelprüfungen                                                          | OK       |
| 4   | Registrierungsgebühr (10 €)                                                         | Registrierung gilt als bezahlt                                             | OK       |
| 5   | Schüler-Suche                                                                       | Registrierte Lehrkraft erscheint als Treffer                               | OK       |
| 6   | Anfrage senden                                                                      | Anfrage ist offen, Lehrkraft sieht sie                                     | OK       |
| 7   | Chat **vor** Annahme                                                                | wird blockiert ("Ihr seid noch nicht verbunden")                           | OK       |
| 8   | Anfrage annehmen                                                                    | Status wechselt auf "angenommen"                                           | OK       |
| 9   | Schüler zahlt 10 € Vermittlungsgebühr                                               | Kontaktdaten freigeschaltet + Zustellungs-Mail                             | OK       |
| 10  | Chat nach Annahme                                                                   | beide Seiten schreiben, Verlauf enthält 2 Nachrichten                      | OK       |
| 11  | Chat-Partnerlisten                                                                  | jeder sieht den anderen als Partner                                        | OK       |
| 12  | Kontoeinblick                                                                       | Suchprofil/Zahlung (Schüler) und Angebot/Registrierung (Lehrkraft) korrekt | OK       |

Zusätzlich läuft bei jedem Start der Vermittlung die Jahresprüfung: Lehrkräfte mit
abgelaufener Zahlung werden deaktiviert und erhalten ein Schreiben (in der Konsole
als `[MAIL-PROGRAMM]` sichtbar – das war beim ersten Start nach der Erweiterung bei
allen Fake-Lehrkräften sichtbar, da diese unbezahlt sind).

### 2.2 Testsuite 2: Website (`tests/test_websiteserver.py`)

Durchspielt das komplette Kennenlernen über echte HTTP-Aufrufe (Flask-Testclient,
13 Prüfschritte, Ergebnis: **13/13 OK**):

| #   | Szenario                                       | Erwartung                                             | Ergebnis |
| --- | ---------------------------------------------- | ----------------------------------------------------- | -------- |
| 1   | Registrierung Lehrkraft + Schüler per Formular | Login-Screen erscheint, 10 € fiktiv bezahlt           | OK       |
| 2   | Login beider Rollen                            | Dashboard zeigt "Lehrkraft" bzw. "Nachhilfesuchender" | OK       |
| 3   | Lehrkraft-Zahlungsseite                        | Zahlung durchführbar                                  | OK       |
| 4   | Schüler-Suche                                  | Lehrkraft mit Name in Trefferliste, Umkreis-Hinweis   | OK       |
| 5   | Anfrage senden                                 | Meldung "Anfrage gesendet!"                           | OK       |
| 6   | Lehrkraft sieht Anfrage und nimmt an           | Anzeige + Statuswechsel                               | OK       |
| 7   | Schüler zahlt, Kontaktdaten                    | E-Mail/Telefon der Lehrkraft sichtbar                 | OK       |
| 8   | Chat                                           | beide Nachrichten im Verlauf sichtbar                 | OK       |
| 9   | Lehrkraft öffnet /suche                        | 0 Treffer (kein Suchprofil)                           | OK       |

### 2.3 Umkreissuche (manueller Nachweis)

- Schüler mit `umkreisKm = 50` und `plz = 10115` (Berlin): Nur Lehrkräfte mit PLZ im
  Berliner Umkreis werden vermittelt, entfernte Standorte (z. B. München) fallen weg.
- `umkreisKm = 0`: Umkreisbeschränkung aus, alle fachlich passenden Lehrkräfte
  erscheinen.
- Unbekannte PLZ: Lehrkraft wird nicht ausgeschlossen (keine Datenlücke als Nachteil).

### 2.4 Jahreszahlung (manueller Nachweis)

- Direkt nach `bezahleRegistrierung()`: `istZahlungAktuell() == True`, Status "aktiv".
- Wenn das Zahlungsdatum um mehr als ein Jahr zurückliegt (z. B. durch Rücksetzen
  des Datums im Test): `pruefeAlleJaehrlicheZahlung()` deaktiviert die Lehrkraft,
  setzt `registrierungBezahlt = False` und erzeugt das Schreiben mit
  Zahlungsaufforderung (Postausgang + Konsolenausgabe).
- Danach: `pruefeZahlung() == False`, die Lehrkraft wird bei Suchen nicht mehr
  geliefert.

### 2.5 Testdaten

`daten/fake_accounts.py` erzeugt 30 Lehrkräfte und 22 Schüler mit Passwort `test123`.
**Alle Fake-Nutzer haben nichts bezahlt** (`registrierungBezahlt = False`,
`kontoBezahlt = False`), damit man Zahlungen, Suchergebnisse und Deaktivierungen
realistisch durchspielen kann. Lehrkräfte sind daher anfangs nicht auffindbar –
genau wie in der Projektbeschreibung gefordert.
