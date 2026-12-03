# Aufbau der Oberflaeche (gui/)

Die Oberflaeche ist eine Flask-Webanwendung. Alle Bildschirme (Screens)
liegen in `routen/haupt_routen.py`, die HTML-Seiten in `templates/`,
die Gestaltung in `static/css/style.css`.

## Bildschirmablauf

1. **Startseite** (`index.html`) – Anmeldung oder Registrierung waehlen.
2. **Registrierung** (`registrierung.html`) – Rollenauswahl (Schueler oder
   Lehrkraft), dann rollenspezifisches Formular: personenbezogene Daten und
   Suchprofil bzw. Angebotsprofil.
3. **Anmeldung** (`login.html`) – Passwort wird als Hash verglichen.
4. **Dashboard** (`dashboard.html`) – Kernbildschirm:
   - Schueler: Suchprofil anzeigen, Suche starten, Vermittlungsgebuehr
     bezahlen, Ergebnisliste ansehen.
   - Lehrkraft: Registrierungsgebuehr bezahlen, Angebotsprofile ansehen und
     weitere Angebote hinzufuegen (fachbezogene Klassenstufen/Schultypen).
5. **Ergebnisliste** (`ergebnisliste.html`) – Tabelle mit Name, Status, Fach,
   Honorar und Kontaktaufnahme (erst nach Zahlung freigeschaltet).

## Zusammenspiel

`routen/haupt_routen.py` ruft Funktionen aus `logik/daten_logik.py` auf.
Diese Schicht erzeugt Fachklassen-Objekte ueber die `NutzerVerwaltung` und
fuehrt die Zuordnung ueber die `Vermittlung` durch. Es gibt keine
Geschaeftslogik in den Templates – die Trennung Oberflaeche / Logik /
Fachklassen entspricht dem MVC-Entwurfsmuster.
