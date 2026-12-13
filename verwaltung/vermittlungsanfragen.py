"""
Dateiname: vermittlungsanfragen.py
Autor: Fabian Bormeister, Anton Kruppa (Zustellung nach Zahlung)
Version: 1.0

Verwaltet Vermittlungsanfragen (Match zwischen SchÃ¼ler und Lehrkraft).

Verlauf einer Anfrage:
  1. offen       -> SchÃ¼ler hat angefragt, Lehrkraft muss reagieren
  2. angenommen  -> Lehrkraft hat angenommen, SchÃ¼ler bekommt Kontaktdaten
                    freigeschaltet (sobald der SchÃ¼ler bezahlt hat)
  3. abgelehnt   -> Lehrkraft hat abgelehnt, Prozess beendet

Die Anfragen werden im Arbeitsspeicher der Datenverwaltung mitgefÃ¼hrt
und in derselben users.json gesichert (SchlÃ¼ssel "anfragen").
"""

from datetime import date


class Vermittlungsanfragen:

    STATUS_OFFEN = "offen"
    STATUS_ANGENOMMEN = "angenommen"
    STATUS_ABGELEHNT = "abgelehnt"

    def __init__(self, datenverwaltung):
        """
        Initialisiert die Anfragenverwaltung.

        Parameter:
            datenverwaltung: Instanz der Klasse Datenverwaltung
        """

        self.datenverwaltung = datenverwaltung

    # ---------- interne Helfer ----------

    def _alleAnfragen(self) -> list:
        """
        Gibt alle Anfragen aus dem Arbeitsspeicher zurÃ¼ck.
        """

        return self.datenverwaltung.nutzer.get("anfragen", [])

    def _speichereAnfragen(self, anfragen: list):
        """
        Sichert die Anfragen-Liste in der Datenhaltung.
        """

        self.datenverwaltung.nutzer["anfragen"] = anfragen
        self.datenverwaltung.speichern()

    # ---------- Aktionen ----------

    def anfrageSenden(self, schuelername: str, lehrkraftname: str, fach: str, nachricht: str = "") -> tuple:
        """
        SchÃ¼ler sendet eine Anfrage an eine Lehrkraft.

        RÃ¼ckgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        schueler = self.datenverwaltung.hole(schuelername)
        lehrkraft = self.datenverwaltung.hole(lehrkraftname)

        if not schueler or schueler.get("rolle") != "schueler":
            return False, "Kein SchÃ¼ler gefunden!"
        if not lehrkraft or lehrkraft.get("rolle") != "lehrkraft":
            return False, "Keine Lehrkraft gefunden!"
        if not lehrkraft.get("registrierungBezahlt", False):
            return False, "Diese Lehrkraft ist noch nicht aktiv!"

        # Verhindern, dass es schon eine offene Anfrage gibt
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
        """
        Lehrkraft nimmt eine Anfrage an.
        """

        for anfrage in self._alleAnfragen():
            if anfrage["id"] == anfrage_id and anfrage["lehrkraft"] == lehrkraftname:
                if anfrage["status"] != self.STATUS_OFFEN:
                    return False, "Diese Anfrage wurde bereits bearbeitet!"
                anfrage["status"] = self.STATUS_ANGENOMMEN
                self._speichereAnfragen(self._alleAnfragen())
                return True, "Anfrage angenommen! Der SchÃ¼ler kann dich jetzt kontaktieren."
        return False, "Anfrage nicht gefunden!"

    def anfrageAblehnen(self, lehrkraftname: str, anfrage_id: str) -> tuple:
        """
        Lehrkraft lehnt eine Anfrage ab.
        """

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
        """
        Gibt alle Anfragen einer Lehrkraft zurÃ¼ck (optional gefiltert nach Status).
        """

        return [
            a for a in self._alleAnfragen()
            if a["lehrkraft"] == lehrkraftname and (status is None or a["status"] == status)
        ]

    def anfragenFuerSchueler(self, schuelername: str) -> list:
        """
        Gibt alle Anfragen eines SchÃ¼lers zurÃ¼ck.
        """

        return [a for a in self._alleAnfragen() if a["schueler"] == schuelername]

    def istKontaktErlaubt(self, schuelername: str, lehrkraftname: str) -> bool:
        """
        PrÃ¼ft, ob ein SchÃ¼ler die Kontaktdaten einer Lehrkraft sehen darf.
        Voraussetzung: Anfrage angenommen UND SchÃ¼ler hat bezahlt.
        """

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
        """
        Markiert das SchÃ¼ler-Konto als bezahlt (VermittlungsgebÃ¼hr 10 Euro).
        Erst nach dieser Zahlung werden Kontaktdaten freigeschaltet und
        die Trefferliste entsprechend der Benachrichtigungsart "zugestellt".

        RÃ¼ckgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        schueler = self.datenverwaltung.hole(schuelername)
        if not schueler or schueler.get("rolle") != "schueler":
            return False, "Kein SchÃ¼ler gefunden!"
        if schueler.get("kontoBezahlt", False):
            return False, "Dein Konto ist schon freigeschaltet!"

        schueler["kontoBezahlt"] = True
        schueler["kontoZahlung"] = {
            "betrag": betrag,
            "datum": date.today().isoformat(),
            "status": "bezahlt"
        }
        self.datenverwaltung.speichern()

        # Benachrichtigungsart: Zustellung der Trefferliste simulieren
        art = schueler.get("benachrichtigungsart", "E-Mail")
        self._stelleTrefferlisteZu(schuelername, art)
        return True, ("Konto freigeschaltet! Die Liste potenzieller LehrkrÃ¤fte "
                      f"wird per {art} zugestellt.")

    def _stelleTrefferlisteZu(self, schuelername: str, art: str):
        """
        Zustellung der Trefferliste entsprechend der Benachrichtigungsart
        (Telefon/Email/Post) - simuliert Ã¼ber das Mail-Programm.
        """

        from verwaltung.mailprogramm import Mailprogramm
        schueler = self.datenverwaltung.hole(schuelername)
        person = schueler.get("person", {})
        empfaenger = f"{person.get('vorname', '')} {person.get('name', '')}".strip()

        mailprogramm = Mailprogramm()
        if art in ("E-Mail", "Email", "email"):
            mailprogramm.sendeMail(
                person.get("email", ""),
                "Deine Liste potenzieller LehrkrÃ¤fte",
                (f"Hallo {empfaenger},\n\ndeine Zahlung von 10 Euro ist eingegangen. "
                 "Deine persÃ¶nliche Liste mit potenziellen LehrkrÃ¤ften findest "
                 "du im Anhang / in deinem Konto auf SORGENLOS.\n\nDein SORGENLOS-Team")
            )
        elif art == "Telefon":
            print(f"[TELEFON] Trefferliste wird {empfaenger} ({person.get('telefonnummer', '')}) "
                  "telefonisch mitgeteilt.")
        else:  # Post
            print(f"[POST] Trefferliste wird an {empfaenger} "
                  f"({person.get('adresse', {}).get('plz', '')} "
                  f"{person.get('adresse', {}).get('ort', '')}) per Post geschickt.")

    def anfrageMitId(self, anfrage_id: str) -> dict:
        """
        Gibt eine einzelne Anfrage zurÃ¼ck (oder leeres dict).
        """

        for anfrage in self._alleAnfragen():
            if anfrage["id"] == anfrage_id:
                return anfrage
        return {}
