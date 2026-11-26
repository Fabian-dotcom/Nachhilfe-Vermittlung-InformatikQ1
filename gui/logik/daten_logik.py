"""
Dateiname: daten_logik.py
Logik im Hintergrund (Person A):

SCREEN 0 (Preloading): users.json wird beim Programmstart komplett in
den Arbeitsspeicher geladen (falls nicht vorhanden, wird eine leere
Datei angelegt). Alle Operationen laufen sofort im Arbeitsspeicher und
werden parallel in die users.json gesichert.

Die Struktur eines Nutzers orientiert sich an den Fachklassen:
Schueler/Lehrkraft  ->  id, person, benachrichtigungsart,
                        suchprofil (Schueler) bzw. angebotsprofile (Lehrkraft)
"""

import hashlib
import json
import os


DATEI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "daten", "users.json")

# Der Arbeitsspeicher: alle Nutzerdaten liegen hier sofort bereit
NUTZER_IM_SPEICHER = {}


def _hash(passwort):
    return hashlib.sha256((passwort or "").encode("utf-8")).hexdigest()


def _naechste_id():
    """Vergibt eine fortlaufende ID wie '001', '002', ..."""
    nummer = len(NUTZER_IM_SPEICHER) + 1
    return f"{nummer:03d}"


def preloading():
    """SCREEN 0: users.json pruefen/erstellen und komplett in den Arbeitsspeicher laden."""
    global NUTZER_IM_SPEICHER
    if not os.path.exists(DATEI):
        os.makedirs(os.path.dirname(DATEI), exist_ok=True)
        with open(DATEI, "w", encoding="utf-8") as datei:
            json.dump({}, datei)
    try:
        with open(DATEI, "r", encoding="utf-8") as datei:
            inhalt = datei.read().strip()
            NUTZER_IM_SPEICHER = json.loads(inhalt) if inhalt else {}
    except (json.JSONDecodeError, OSError):
        NUTZER_IM_SPEICHER = {}
    return NUTZER_IM_SPEICHER


def _sichern():
    """Schreibt den Arbeitsspeicher parallel in die users.json."""
    with open(DATEI, "w", encoding="utf-8") as datei:
        json.dump(NUTZER_IM_SPEICHER, datei, indent=4, ensure_ascii=False)


# ------------------------------------------------------------------
# SCREEN 1/2: Registrierung mit Rollenauswahl
# ------------------------------------------------------------------

def benutzername_frei(benutzername):
    """Prueft im Arbeitsspeicher, ob der Name noch verfuegbar ist."""
    return bool(benutzername) and benutzername not in NUTZER_IM_SPEICHER


def _zahl(wert):
    """Wandelt eine Formulareingabe in eine Zahl um (Fehler -> 0)."""
    try:
        return int(wert) if wert not in (None, "") else 0
    except (TypeError, ValueError):
        return 0


def benutzer_registrieren(form):
    """
    SCREEN 2B: Erstellt einen Account mit Rolle (Schueler oder Lehrkraft)
    und den personenbezogenen Daten aus dem Registrierungsformular.
    Rueckgabe: (erfolg, nachricht)
    """
    benutzername = (form.get("username") or "").strip()
    passwort = form.get("password") or ""

    if not benutzername or not passwort:
        return False, "Bitte Benutzername und Passwort angeben!"
    if benutzername in NUTZER_IM_SPEICHER:
        return False, "Dieser Benutzername ist schon vergeben!"

    rolle = form.get("rolle")  # "schueler" oder "lehrkraft"
    if rolle not in ("schueler", "lehrkraft"):
        return False, "Bitte waehle aus, ob du Nachhilfe suchst oder anbietest!"

    # --- Personendaten (Fachklasse Person) ---
    person = {
        "name": (form.get("name") or "").strip(),
        "vorname": (form.get("vorname") or "").strip(),
        "geburtsdatum": form.get("geburtsdatum") or "",
        "geschlecht": form.get("geschlecht") or "",
        "adresse": {
            "strasse": (form.get("strasse") or "").strip(),
            "hausnummer": (form.get("hausnummer") or "").strip(),
            "plz": (form.get("plz") or "").strip(),
            "ort": (form.get("ort") or "").strip()
        },
        "telefonnummer": (form.get("telefonnummer") or "").strip(),
        "email": (form.get("email") or "").strip()
    }
    if not person["name"] or not person["vorname"]:
        return False, "Bitte Vor- und Nachname angeben!"

    # --- Rollenspezifisches Profil ---
    eintrag = {
        "id": _naechste_id(),
        "passwort": _hash(passwort),
        "rolle": rolle,
        "person": person,
        "benachrichtigungsart": form.get("benachrichtigungsart") or "E-Mail"
    }

    if rolle == "schueler":
        # Suchprofil (Fachklasse Suchprofil)
        eintrag["suchprofil"] = {
            "klassenstufe": _zahl(form.get("klassenstufe")),
            "schultyp": form.get("schultyp") or "",
            "schulname": (form.get("schulname") or "").strip(),
            "faecher": [f.strip() for f in (form.get("faecher") or "").split(",") if f.strip()],
            "preisVon": _zahl(form.get("preisVon")),
            "preisBis": _zahl(form.get("preisBis"))
        }
    else:
        # Angebotsprofil(e) (Fachklasse Angebotsprofil)
        try:
            klassenstufen = [int(k) for k in (form.get("klassenstufe") or "").split(",") if k.strip()]
        except ValueError:
            klassenstufen = []
        eintrag["angebotsprofile"] = [{
            "fach": (form.get("fach") or "").strip(),
            "klassenstufe": klassenstufen,
            "schultyp": form.get("schultyp") or "",
            "honorarVon": _zahl(form.get("honorarVon")),
            "honorarBis": _zahl(form.get("honorarBis"))
        }]

    NUTZER_IM_SPEICHER[benutzername] = eintrag
    _sichern()
    return True, "Account erstellt! Jetzt einloggen."


def benutzer_anmelden(benutzername, passwort):
    """SCREEN 2A: Vergleicht Passwort-Hash blitzschnell im Arbeitsspeicher."""
    eintrag = NUTZER_IM_SPEICHER.get(benutzername)
    if not eintrag:
        return False
    return eintrag.get("passwort") == _hash(passwort)


def daten_holen(benutzername):
    return NUTZER_IM_SPEICHER.get(benutzername, {})


def aufgabe_hinzufuegen(benutzername, text):
    if benutzername in NUTZER_IM_SPEICHER:
        NUTZER_IM_SPEICHER[benutzername].setdefault("aufgaben", []).append(text)
        _sichern()


def aufgabe_loeschen(benutzername, index):
    if benutzername in NUTZER_IM_SPEICHER:
        aufgaben = NUTZER_IM_SPEICHER[benutzername].get("aufgaben", [])
        if 0 <= index < len(aufgaben):
            del aufgaben[index]
            _sichern()


def passwort_aendern(benutzername, neues_passwort):
    if benutzername in NUTZER_IM_SPEICHER and neues_passwort:
        NUTZER_IM_SPEICHER[benutzername]["passwort"] = _hash(neues_passwort)
        _sichern()
