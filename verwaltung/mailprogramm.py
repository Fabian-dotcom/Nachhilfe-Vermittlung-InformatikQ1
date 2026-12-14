"""
Dateiname: mailprogramm.py
Autor: Fabian Bormeister
Version: 1.0

Eigenes Mail-Programm der Vermittlung. Der E-Mail-Verkehr wird hier
verwaltet, ohne dass ein externer Mail-Client benötigt wird.
Gesendete Nachrichten werden im Arbeitsspeicher gespeichert und können
zum Beispiel für die Präsentation angezeigt werden.
"""

from datetime import datetime


class Mailprogramm:

    def __init__(self):
        """Erstellt einen leeren Postausgang."""

        self.postausgang = []

    def sendeMail(self, empfaenger: str, betreff: str, text: str):
        """
        Erstellt eine fiktive E-Mail und speichert sie im Postausgang.

        Rückgabewert:
            dict: Die erstellte Nachricht
        """

        mail = {
            "empfaenger": empfaenger,
            "betreff": betreff,
            "text": text,
            "zeitpunkt": datetime.now().strftime("%d.%m.%Y %H:%M")
        }
        self.postausgang.append(mail)
        print(f"[MAIL-PROGRAMM] Mail an {empfaenger}: {betreff}")
        return mail

    def alleMails(self) -> list:
        """Gibt alle gespeicherten E-Mails zurück."""

        return self.postausgang
