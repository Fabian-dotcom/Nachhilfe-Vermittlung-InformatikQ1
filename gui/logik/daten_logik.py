"""
Dateiname: daten_logik.py
Logik im Hintergrund (Person A):

SCREEN 0 (Preloading): users.json wird beim Programmstart komplett in
den Arbeitsspeicher geladen (falls nicht vorhanden, wird eine leere
Datei angelegt). Alle Operationen laufen sofort im Arbeitsspeicher und
werden parallel in die users.json gesichert.

Diese Schicht ist die Verbindung zwischen GUI (Templates/Routen) und
der Verwaltungsschicht (verwaltung/) mit den Fachklassen (fachklassen/).
Die JSON-Struktur bleibt identisch zur bisherigen Struktur.

Die Struktur eines Nutzers orientiert sich an den Fachklassen:
Schueler/Lehrkraft  ->  id, person, benachrichtigungsart,
                        suchprofil (Schueler) bzw. angebotsprofile (Lehrkraft)
"""

import hashlib

from verwaltung.vermittlung import Vermittlung
from fachklassen.adresse import Adresse
from fachklassen.suchprofil import Suchprofil
from fachklassen.angebotsprofil import Angebotsprofil
from fachklassen.nachhilfesuchender import Nachhilfesuchender
from fachklassen.lehrkraft import Lehrkraft


# Zentrale Instanz der Verwaltungsschicht (Arbeitsspeicher + Persistenz)
_vermittlung = Vermittlung()
NUTZER_IM_SPEICHER = _vermittlung.datenverwaltung.nutzer
DATEI = _vermittlung.datenverwaltung.dateipfad


def _hash(passwort):
    return hashlib.sha256((passwort or "").encode("utf-8")).hexdigest()


def _naechste_id():
    """Vergibt eine fortlaufende ID wie '001', '002', ..."""
    nummer = len(NUTZER_IM_SPEICHER) + 1
    return f"{nummer:03d}"


def preloading():
    """SCREEN 0: users.json pruefen/erstellen und komplett in den Arbeitsspeicher laden."""
    global NUTZER_IM_SPEICHER
    _vermittlung.laden()
    NUTZER_IM_SPEICHER = _vermittlung.datenverwaltung.nutzer
    return NUTZER_IM_SPEICHER


def _sichern():
    """Schreibt den Arbeitsspeicher parallel in die users.json."""
    _vermittlung.datenverwaltung.speichern()


# ------------------------------------------------------------------
# SCREEN 1/2: Registrierung mit Rollenauswahl
# ------------------------------------------------------------------

