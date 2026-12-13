"""
Dateiname: daten_logik.py
Autor: Fabian Bormeister, Anton Kruppa (Registrierung, Profil, Suche)
Version: 1.0
Logik im Hintergrund:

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
        # Fächer kommen als Mehrfachauswahl (Liste) oder kommasepariert
        faecher_roh = form.getlist("faecher") if hasattr(form, "getlist") else [form.get("faecher") or ""]
        if not faecher_roh or faecher_roh == [""]:
            faecher_roh = (form.get("faecher") or "").split(",")
        faecher = [f.strip() for f in faecher_roh if f and f.strip()]
        # Nur gültige Fächer aus der zentralen Liste durchlassen
        faecher = _vermittlung.fachverwaltung.filterGueltigeFaecher(faecher)

        suchprofil = Suchprofil(
            klassenstufe=_zahl(form.get("klassenstufe")),
            schultyp=form.get("schultyp") or "",
            schulname=(form.get("schulname") or "").strip(),
            faecher=faecher,
            preisVon=_zahl(form.get("preisVon")),
            preisBis=_zahl(form.get("preisBis")),
            umkreisKm=_zahl(form.get("umkreisKm")),
            plz=(form.get("plz") or "").strip()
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

    if not _vermittlung.registrieren(benutzername, eintrag):
        return False, "Dieser Benutzername ist schon vergeben!"

    # Lehrkraft zahlt die Registrierungsgebühr von 10 Euro FIKTIV direkt
    # bei der Registrierung - nur so wird sie bei Suchanfragen gefunden.
    if rolle == "lehrkraft":
        erfolg_zahlung, meldung_zahlung = _vermittlung.lehrkraftdienst.bezahleRegistrierung(
            benutzername)
        if erfolg_zahlung:
            return True, "Account erstellt! Die Registrierungsgebühr (10 Euro) wurde fiktiv bezahlt - dein Profil ist ab jetzt auffindbar."
        # Fehlerfall: Registrierung trotzdem behalten, Zahlung muss nachgeholt werden
        return True, f"Account erstellt! {meldung_zahlung} - bitte im Konto nachholen."

    return True, "Account erstellt! Jetzt einloggen."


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


def suche_lehrkraefte_nach_fach(fach):
    """
    Sucht alle aktiven Lehrkräfte, die genau dieses Fach anbieten
    (unabhängig vom Suchprofil des Schülers - für die Fächerübersicht).

    Rückgabewert:
        list: Treffer mit Lehrkraft- und Angebotsdaten
    """
    dienst = _vermittlung.suchdienst
    treffer = []
    for lehrkraft in _vermittlung.datenverwaltung.alleLehrkraefte():
        if not lehrkraft.get("registrierungBezahlt", False):
            continue
        for profil_daten in lehrkraft.get("angebotsprofile", []):
            if profil_daten.get("fach", "") != fach:
                continue
            treffer.append({
                "benutzername": dienst._findeBenutzername(lehrkraft),
                "lehrkraft": (lehrkraft.get("person", {}).get("vorname", "") + " "
                              + lehrkraft.get("person", {}).get("name", "")).strip(),
                "kontaktart": lehrkraft.get("kontaktart", 0),
                "profil": profil_daten
            })
    return treffer


def alle_aktive_lehrkraefte():
    """
    Gibt alle aktiven (bezahlten) Lehrkraefte mit allen Angebotsprofilen
    zurueck - für die Suche ohne Suchprofil-Filter.

    Rückgabewert:
        list: Treffer mit Lehrkraft- und Angebotsdaten
    """
    dienst = _vermittlung.suchdienst
    treffer = []
    for lehrkraft in _vermittlung.datenverwaltung.alleLehrkraefte():
        if not lehrkraft.get("registrierungBezahlt", False):
            continue
        for profil_daten in lehrkraft.get("angebotsprofile", []):
            treffer.append({
                "benutzername": dienst._findeBenutzername(lehrkraft),
                "lehrkraft": (lehrkraft.get("person", {}).get("vorname", "") + " "
                              + lehrkraft.get("person", {}).get("name", "")).strip(),
                "kontaktart": lehrkraft.get("kontaktart", 0),
                "profil": profil_daten
            })
    return treffer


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


def zahlung_abschliessen(benutzername, betrag=10.0):
    """
    Führt die Zahlung der Registrierungs- bzw. Jahresgebühr aus und setzt
    den Status der Lehrkraft auf "aktiv".

    Rückgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """
    eintrag = daten_holen(benutzername)
    if eintrag.get("rolle") != "lehrkraft":
        return False, "Nur Lehrkräfte können die Gebühr bezahlen!"
    if not _vermittlung.lehrkraftdienst.pruefeZahlung(benutzername):
        # Erstregistrierung
        return _vermittlung.lehrkraftdienst.bezahleRegistrierung(benutzername, betrag)
    # Bereits bezahlt und aktuell -> Jahresbeitrag nachziehen
    return _vermittlung.lehrkraftdienst.bezahleJahresbeitrag(benutzername, betrag)


def zahlungsstatus_lehrkraft(benutzername):
    """
    Gibt den Zahlungsstatus einer Lehrkraft zurück.

    Rückgabewert:
        dict: bezahlt, aktuell, ablaufdatum_text, status
    """
    from datetime import date, timedelta

    eintrag = daten_holen(benutzername)
    if eintrag.get("rolle") != "lehrkraft":
        return {}
    dienst = _vermittlung.lehrkraftdienst
    zahlung_daten = eintrag.get("zahlung", {}) or {}
    ablauf_text = "-"
    datum_text = zahlung_daten.get("datum", "")
    if datum_text:
        try:
            ablauf = date.fromisoformat(datum_text) + timedelta(days=dienst.GUELTIGKEIT_TAGE)
            ablauf_text = ablauf.strftime("%d.%m.%Y")
        except ValueError:
            pass
    return {
        "bezahlt": bool(eintrag.get("registrierungBezahlt", False)),
        "aktuell": dienst.istZahlungAktuell(eintrag) if eintrag.get("registrierungBezahlt") else False,
        "ablaufdatum": ablauf_text,
        "status": eintrag.get("status", "")
    }


# ------------------------------------------------------------------
# Fächer: zentrale Liste, damit nichts Falsches eingegeben werden kann
# ------------------------------------------------------------------

def alle_faecher():
    """Gibt die zentrale Fachliste zurück."""
    return _vermittlung.fachverwaltung.faecher


def faecher_mit_anzahl():
    """Gibt für jedes Fach zurück, wie viele aktive Lehrkräfte es anbieten."""
    return _vermittlung.faecherMitAnzahl()


# ------------------------------------------------------------------
# Vermittlungsanfragen (Schüler <-> Lehrkraft)
# ------------------------------------------------------------------

def anfrage_senden(schuelername, lehrkraftname, fach, nachricht=""):
    """
    Schüler sendet eine Anfrage an eine Lehrkraft.

    Rückgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """
    return _vermittlung.anfrageSenden(schuelername, lehrkraftname, fach, nachricht)


def _anzeige_name(benutzername):
    """Gibt den Klartextnamen eines Nutzers zurück (Vorname Nachname)."""
    person = daten_holen(benutzername).get("person", {})
    return f"{person.get('vorname', '')} {person.get('name', '')}".strip()


def anfragen_des_schuelers(benutzername):
    """Gibt alle Anfragen eines Schülers zurück (mit Anzeigenamen)."""
    anfragen = _vermittlung.anfragen.anfragenFuerSchueler(benutzername)
    for a in anfragen:
        a["lehrkraft_anzeige"] = _anzeige_name(a["lehrkraft"])
    return anfragen


def anfragen_der_lehrkraft(benutzername, status=None):
    """Gibt alle Anfragen einer Lehrkraft zurück (mit Anzeigenamen)."""
    anfragen = _vermittlung.anfragen.anfragenFuerLehrkraft(benutzername, status)
    for a in anfragen:
        a["schueler_anzeige"] = _anzeige_name(a["schueler"])
    return anfragen


def anfrage_bearbeiten(lehrkraftname, anfrage_id, annehmen=True):
    """
    Lehrkraft nimmt eine Anfrage an oder lehnt sie ab.

    Rückgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """
    if annehmen:
        return _vermittlung.anfrageAnnehmen(lehrkraftname, anfrage_id)
    return _vermittlung.anfrageAblehnen(lehrkraftname, anfrage_id)


def kontakt_daten_sichtbar(schuelername, lehrkraftname):
    """
    Prüft, ob ein Schüler die Kontaktdaten einer Lehrkraft sehen darf
    (Anfrage angenommen + Schüler hat bezahlt).
    """
    return _vermittlung.kontaktErlaubt(schuelername, lehrkraftname)


def suchprofil_faecher_aktualisieren(benutzername, faecher):
    """
    Aktualisiert die gesuchten Fächer im Suchprofil eines Schülers.
    Es werden nur Fächer aus der zentralen Liste akzeptiert.

    Rückgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """
    eintrag = daten_holen(benutzername)
    if eintrag.get("rolle") != "schueler":
        return False, "Nur Nachhilfesuchende können Fächer auswählen!"
    if not isinstance(faecher, list):
        faecher = [faecher] if faecher else []

    gueltig = _vermittlung.fachverwaltung.filterGueltigeFaecher(
        [f.strip() for f in faecher if f and f.strip()]
    )
    eintrag.setdefault("suchprofil", {})["faecher"] = gueltig
    _sichern()
    if gueltig:
        return True, f"Suchprofil aktualisiert: {', '.join(gueltig)}"
    return True, "Suchprofil aktualisiert: keine Fächer ausgewählt"


def suchprofil_aktualisieren_gesamt(benutzername, form):
    """
    Alias auf profil_aktualisieren - aktualisiert Suchprofil inkl. Umkreis.
    """
    return profil_aktualisieren(benutzername, form)


def profil_aktualisieren(benutzername, form):
    """
    Aktualisiert die persönlichen Daten (und rollenspezifisch das Such- bzw.
    Angebotsprofil) eines angemeldeten Nutzers.

    Rueckgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """
    eintrag = daten_holen(benutzername)
    if not eintrag:
        return False, "Kein Nutzer gefunden!"

    person = eintrag.get("person", {})
    adresse = person.get("adresse", {})

    # --- Personenbezogene Daten ---
    person["name"] = (form.get("name") or person.get("name", "")).strip()
    person["vorname"] = (form.get("vorname") or person.get("vorname", "")).strip()
    person["geburtsdatum"] = form.get("geburtsdatum") or person.get("geburtsdatum", "")
    person["geschlecht"] = form.get("geschlecht") or person.get("geschlecht", "")
    person["telefonnummer"] = (form.get("telefonnummer") or "").strip()
    person["email"] = (form.get("email") or "").strip()

    adresse["strasse"] = (form.get("strasse") or "").strip()
    adresse["hausnummer"] = (form.get("hausnummer") or "").strip()
    adresse["plz"] = (form.get("plz") or "").strip()
    adresse["ort"] = (form.get("ort") or "").strip()

    if form.get("benachrichtigungsart"):
        eintrag["benachrichtigungsart"] = form.get("benachrichtigungsart")

    # --- Rollenspezifisch: Suchprofil bzw. Angebotsprofil ---
    if eintrag.get("rolle") == "schueler":
        suchprofil = eintrag.setdefault("suchprofil", {})
        suchprofil["klassenstufe"] = _zahl(form.get("klassenstufe"))
        suchprofil["schultyp"] = form.get("schultyp") or ""
        suchprofil["schulname"] = (form.get("schulname") or "").strip()
        suchprofil["preisVon"] = _zahl(form.get("preisVon"))
        suchprofil["preisBis"] = _zahl(form.get("preisBis"))
        suchprofil["umkreisKm"] = _zahl(form.get("umkreisKm"))
        suchprofil["plz"] = (form.get("suchplz") or person.get("adresse", {}).get("plz", "") or "").strip()

        faecher_roh = form.getlist("faecher") if hasattr(form, "getlist") else [form.get("faecher") or ""]
        faecher = [f.strip() for f in faecher_roh if f and f.strip()]
        suchprofil["faecher"] = _vermittlung.fachverwaltung.filterGueltigeFaecher(faecher)
    elif eintrag.get("rolle") == "lehrkraft":
        # Alle Angebotsprofile aus dem Formular uebernehmen
        profile = []
        index = 0
        while form.get(f"fach_{index}"):
            try:
                klassenstufen = [int(k) for k in (form.get(f"klassenstufe_{index}") or "").split(",") if k.strip()]
            except ValueError:
                klassenstufen = []
            profile.append({
                "fach": form.get(f"fach_{index}").strip(),
                "klassenstufe": klassenstufen,
                "schultyp": form.get(f"schultyp_{index}") or "",
                "honorarVon": _zahl(form.get(f"honorarVon_{index}")),
                "honorarBis": _zahl(form.get(f"honorarBis_{index}"))
            })
            index += 1
        eintrag["angebotsprofile"] = profile

    _sichern()
    return True, "Profil erfolgreich aktualisiert!"


def schueler_konto_bezahlen(benutzername, betrag=10.0):
    """
    Schüler bezahlt die Vermittlungsgebühr und schaltet damit
    Kontaktdaten freischalten.

    Rückgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """
    return _vermittlung.schuelerBezahltSetzen(benutzername, betrag)


# ------------------------------------------------------------------
# Chat (Schüler <-> Lehrkraft) - nur wenn beide verbunden sind
# ------------------------------------------------------------------

def chat_partner(benutzername):
    """
    Gibt alle Chat-Partner eines Nutzers zurück (mit Anzeigenamen).

    Rückgabewert:
        list: Liste von dicts mit benutzername und anzeige
    """
    partner = []
    for name in _vermittlung.chatPartner(benutzername):
        partner.append({
            "benutzername": name,
            "anzeige": _anzeige_name(name)
        })
    return partner


def nachricht_senden(absender, empfaenger, text):
    """
    Sendet eine Chat-Nachricht an einen verbundenen Nutzer.

    Rückgabewert:
        tuple: (erfolg: bool, nachricht: str)
    """
    return _vermittlung.nachrichtSenden(absender, empfaenger, text)


def chat_verlauf(benutzername_a, benutzername_b):
    """
    Gibt den Chat-Verlauf zweier Nutzer zurück. Steht noch nichts im Chat,
    wird vorangestellt die Nachricht aus der Vermittlungsanfrage des Schülers
    angezeigt (falls er eine geschrieben hat).

    Rückgabewert:
        list: Liste von Nachrichten (von, an, text, datum, von_anzeige)
    """
    verlauf = _vermittlung.chatVerlauf(benutzername_a, benutzername_b)
    for nachricht in verlauf:
        nachricht["von_anzeige"] = _anzeige_name(nachricht["von"])

    if not verlauf:
        # Anfragenachricht des Schülers als erste Nachricht anzeigen
        for anfrage in _vermittlung.anfragen.anfragenFuerSchueler(benutzername_a):
            if (anfrage["lehrkraft"] == benutzername_b
                    and anfrage.get("nachricht")):
                verlauf.append({
                    "von": benutzername_a,
                    "an": benutzername_b,
                    "text": anfrage["nachricht"],
                    "datum": anfrage.get("datum", ""),
                    "von_anzeige": _anzeige_name(benutzername_a),
                    "aus_anfrage": True
                })
    return verlauf
