"""
Dateiname: nutzer_verwaltung.py
Autor: Fabian Bormeister
Version: 1.0

Enthaelt die Fachklasse NutzerVerwaltung. Sie verwaltet alle
registrierten Nutzer im Arbeitsspeicher und sichert die Daten
in einer JSON-Datei. Aus den gespeicherten Daten werden wieder
Fachklassen-Objekte erzeugt (Nachhilfesuchender, Lehrkraft).
"""

import hashlib
import json
import os

from fachklassen.adresse import Adresse
from fachklassen.nachhilfesuchender import Nachhilfesuchender
from fachklassen.lehrkraft import Lehrkraft
from fachklassen.suchprofil import Suchprofil
from fachklassen.angebotsprofil import Angebotsprofil

DATEI = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "daten",
    "benutzer.json"
)


class NutzerVerwaltung:

    def __init__(self):
        """
        Initialisiert die Verwaltung. Alle Nutzer liegen als
        Dictionary im Arbeitsspeicher (Schluessel = Benutzername)
        und werden nach jeder Aenderung in der JSON-Datei gesichert.
        """

        self.nutzer = {}
        self.lade()

    def _hash(self, passwort: str) -> str:
        """
        Erzeugt aus einem Passwort einen nicht zurueckrechenbaren
        Hashwert (SHA-256), damit keine Klartext-Passwoerter
        gespeichert werden.

        Rueckgabewert:
            str: Hashwert des Passworts
        """

        return hashlib.sha256(passwort.encode("utf-8")).hexdigest()

    def lade(self):
        """
        Laedt alle Nutzer aus der JSON-Datei in den Arbeitsspeicher.
        Gibt es die Datei nicht, wird eine leere Verwaltung erzeugt.
        """

        if os.path.exists(DATEI):
            try:
                with open(DATEI, "r", encoding="utf-8") as datei:
                    inhalt = datei.read().strip()
                    self.nutzer = json.loads(inhalt) if inhalt else {}
            except (json.JSONDecodeError, OSError):
                self.nutzer = {}
        else:
            os.makedirs(os.path.dirname(DATEI), exist_ok=True)
            self.sichere()

    def sichere(self):
        """
        Schreibt alle Nutzer aus dem Arbeitsspeicher in die JSON-Datei.
        """

        with open(DATEI, "w", encoding="utf-8") as datei:
            json.dump(self.nutzer, datei, indent=4, ensure_ascii=False)

    def _naechsteID(self) -> str:
        """
        Vergibt eine fortlaufende ID wie "001", "002", ...

        Rueckgabewert:
            str: neue ID
        """

        return f"{len(self.nutzer) + 1:03d}"

    def istBenutzernameFrei(self, benutzername: str) -> bool:
        """
        Prueft, ob ein Benutzername noch verfuegbar ist.

        Rueckgabewert:
            bool: True, wenn der Name frei ist
        """

        return benutzername not in self.nutzer

    def registrieren(self, formular: dict) -> tuple:
        """
        Registriert einen neuen Nutzer (Schueler oder Lehrkraft).

        Parameter:
            formular (dict): Formulardaten aus der Oberflaeche

        Rueckgabewert:
            tuple: (erfolg: bool, nachricht: str)
        """

        benutzername = (formular.get("benutzername") or "").strip()
        passwort = formular.get("passwort") or ""

        if not benutzername or not passwort:
            return False, "Bitte Benutzername und Passwort angeben."
        if not self.istBenutzernameFrei(benutzername):
            return False, "Dieser Benutzername ist bereits vergeben."

        rolle = formular.get("rolle")
        if rolle not in ("schueler", "lehrkraft"):
            return False, "Bitte Rolle auswaehlen."

        name = (formular.get("name") or "").strip()
        vorname = (formular.get("vorname") or "").strip()
        if not name or not vorname:
            return False, "Bitte Vor- und Nachname angeben."

        adresse = {
            "strasse": (formular.get("strasse") or "").strip(),
            "hausnummer": (formular.get("hausnummer") or "").strip(),
            "plz": (formular.get("plz") or "").strip(),
            "ort": (formular.get("ort") or "").strip()
        }

        eintrag = {
            "id": self._naechsteID(),
            "passwort": self._hash(passwort),
            "rolle": rolle,
            "name": name,
            "vorname": vorname,
            "geburtsdatum": formular.get("geburtsdatum") or "",
            "geschlecht": formular.get("geschlecht") or "",
            "adresse": adresse,
            "telefonnummer": (formular.get("telefonnummer") or "").strip(),
            "email": (formular.get("email") or "").strip()
        }

        if rolle == "schueler":
            eintrag["benachrichtigungsart"] = (
                formular.get("benachrichtigungsart") or "E-Mail")
            eintrag["suchprofil"] = {
                "klassenstufe": self._zahl(formular.get("klassenstufe")),
                "schultyp": formular.get("schultyp") or "",
                "schulname": (formular.get("schulname") or "").strip(),
                "faecher": self._liste(formular.get("faecher")),
                "preisVon": self._zahl(formular.get("preisVon")),
                "preisBis": self._zahl(formular.get("preisBis")),
                "wunschStatus": formular.get("wunschStatus") or "beliebig",
                "wunschGeschlecht": formular.get("wunschGeschlecht") or "beliebig"
            }
        else:
            eintrag["kontaktart"] = formular.get("kontaktart") or "E-Mail"
            eintrag["status"] = formular.get("status") or "Student"
            eintrag["angebotsprofile"] = [{
                "fach": (formular.get("fach") or "").strip(),
                "klassenstufen": self._zahlListe(formular.get("klassenstufen")),
                "schultypen": self._liste(formular.get("schultypen")),
                "honorarVon": self._zahl(formular.get("honorarVon")),
                "honorarBis": self._zahl(formular.get("honorarBis"))
            }]

        self.nutzer[benutzername] = eintrag
        self.sichere()
        return True, "Registrierung erfolgreich."

    def _zahl(self, wert) -> float:
        """
        Wandelt eine Formulareingabe in eine Zahl um.
        Kann der Wert nicht umgewandelt werden, wird 0 geliefert.
        """

        try:
            if wert in (None, ""):
                return 0
            return int(wert) if int(float(wert)) == float(wert) else float(wert)
        except (TypeError, ValueError):
            return 0

    def _zahlListe(self, text) -> list:
        """
        Wandelt einen Text wie "8, 9, 10" in die Liste [8, 9, 10] um.
        """

        if not text:
            return []
        ergebnis = []
        for teil in str(text).split(","):
            teil = teil.strip()
            try:
                ergebnis.append(int(float(teil)))
            except ValueError:
                pass
        return ergebnis

    def _liste(self, text) -> list:
        """
        Wandelt einen Text wie "Gymnasium, Realschule" in eine
        Liste um und entfernt leere Eintraege.
        """

        if not text:
            return []
        return [t.strip() for t in str(text).split(",") if t.strip()]

    def anmelden(self, benutzername: str, passwort: str) -> bool:
        """
        Prueft Benutzername und Passwort (Vergleich der Hashwerte).

        Rueckgabewert:
            bool: True, wenn die Anmeldedaten stimmen
        """

        eintrag = self.nutzer.get(benutzername)
        if not eintrag:
            return False
        return eintrag["passwort"] == self._hash(passwort)

    def _adresse(self, eintrag: dict) -> Adresse:
        """
        Erzeugt aus den gespeicherten Daten ein Adresse-Objekt.

        Rueckgabewert:
            Adresse: Objekt der Fachklasse Adresse
        """

        a = eintrag.get("adresse", {})
        return Adresse(
            a.get("strasse", ""),
            a.get("hausnummer", ""),
            a.get("plz", ""),
            a.get("ort", "")
        )

    def holeNachhilfesuchenden(self, benutzername: str):
        """
        Erzeugt aus den gespeicherten Daten ein Objekt der
        Fachklasse Nachhilfesuchender.

        Rueckgabewert:
            Nachhilfesuchender oder None, falls nicht vorhanden
        """

        e = self.nutzer.get(benutzername)
        if not e or e["rolle"] != "schueler":
            return None

        s = e.get("suchprofil", {})
        suchprofil = Suchprofil(
            s.get("klassenstufe", 0),
            s.get("schultyp", ""),
            s.get("schulname", ""),
            s.get("faecher", []),
            s.get("preisVon", 0),
            s.get("preisBis", 0),
            s.get("wunschStatus", "beliebig"),
            s.get("wunschGeschlecht", "beliebig")
        )
        schueler = Nachhilfesuchender(
            e["id"], e["name"], e["vorname"], e["geburtsdatum"],
            e["geschlecht"], self._adresse(e), e["telefonnummer"],
            e["email"], e.get("benachrichtigungsart", "E-Mail"),
            suchprofil
        )

        # Bereits gezahlte Gebuehren und gespeicherte Ergebnisse uebernehmen
        if e.get("vermittlungBezahlt"):
            schueler.zahleVermittlung()
        schueler.speichereErgebnisliste(e.get("ergebnisliste", []))
        return schueler

    def holeLehrkraft(self, benutzername: str):
        """
        Erzeugt aus den gespeicherten Daten ein Objekt der
        Fachklasse Lehrkraft.

        Rueckgabewert:
            Lehrkraft oder None, falls nicht vorhanden
        """

        e = self.nutzer.get(benutzername)
        if not e or e["rolle"] != "lehrkraft":
            return None

        profile = []
        for p in e.get("angebotsprofile", []):
            profile.append(Angebotsprofil(
                p.get("fach", ""),
                p.get("klassenstufen", []),
                p.get("schultypen", []),
                p.get("honorarVon", 0),
                p.get("honorarBis", 0)
            ))
        lehrkraft = Lehrkraft(
            e["id"], e["name"], e["vorname"], e["geburtsdatum"],
            e["geschlecht"], self._adresse(e), e["telefonnummer"],
            e["email"], e.get("kontaktart", "E-Mail"),
            e.get("status", "Student"), profile
        )

        # Bereits gezahlte Gebuehr uebernehmen
        if e.get("registrierungBezahlt"):
            lehrkraft.zahleRegistrierung()
            lehrkraft.datumLetzteZahlung = e.get("datumLetzteZahlung")
        return lehrkraft

    def holeAlleLehrkraefte(self) -> list:
        """
        Erzeugt Objekte aller registrierten Lehrkraefte.

        Rueckgabewert:
            list: Liste von Lehrkraft-Objekten
        """

        lehrkraefte = []
        for benutzername in self.nutzer:
            lehrkraft = self.holeLehrkraft(benutzername)
            if lehrkraft:
                lehrkraefte.append(lehrkraft)
        return lehrkraefte

    def gibID(self, benutzername: str) -> str:
        """
        Liefert die ID eines Nutzers.

        Rueckgabewert:
            str: ID des Nutzers
        """

        return self.nutzer.get(benutzername, {}).get("id", "")

    def holeRolle(self, benutzername: str) -> str:
        """
        Liefert die Rolle eines Nutzers ("schueler" oder "lehrkraft").

        Rueckgabewert:
            str: Rolle des Nutzers
        """

        return self.nutzer.get(benutzername, {}).get("rolle", "")

    def holeEintrag(self, benutzername: str) -> dict:
        """
        Liefert den gespeicherten Datensatz eines Nutzers
        (fuer die Anzeige in der Oberflaeche).

        Rueckgabewert:
            dict: gespeicherte Daten des Nutzers
        """

        return self.nutzer.get(benutzername, {})

    def speichereErgebnisliste(self, benutzername: str, liste: list):
        """
        Speichert die Ergebnisliste eines Schuelers dauerhaft.

        Parameter:
            benutzername (str): Benutzername des Schuelers
            liste (list): Liste mit potenziellen Lehrkraeften
        """

        eintrag = self.nutzer.get(benutzername)
        if eintrag:
            eintrag["ergebnisliste"] = liste
            self.sichere()

    def vermittlungBezahlen(self, benutzername: str) -> bool:
        """
        Setzt beim Schueler den Zustand "Vermittlung bezahlt".

        Rueckgabewert:
            bool: True, wenn erfolgreich
        """

        eintrag = self.nutzer.get(benutzername)
        if eintrag and eintrag["rolle"] == "schueler":
            eintrag["vermittlungBezahlt"] = True
            self.sichere()
            return True
        return False

    def registrierungBezahlen(self, benutzername: str) -> bool:
        """
        Setzt bei der Lehrkraft den Zustand "Registrierung bezahlt"
        und speichert das heutige Datum als letzten Zahlungseingang.

        Rueckgabewert:
            bool: True, wenn erfolgreich
        """

        eintrag = self.nutzer.get(benutzername)
        if eintrag and eintrag["rolle"] == "lehrkraft":
            eintrag["registrierungBezahlt"] = True
            eintrag["datumLetzteZahlung"] = (
                __import__("datetime").date.today().isoformat())
            self.sichere()
            return True
        return False