def benutzername_frei(benutzername):
    """Prueft im Arbeitsspeicher, ob der Name noch verfuegbar ist."""
    return bool(benutzername) and not _vermittlung.datenverwaltung.existiert(benutzername)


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

    Dabei werden die Fachklassen verwendet:
    Adresse -> Person -> Nachhilfesuchender/Lehrkraft
    Rueckgabe: (erfolg, nachricht)
    """
    benutzername = (form.get("username") or "").strip()
    passwort = form.get("password") or ""

    if not benutzername or not passwort:
        return False, "Bitte Benutzername und Passwort angeben!"
    if not benutzername_frei(benutzername):
        return False, "Dieser Benutzername ist schon vergeben!"

    rolle = form.get("rolle")  # "schueler" oder "lehrkraft"
    if rolle not in ("schueler", "lehrkraft"):
        return False, "Bitte waehle aus, ob du Nachhilfe suchst oder anbietest!"

    # --- Fachklasse Adresse ---
    adresse = Adresse(
        strasse=(form.get("strasse") or "").strip(),
        hausnummer=(form.get("hausnummer") or "").strip(),
        plz=(form.get("plz") or "").strip(),
        ort=(form.get("ort") or "").strip()
    )

    name = (form.get("name") or "").strip()
    vorname = (form.get("vorname") or "").strip()
    if not name or not vorname:
        return False, "Bitte Vor- und Nachname angeben!"

    # --- Rollenspezifisches Profil über die Fachklassen ---
    if rolle == "schueler":
        suchprofil = Suchprofil(
            klassenstufe=_zahl(form.get("klassenstufe")),
            schultyp=form.get("schultyp") or "",
            schulname=(form.get("schulname") or "").strip(),
            faecher=[f.strip() for f in (form.get("faecher") or "").split(",") if f.strip()],
            preisVon=_zahl(form.get("preisVon")),
            preisBis=_zahl(form.get("preisBis"))
        )
        person_objekt = Nachhilfesuchender(
            name=name,
            vorname=vorname,
            geburtsdatum=form.get("geburtsdatum") or "",
            geschlecht=form.get("geschlecht") or "",
            adresse=adresse,
            telefonnummer=(form.get("telefonnummer") or "").strip(),
            email=(form.get("email") or "").strip(),
            suchprofil=suchprofil,
            benachrichtigungsart=form.get("benachrichtigungsart") or "E-Mail"
        )
    else:
        lehrkraft_objekt = Lehrkraft(
            name=name,
            vorname=vorname,
            geburtsdatum=form.get("geburtsdatum") or "",
            geschlecht=form.get("geschlecht") or "",
            adresse=adresse,
            telefonnummer=(form.get("telefonnummer") or "").strip(),
            email=(form.get("email") or "").strip(),
            kontaktart=_zahl(form.get("kontaktart")) if form.get("kontaktart") else 0,
            status="neu"
        )
        try:
            klassenstufen = [int(k) for k in (form.get("klassenstufe") or "").split(",") if k.strip()]
        except ValueError:
            klassenstufen = []
        lehrkraft_objekt.fuegeAngebotsprofilHinzu(Angebotsprofil(
            fach=(form.get("fach") or "").strip(),
            klassenstufe=klassenstufen,
            schultyp=form.get("schultyp") or "",
            honorarVon=_zahl(form.get("honorarVon")),
            honorarBis=_zahl(form.get("honorarBis"))
        ))
        person_objekt = lehrkraft_objekt

    # --- Objekt in die JSON-Struktur umwandeln (Struktur wie bisher) ---
    person = person_objekt.alsDict()

    eintrag = {
        "id": _naechste_id(),
        "passwort": _hash(passwort),
        "rolle": rolle,
        "person": person,
        "benachrichtigungsart": form.get("benachrichtigungsart") or "E-Mail"
    }

    person.pop("benachrichtigungsart", None)  # gehoert in den eintrag, nicht in person

    if rolle == "schueler":
        eintrag["suchprofil"] = person.pop("suchprofil")
    else:
        eintrag["angebotsprofile"] = person.pop("angebotsprofile")
        eintrag["kontaktart"] = person.pop("kontaktart")
        eintrag["status"] = person.pop("status")
        eintrag["registrierungBezahlt"] = person.pop("registrierungBezahlt", False)

    if _vermittlung.registrieren(benutzername, eintrag):
        return True, "Account erstellt! Jetzt einloggen."
    return False, "Dieser Benutzername ist schon vergeben!"


def benutzer_anmelden(benutzername, passwort):
    """SCREEN 2A: Vergleicht Passwort-Hash blitzschnell im Arbeitsspeicher."""
    eintrag = _vermittlung.holeNutzer(benutzername)
    if not eintrag:
        return False
    return eintrag.get("passwort") == _hash(passwort)


def daten_holen(benutzername):
    return _vermittlung.holeNutzer(benutzername)


def aufgabe_hinzufuegen(benutzername, text):
    if _vermittlung.datenverwaltung.existiert(benutzername):
        _vermittlung.datenverwaltung.hole(benutzername).setdefault("aufgaben", []).append(text)
        _sichern()


def aufgabe_loeschen(benutzername, index):
    if _vermittlung.datenverwaltung.existiert(benutzername):
        aufgaben = _vermittlung.datenverwaltung.hole(benutzername).get("aufgaben", [])
        if 0 <= index < len(aufgaben):
            del aufgaben[index]
            _sichern()


def passwort_aendern(benutzername, neues_passwort):
    if _vermittlung.datenverwaltung.existiert(benutzername) and neues_passwort:
        _vermittlung.datenverwaltung.hole(benutzername)["passwort"] = _hash(neues_passwort)
        _sichern()


# ------------------------------------------------------------------
# Vermittlung: Suche über den Suchdienst
# ------------------------------------------------------------------

def suche_lehrkraefte(benutzername):
    """
    Sucht für einen angemeldeten Nachhilfesuchenden passende Lehrkräfte
    über den Suchdienst der Verwaltungsschicht.

    Rückgabewert:
        list: Treffer mit Lehrkraft- und Angebotsdaten
    """
    eintrag = daten_holen(benutzername)
    if eintrag.get("rolle") != "schueler":
        return []
    suchprofil = eintrag.get("suchprofil", {})
    if not suchprofil:
        return []
    return _vermittlung.findeTreffer(suchprofil)


def zahlung_starten(benutzername):
    """
    Prüft, ob die Registrierungsgebühr einer Lehrkraft schon bezahlt ist.

    Rückgabewert:
        bool: True wenn schon bezahlt
    """
    eintrag = daten_holen(benutzername)
    if eintrag.get("rolle") != "lehrkraft":
        return False
    return _vermittlung.lehrkraftdienst.pruefeZahlung(benutzername)


def zahlung_abschliessen(benutzername, betrag=25.0):
    """
    Führt die Zahlung der Registrierungsgebühr aus und setzt den
    Status der Lehrkraft auf "aktiv".

    Rückgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """
    eintrag = daten_holen(benutzername)
    if eintrag.get("rolle") != "lehrkraft":
        return False, "Nur Lehrkräfte können die Registrierung bezahlen!"
    if _vermittlung.lehrkraftdienst.pruefeZahlung(benutzername):
        return False, "Die Registrierung ist schon bezahlt!"
    return _vermittlung.lehrkraftdienst.bezahleRegistrierung(benutzername, betrag)
