"""
Dateiname: zahlung_verwalten.py
Autor: Fabian Bormeister
Version: 1.0

Werkzeug fuer die Konsole: setzt den Zahlungsstatus aller Lehrkraefte.

Start (in der Python-Konsole bzw. Terminal):
    python verwaltung/zahlung_verwalten.py bezahlt      -> alle Lehrkraefte bezahlt
    python verwaltung/zahlung_verwalten.py unbezahlt    -> alle Lehrkraefte unbezahlt
    python verwaltung/zahlung_verwalten.py status       -> nur anzeigen

Der Gui-Neustart ist danach noetig, damit der Arbeitsspeicher neu laedt.
"""

import json
import os
import sys
from datetime import date, timedelta

DATEI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "daten", "users.json")


def leseNutzer() -> dict:
    """
    Laedt die users.json als Dictionary.
    """

    with open(DATEI, "r", encoding="utf-8") as datei:
        inhalt = datei.read().strip()
    return json.loads(inhalt) if inhalt else {}


def schreibeNutzer(nutzer: dict):
    """
    Sichert das Dictionary zurueck in die users.json.
    """

    with open(DATEI, "w", encoding="utf-8") as datei:
        json.dump(nutzer, datei, indent=4, ensure_ascii=False)


def alleLehrkraefte(nutzer: dict) -> dict:
    """
    Filtert alle Eintraege mit Rolle "lehrkraft" heraus.
    """

    return {name: eintrag for name, eintrag in nutzer.items()
            if isinstance(eintrag, dict) and eintrag.get("rolle") == "lehrkraft"}


def setzeZahlung(benutzername: str, eintrag: dict, bezahlt: bool):
    """
    Setzt den Zahlungsstatus einer Lehrkraft (inkl. Zahlungsdatum, damit
    die Jahresgueltigkeit passt).
    """

    if bezahlt:
        eintrag["registrierungBezahlt"] = True
        eintrag["status"] = "aktiv"
        eintrag["zahlung"] = {
            "betrag": 10.0,
            "datum": date.today().isoformat(),
            "status": "bezahlt"
        }
    else:
        eintrag["registrierungBezahlt"] = False
        eintrag["status"] = "inaktiv"
        eintrag["zahlung"] = {
            "betrag": 10.0,
            "datum": (date.today() - timedelta(days=400)).isoformat(),
            "status": "offen"
        }


def main(argv: list) -> int:
    """
    Kommandozeilen-Einstieg: bezahlt / unbezahlt / status.
    """

    if not argv:
        print(__doc__)
        return 1

    befehl = argv[0].lower()
    nutzer = leseNutzer()
    lehrkraefte = alleLehrkraefte(nutzer)

    if befehl == "status":
        print(f"Lehrkraefte gesamt: {len(lehrkraefte)}")
        bezahlt_liste = [name for name, e in lehrkraefte.items() if e.get("registrierungBezahlt")]
        print(f"bezahlt: {len(bezahlt_liste)} -> {', '.join(bezahlt_liste) or '-'}")
        unbezahlt_liste = [name for name, e in lehrkraefte.items() if not e.get("registrierungBezahlt")]
        print(f"unbezahlt: {len(unbezahlt_liste)} -> {', '.join(unbezahlt_liste) or '-'}")
        return 0

    if befehl not in ("bezahlt", "unbezahlt"):
        print(f"Unbekannter Befehl: {befehl}")
        print("Moeglich: bezahlt | unbezahlt | status")
        return 1

    ziel = bezahlt_ist = (befehl == "bezahlt")
    geaendert = 0
    for name, eintrag in lehrkraefte.items():
        if bool(eintrag.get("registrierungBezahlt")) != ziel:
            setzeZahlung(name, eintrag, ziel)
            geaendert += 1

    schreibeNutzer(nutzer)
    print(f"{geaendert} Lehrkraefte auf '{befehl}' gesetzt "
          f"(gesamt {len(lehrkraefte)}).")
    print("Hinweis: Gui (Website/Tkinter) neu starten, damit der Arbeitsspeicher neu laedt.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
