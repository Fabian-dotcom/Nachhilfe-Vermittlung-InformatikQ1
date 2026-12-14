"""
Dateiname: vermittlungsanfragen.py
Autor: Fabian Bormeister, Anton Kruppa (Zustellung nach Zahlung)
Version: 1.0

Verwaltet die Anfragen zwischen Schülern und Lehrkräften.

Ablauf einer Anfrage:
    1. offen: Der Schüler hat eine Anfrage gesendet.
    2. angenommen: Die Lehrkraft hat die Anfrage angenommen.
    3. abgelehnt: Die Lehrkraft hat die Anfrage abgelehnt.

Die Anfragen werden in der users.json gespeichert.
"""

from datetime import date


class Vermittlungsanfragen:

    STATUS_OFFEN = "offen"
    STATUS_ANGENOMMEN = "angenommen"
    STATUS_ABGELEHNT = "abgelehnt"

    def __init__(self, datenverwaltung):
        """Verbindet die Klasse mit der Datenverwaltung."""

        self.datenverwaltung = datenverwaltung

    # ---------- interne Helfer ----------

    def _alleAnfragen(self) -> list:
        """Gibt alle gespeicherten Anfragen zurück."""

        return self.datenverwaltung.nutzer.get("anfragen", [])

    def _speichereAnfragen(self, anfragen: list):
        """Speichert die Anfragen in der users.json."""

        self.datenverwaltung.nutzer["anfragen"] = anfragen
        self.datenverwaltung.speichern()

    # ---------- Aktionen ----------

    def anfrageSenden(self, schuelername: str, lehrkraftname: str, fach: str, nachricht: str = "") -> tuple:
        """Ein Schüler sendet eine Anfrage an eine Lehrkraft."""

        schueler = self.datenverwaltung.hole(schuelername)
        lehrkraft = self.datenverwaltung.hole(lehrkraftname)

        if not schueler or schueler.get("rolle") != "schueler":
            return False, "Kein Schüler gefunden!"
        if not lehrkraft or lehrkraft.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"
        if not lehrkraft.get("registrierungBezahlt", False):
            return False, "Diese Lehrkraft ist noch nicht aktiv!"

        # Prüfen, ob bereits eine offene Anfrage besteht
        for anfrage in self._alleAnfragen():
            if (anfrage["schueler"] == schuelername
                    and anfrage["lehrkraft"] == lehrkraftname
                    and anfrage["status"] == self.STATUS_OFFEN):
                return False, "Du hast dieser Lehrkraft bereits eine Anfrage geschickt!"

        anfrage = {
            "id": f"{len(self._alleAnfragen()) + 1:04d}",
            "schueler": schuelername,
            "lehrkraft": lehrkraftname,
            "fach": fach,
            "nachricht": nachricht or "",
            "status": self.STATUS_OFFEN,
            "datum": date.today().isoformat()
        }

        anfragen = self._alleAnfragen()
        anfragen.append(anfrage)
        self._speichereAnfragen(anfragen)
        return True, "Anfrage gesendet!"

    def anfrageAnnehmen(self, lehrkraftname: str, anfrage_id: str) -> tuple:
        """Eine Lehrkraft nimmt eine Anfrage an."""

        for anfrage in self._alleAnfragen():
            if anfrage["id"] == anfrage_id and anfrage["lehrkraft"] == lehrkraftname:
                if anfrage["status"] != self.STATUS_OFFEN:
                    return False, "Diese Anfrage wurde bereits bearbeitet!"

                anfrage["status"] = self.STATUS_ANGENOMMEN
                self._speichereAnfragen(self._alleAnfragen())
                return True, "Anfrage angenommen! Der Schüler kann dich jetzt kontaktieren."

        return False, "Anfrage nicht gefunden!"

    def anfrageAblehnen(self, lehrkraftname: str, anfrage_id: str) -> tuple:
        """Eine Lehrkraft lehnt eine Anfrage ab."""

        for anfrage in self._alleAnfragen():
            if anfrage["id"] == anfrage_id and anfrage["lehrkraft"] == lehrkraftname:
                if anfrage["status"] != self.STATUS_OFFEN:
                    return False, "Diese Anfrage wurde bereits bearbeitet!"

                anfrage["status"] = self.STATUS_ABGELEHNT
                self._speichereAnfragen(self._alleAnfragen())
                return True, "Anfrage abgelehnt."

        return False, "Anfrage nicht gefunden!"

    # ---------- Auswertungen ----------

    def anfragenFuerLehrkraft(self, lehrkraftname: str, status: str = None) -> list:
        """Gibt alle Anfragen einer Lehrkraft zurück."""

        return [
            a for a in self._alleAnfragen()
            if a["lehrkraft"] == lehrkraftname and (status is None or a["status"] == status)
        ]

    def anfragenFuerSchueler(self, schuelername: str) -> list:
        """Gibt alle Anfragen eines Schülers zurück."""

        return [a for a in self._alleAnfragen() if a["schueler"] == schuelername]

    def istKontaktErlaubt(self, schuelername: str, lehrkraftname: str) -> bool:
        """Prüft, ob der Schüler die Kontaktdaten sehen darf."""

        schueler = self.datenverwaltung.hole(schuelername)
        if not schueler.get("kontoBezahlt", False):
            return False

        for anfrage in self._alleAnfragen():
            if (anfrage["schueler"] == schuelername
                    and anfrage["lehrkraft"] == lehrkraftname
                    and anfrage["status"] == self.STATUS_ANGENOMMEN):
                return True

        return False

    def schuelerBezahltSetzen(self, schuelername: str, betrag: float = 10.0) -> tuple:
        """Schaltet das Schülerkonto nach der Zahlung frei."""

        schueler = self.datenverwaltung.hole(schuelername)
        if not schueler or schueler.get("rolle") != "schueler":
            return False, "Kein Schüler gefunden!"
        if schueler.get("kontoBezahlt", False):
            return False, "Dein Konto ist schon freigeschaltet!"

        schueler["kontoBezahlt"] = True
        schueler["kontoZahlung"] = {
            "betrag": betrag,
            "datum": date.today().isoformat(),
            "status": "bezahlt"
        }
        self.datenverwaltung.speichern()

        # Trefferliste entsprechend der Benachrichtigungsart zustellen
        art = schueler.get("benachrichtigungsart", "E-Mail")
        self._stelleTrefferlisteZu(schuelername, art)

        return True, ("Konto freigeschaltet! Die Liste potenzieller Lehrkräfte "
                      f"wird per {art} zugestellt.")

    def _stelleTrefferlisteZu(self, schuelername: str, art: str):
        """Simuliert die Zustellung der Trefferliste."""

        from verwaltung.mailprogramm import Mailprogramm

        schueler = self.datenverwaltung.hole(schuelername)
        person = schueler.get("person", {})
        empfaenger = f"{person.get('vorname', '')} {person.get('name', '')}".strip()

        mailprogramm = Mailprogramm()

        if art in ("E-Mail", "Email", "email"):
            mailprogramm.sendeMail(
                person.get("email", ""),
                "Deine Liste potenzieller Lehrkräfte",
                (f"Hallo {empfaenger},\n\ndeine Zahlung von 10 Euro ist eingegangen. "
                 "Deine persönliche Liste mit potenziellen Lehrkräften findest "
                 "du im Anhang / in deinem Konto auf SORGENLOS.\n\nDein SORGENLOS-Team")
            )
        elif art == "Telefon":
            print(f"[TELEFON] Trefferliste wird {empfaenger} ({person.get('telefonnummer', '')}) "
                  "telefonisch mitgeteilt.")
        else:  # Zustellung per Post
            print(f"[POST] Trefferliste wird an {empfaenger} "
                  f"({person.get('adresse', {}).get('plz', '')} "
                  f"{person.get('adresse', {}).get('ort', '')}) per Post geschickt.")

    def anfrageMitId(self, anfrage_id: str) -> dict:
        """Sucht eine Anfrage anhand ihrer ID."""

        for anfrage in self._alleAnfragen():
            if anfrage["id"] == anfrage_id:
                return anfrage

        return {}
