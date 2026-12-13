"""
Dateiname: nachrichten.py
Autor: Fabian Bormeister
Version: 1.0

Verwaltet die Chat-Nachrichten zwischen Schüler und Lehrkraft.
Chat ist erst möglich, wenn die Anfrage angenommen ist.

Die Nachrichten werden in der users.json unter dem Schlüssel
"nachrichten" gesichert: [{"von": ..., "an": ..., "text": ..., "datum": ...}]
"""

from datetime import datetime


class Nachrichten:

    def __init__(self, datenverwaltung):
        """
        Initialisiert die Nachrichtenverwaltung.

        Parameter:
            datenverwaltung: Instanz der Klasse Datenverwaltung
        """

        self.datenverwaltung = datenverwaltung

    # ---------- interne Helfer ----------

    def _alleNachrichten(self) -> list:
        """
        Gibt alle Nachrichten aus dem Arbeitsspeicher zurück.
        """

        return self.datenverwaltung.nutzer.get("nachrichten", [])

    def _speichereNachrichten(self, nachrichten: list):
        """
        Sichert die Nachrichtenliste in der Datenhaltung.
        """

        self.datenverwaltung.nutzer["nachrichten"] = nachrichten
        self.datenverwaltung.speichern()

    # ---------- Aktionen ----------

    def nachrichtSenden(self, absender: str, empfaenger: str, text: str) -> tuple:
        """
        Sendet eine Nachricht, sofern beide Seiten per angenommener
        Anfrage verbunden sind.

        Rückgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        if not text or not text.strip():
            return False, "Die Nachricht darf nicht leer sein!"

        verbindung = self._verbindungVon(absender, empfaenger)
        if verbindung is None:
            # Gegenrichtung prüfen (Schüler und Lehrkraft tauschen die Rollen)
            verbindung = self._verbindungVon(empfaenger, absender)
        if verbindung is None:
            return False, "Ihr seid noch nicht verbunden! Erst Anfrage annehmen."

        nachricht = {
            "von": absender,
            "an": empfaenger,
            "text": text.strip(),
            "datum": datetime.now().strftime("%d.%m.%Y %H:%M")
        }
        nachrichten = self._alleNachrichten()
        nachrichten.append(nachricht)
        self._speichereNachrichten(nachrichten)
        return True, "Nachricht gesendet!"

    def chatVerlauf(self, benutzernameA: str, benutzernameB: str) -> list:
        """
        Gibt alle Nachrichten zwischen zwei Nutzern zurück.
        """

        verlauf = []
        for nachricht in self._alleNachrichten():
            beteiligt = (
                nachricht["von"] in (benutzernameA, benutzernameB)
                and nachricht["an"] in (benutzernameA, benutzernameB)
                and nachricht["von"] != nachricht["an"]
            )
            if beteiligt:
                verlauf.append(nachricht)
        return verlauf

    def chatPartner(self, benutzername: str) -> list:
        """
        Gibt alle Nutzer zurück, mit denen der Nutzer chatten darf.
        """

        partner = []
        for anfrage in self.datenverwaltung.nutzer.get("anfragen", []):
            if anfrage["status"] == "angenommen":
                if anfrage["schueler"] == benutzername:
                    partner.append(anfrage["lehrkraft"])
                elif anfrage["lehrkraft"] == benutzername:
                    partner.append(anfrage["schueler"])
        return partner

    # ---------- private Helfer ----------

    def _verbindungVon(self, schuelername: str, lehrkraftname: str):
        """
        Sucht die angenommene Anfrage zwischen beiden Nutzern.
        Gibt die Anfrage zurück oder None.
        """

        for anfrage in self.datenverwaltung.nutzer.get("anfragen", []):
            if (anfrage["schueler"] == schuelername
                    and anfrage["lehrkraft"] == lehrkraftname
                    and anfrage["status"] == "angenommen"):
                return anfrage
        return None
