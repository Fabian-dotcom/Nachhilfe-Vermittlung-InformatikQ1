1. **0. Start-Screen / Ladebildschirm (Preloading):** Unsichtbar im Hintergrund, bevor Screen 1 erscheint.
* **Was passiert:** Das Programm prüft, ob die `users.json` existiert (falls nicht, wird sie leer angelegt) und lädt alle bisherigen Nutzerdaten komplett in den Arbeitsspeicher.
* **Übergang:** Sobald die Daten geladen sind, springt das Programm automatisch weiter zu **Screen 1**.


2. **1. Startmenü (Willkommens-Screen):** Der erste sichtbare Bildschirm für den Nutzer.
* **Was der Nutzer sieht:** Eine Begrüßung und zwei klare Auswahlmöglichkeiten:
1. **Einloggen** (weiter zu Screen 2A)
2. **Registrieren** (weiter zu Screen 2B)
*(Optional: Programm beenden)*




3. **2B. Registrierungs-Screen:** Nur wenn der Nutzer noch keinen Account hat.
* **Was der Nutzer tut:** Gibt einen gewünschten Benutzernamen und ein Passwort ein.
* **Was im Hintergrund passiert:**
1. Es wird im Arbeitsspeicher geprüft, ob der Benutzername schon vergeben ist (dank Preloading sofort ohne Verzögerung).
2. Das Passwort wird direkt gehasht.
3. Der neue Nutzer wird im Arbeitsspeicher gespeichert und sofort in die `users.json` geschrieben.


* **Übergang:** Erfolgsmeldung ("Account erstellt!") und automatische Weiterleitung zu **Screen 2A (Login)** oder direkt ins Hauptmenü (**Screen 3**).


4. **2A. Login-Screen:** Anmeldung mit bestehenden Daten.
* **Was der Nutzer tut:** Gibt seinen Benutzernamen und sein Passwort ein.
* **Was im Hintergrund passiert:** Das eingegebene Passwort wird gehasht und blitzschnell mit dem gespeicherten Hash im Arbeitsspeicher verglichen.
* **Übergang:**
* *Bei Erfolg:* Weiter zu **Screen 3 (Hauptmenü)**.
* *Bei Fehler:* Fehlermeldung ("Falscher Name oder Passwort") und der Nutzer bleibt auf **Screen 2A** (mit Option, zurück zu Screen 1 zu gehen).




5. **3. Hauptmenü / Dashboard (Eingeloggt):** Der eigentliche Kern eures Programms.
* **Was der Nutzer sieht:** Eine persönliche Begrüßung (z. B. *"Hallo, [Benutzername]!"*) und die Hauptfunktionen eures Projekts (z. B. Daten anzeigen, Aufgaben bearbeiten, Einstellungen/Passwort ändern).
* **Interaktion:** Alle Änderungen, die der Nutzer hier macht, werden sofort im Arbeitsspeicher aktualisiert und parallel in die JSON-Datei gesichert.
* **Option zum Verlassen:** Ein Button/Befehl für **Ausloggen**.


6. **4. Logout-Screen / Rückkehr:** Sicheres Beenden der Sitzung.
* **Was der Nutzer tut:** Klickt auf "Ausloggen".
* **Was im Hintergrund passiert:** Der aktuell eingeloggte Nutzer wird aus der aktiven Sitzungsvariable gelöscht (die JSON-Daten bleiben aber im Speicher erhalten, falls sich direkt danach jemand anderes einloggen will).
* **Übergang:** Zurück zu **Screen 1 (Startmenü)**.


* **Person A** programmiert die Logik im Hintergrund (**Screen 0** Preloading, JSON-Speicherung & Hashing-Funktionen).
* **Person B** programmiert die Oberflächen und Eingaben (**Screen 1 bis 4**) und ruft dort einfach die Funktionen von Person A auf.