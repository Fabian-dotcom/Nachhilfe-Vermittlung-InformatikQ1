"""
Dateiname: zahlung_verwalten.py
Autor: Fabian Bormeister
Version: 1.0

Ändert den Zahlungsstatus aller Lehrkräfte über die Konsole.

Aufruf:
    python verwaltung/zahlung_verwalten.py bezahlt
    python verwaltung/zahlung_verwalten.py unbezahlt
    python verwaltung/zahlung_verwalten.py status

Danach muss die Anwendung neu gestartet werden.
"""

import json
import os
import sys
from datetime import date, timedelta

DATEI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "daten", "users.json")


def leseNutzer() -> dict:
    """Liest die Nutzerdaten aus der users.json."""

    with open(DATEI, "r", encoding="utf-8") as datei:
        inhalt = datei.read().strip()
    return json.loads(inhalt) if inhalt else {}


def schreibeNutzer(nutzer: dict):
    """Speichert die Nutzerdaten in der users.json."""

    with open(DATEI, "w", encoding="utf-8") as datei:
        json.dump(nutzer, datei, indent=4, ensure_ascii=False)


def alleLehrkraefte(nutzer: dict) -> dict:
    """Sucht alle Nutzer mit der Rolle Lehrkraft heraus."""

    return {name: eintrag for name, eintrag in nutzer.items()
            if isinstance(eintrag, dict) and eintrag.get("rolle") == "lehrkraft"}


def setzeZahlung(benutzername: str, eintrag: dict, bezahlt: bool):
    """Ändert den Zahlungsstatus und das dazugehörige Datum."""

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
    """Verarbeitet den eingegebenen Befehl."""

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

    # Zahlungsstatus aller Lehrkräfte prüfen und bei Bedarf ändern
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
