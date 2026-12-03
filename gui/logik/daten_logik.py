"""
Dateiname: daten_logik.py
Autor: Fabian Bormeister
Version: 2.0

Logik-Schicht zwischen Oberflaeche (gui/) und Fachklassen.
Alle Operationen laufen ueber die NutzerVerwaltung (Arbeitsspeicher
+ JSON-Sicherung) und die Vermittlung (Zuordnungsfunktion).
"""

import sys
import os

# Projektordner in den Suchpfad aufnehmen, damit die Fachklassen
# gefunden werden, egal von wo das Programm gestartet wird.
PROJEKT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJEKT_ROOT not in sys.path:
    sys.path.insert(0, PROJEKT_ROOT)

from fachklassen.nutzer_verwaltung import NutzerVerwaltung
from verwaltung.vermittlung import Vermittlung

# Eine einzige Verwaltung fuer die ganze Anwendung (Singleton)
verwaltung = NutzerVerwaltung()
vermittlung = Vermittlung(verwaltung)


def registrieren(formular: dict) -> tuple:
    """
    Registriert einen neuen Nutzer.

    Rueckgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """

    return verwaltung.registrieren(formular)


def anmelden(benutzername: str, passwort: str) -> bool:
    """
    Prueft die Anmeldedaten eines Nutzers.

    Rueckgabewert:
        bool: True, wenn Anmeldung erfolgreich
    """

    return verwaltung.anmelden(benutzername, passwort)


def holeProfil(benutzername: str) -> dict:
    """
    Liefert die gespeicherten Daten eines Nutzers fuer die Anzeige.

    Rueckgabewert:
        dict: Nutzerdaten
    """

    return verwaltung.holeEintrag(benutzername)


def holeRolle(benutzername: str) -> str:
    """
    Liefert die Rolle eines Nutzers ("schueler" oder "lehrkraft").

    Rueckgabewert:
        str: Rolle
    """

    return verwaltung.holeRolle(benutzername)


def sucheStarten(benutzername: str) -> tuple:
    """
    Fuehrt die Zuordnungsfunktion fuer einen Nachhilfesuchenden aus
    und speichert die Ergebnisliste. Das Ergebnis (Anzahl Treffer)
    wird dem Nutzer mitgeteilt, die Liste selbst wird erst nach
    Zahlungseingang freigeschaltet.

    Rueckgabewert:
        tuple: (erfolg: bool, anzahlTreffer: int, nachricht: str)
    """

    schueler = verwaltung.holeNachhilfesuchenden(benutzername)
    if schueler is None:
        return False, 0, "Nur Nachhilfesuchende koennen eine Suche starten."

    liste = vermittlung.zuordnen(schueler)
    verwaltung.speichereErgebnisliste(benutzername, liste)

    if liste:
        return True, len(liste), (
            "Suche erfolgreich: " + str(len(liste))
            + " passende Lehrkraefte gefunden. Nach Zahlung der "
            + "Vermittlungsgebuehr wird die Liste zugesellt.")
    return False, 0, (
        "Leider wurde keine passende Lehrkraft gefunden. "
        "Es entstehen keine Kosten.")


def vermittlungBezahlen(benutzername: str) -> tuple:
    """
    Fuehrt die Vermittlungsgebuehr von 10 EUR durch.

    Rueckgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """

    if verwaltung.vermittlungBezahlen(benutzername):
        return True, "Zahlungseingang erkannt. Die Ergebnisliste wurde zugesellt."
    return False, "Zahlung nicht moeglich."


def holeErgebnisliste(benutzername: str) -> list:
    """
    Liefert die Ergebnisliste eines Schuelers, aber nur wenn
    die Vermittlungsgebuehr bezahlt wurde.

    Rueckgabewert:
        list: Liste mit potenziellen Lehrkraeften (ggf. leer)
    """

    schueler = verwaltung.holeNachhilfesuchenden(benutzername)
    if schueler is None:
        return []
    return schueler.holeErgebnisliste()


def registrierungBezahlen(benutzername: str) -> tuple:
    """
    Fuehrt die Registrierungsgebuehr von 10 EUR fuer eine Lehrkraft durch.

    Rueckgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """

    lehrkraft = verwaltung.holeLehrkraft(benutzername)
    if lehrkraft is None:
        return False, "Nur Lehrkraefte koennen die Registrierungsgebuehr zahlen."

    if not lehrkraft.registrierungBezahltZustand():
        if not lehrkraft.zahleRegistrierung():
            return False, "Zahlung nicht moeglich."

    verwaltung.registrierungBezahlen(benutzername)
    return True, "Zahlungseingang erkannt. Ihre Angebote sind ab jetzt sichtbar."


def istLehrkraftAktiv(benutzername: str) -> bool:
    """
    Prueft, ob eine Lehrkraft aktiv ist (Gebuehr bezahlt, kein Jahr
    seit der letzten Zahlung vergangen).

    Rueckgabewert:
        bool: True, wenn aktiv
    """

    lehrkraft = verwaltung.holeLehrkraft(benutzername)
    if lehrkraft is None:
        return False
    return lehrkraft.istAktiv()


def angebotHinzufuegen(benutzername: str, formular: dict) -> tuple:
    """
    Fuegt einem Lehrkraft-Account ein weiteres Angebotsprofil hinzu
    (Klassenstufe und Schultyp sind fachbezogen).

    Rueckgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """

    eintrag = verwaltung.holeEintrag(benutzername)
    if not eintrag or eintrag.get("rolle") != "lehrkraft":
        return False, "Nur Lehrkraefte koennen Angebote hinzufuegen."

    fach = (formular.get("fach") or "").strip()
    if not fach:
        return False, "Bitte ein Fach angeben."

    try:
        honorarVon = float(formular.get("honorarVon") or 0)
        honorarBis = float(formular.get("honorarBis") or 0)
    except ValueError:
        return False, "Bitte gueltige Honorare eingeben."

    klassenstufen = []
    for teil in (formular.get("klassenstufen") or "").split(","):
        teil = teil.strip()
        try:
            klassenstufen.append(int(float(teil)))
        except ValueError:
            pass

    schultypen = [t.strip() for t
                  in (formular.get("schultypen") or "").split(",")
                  if t.strip()]

    eintrag.setdefault("angebotsprofile", []).append({
        "fach": fach,
        "klassenstufen": klassenstufen,
        "schultypen": schultypen,
        "honorarVon": honorarVon,
        "honorarBis": honorarBis
    })
    verwaltung.sichere()
    return True, "Angebotsprofil hinzugefuegt."
