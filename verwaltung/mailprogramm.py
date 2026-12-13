"""
Dateiname: mailprogramm.py
Autor: Fabian Bormeister
Version: 1.0

Eigenes Mail-Programm der Vermittlung: Der gesamte Email-Verkehr wird hier
abgewickelt, ohne dass ein Email-Client eingebunden werden muss. Die
"gesendeten" Nachrichten landen in einem Postausgang (Arbeitsspeicher) und
können z. B. für die Präsentation angezeigt werden.
"""

from datetime import datetime


class Mailprogramm:

    def __init__(self):
        """
        Initialisiert das Mail-Programm mit leerem Postausgang.
        """

        self.postausgang = []

    def sendeMail(self, empfaenger: str, betreff: str, text: str):
        """
        Sendet (fiktiv) eine Email und legt sie in den Postausgang.

        Rückgabewert:
            dict: die erstellte Nachricht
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
        """
        Gibt alle gesendeten Mails zurück.
        """

        return self.postausgang
