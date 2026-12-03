# Dokumentation SORGENLOS

Planung und Nachweise fuer die Projektpraesentation.

## Gliederung (vorgesehen)

1. Anforderungsdefinition (Beschreibung aus Benutzersicht)
2. Diagramme (Anwendungsfalldiagramm, Klassendiagramm)
3. Begründung der Entwurfsentscheidungen
4. Spezifikation der Fachklassen (Methoden, Parameter, Rueckgabewerte)
5. Testdesign und Testprotokoll
6. Prozessdokumentation

## Klassendiagramm (Ausschnitt)

```
Person (abstrakt)
  |-- id, name, vorname, geburtsdatum, geschlecht
  |-- adresse: Adresse, telefonnummer, email
  +-- holeVollstaendigenNamen(), holeKontaktInformationen(), alsDict()
        |
        +-- Nachhilfesuchender
        |     |-- benachrichtigungsart, suchprofil: Suchprofil
        |     |-- vermittlungBezahlt: Zahlung
        |     +-- zahleVermittlung(), holeErgebnisliste(), ...
        |
        +-- Lehrkraft
              |-- kontaktart, status, angebotsprofile: Angebotsprofil[]
              |-- registrierungsgebuehr: Zahlung, datumLetzteZahlung
              +-- zahleRegistrierung(), istAktiv(), ...

Suchprofil      fachbezogene Suche (Fach, Klassenstufe, Schultyp, Preis,
                wunschStatus, wunschGeschlecht – "beliebig" erlaubt)
Angebotsprofil  fachbezogenes Angebot (ein Lehrkraft kann mehrere haben)
Zahlung         betrag, bezahlt; zahlungDurchfuehren(), zahlungPruefen()
Adresse         strasse, hausnummer, plz, ort
NutzerVerwaltung  laedt/sichert benutzer.json, erzeugt Fachklassen-Objekte
Vermittlung     Zuordnungsfunktion: prueft alle Kriterien und liefert
                die Liste der potenziellen Lehrkraefte
```

## Verwendete OOP-Konzepte

- **Vererbung:** Person -> Nachhilfesuchender / Lehrkraft
- **Kapselung:** Attribute privat gehalten, Zugriff ueber hole...()-Methoden
- **Aggregation:** Lehrkraft besitzt mehrere Angebotsprofile
- **Assoziation:** Vermittlung arbeitet mit Nachhilfesuchendem und Lehrkraft
- **Polymorphie:** holeKontaktart() und alsDict() je nach Unterklasse

## Testnutzer

Passwort-Regel: Nachname, komplett kleingeschrieben.
Angelegt durch `python werkzeuge/testnutzer_anlegen.py`.

| Benutzername | Rolle     | Passwort | Besonderheit                              |
| ------------ | --------- | -------- | ----------------------------------------- |
| lmueller     | Schueler  | mueller  | Klasse 9, Mathe + Englisch, 10-25 EUR     |
| tschmidt     | Schueler  | schmidt  | Klasse 7, Mathe, will Student (10-18 EUR) |
| jweber       | Schueler  | weber    | Klasse 5, Englisch, nur weiblich          |
| akrueger     | Lehrkraft | krueger  | Mathe 5-9, Studentin, 12-20 EUR           |
| mfisher      | Lehrkraft | fisher   | Mathe 7-10, Lehrer, 15-30 EUR             |
| swagner      | Lehrkraft | wagner   | Englisch 1-6, Schuelerin, 10-15 EUR       |
| dbecker      | Lehrkraft | becker   | Englisch 7-10, Andere, 18-35 EUR          |

## Testfälle (Empfehlung fuer das Testprotokoll)

1. Registrierung mit doppeltem Benutzernamen -> Fehlermeldung.
2. Anmeldung mit falschem Passwort -> Fehlermeldung.
3. Suche ohne bezahlte Lehrkraft -> 0 Treffer, keine Kosten.
4. Suche mit bezahlter Lehrkraft -> Treffer; Liste erst nach Zahlung
   der Vermittlungsgebuehr sichtbar.
5. Status-/Geschlechtswunsch "beliebig" -> Auswahl wird nicht eingeschraenkt.
6. Honorar- und Preisbereiche ueberschneiden sich nicht -> kein Treffer.
7. Lehrkraft ohne Registrierungsgebuehr -> wird nie gefunden.
8. Zahlung mit falschem Betrag -> Zahlung nicht erfolgreich.
