"""
Dateiname: hauptfenster.py
Autor: Fabian Bormeister, Anton Kruppa
Version: 1.0

Die Desktop-Gui von SORGENLOS mit CustomTkinter (moderne Variante von
tkinter). Sie nutzt dieselbe Verwaltungsschicht wie die Web-Version
(gui/logik/daten_logik.py) und zeigt dieselben Screens:

    1  Startmenue
    2A Login / 2B Registrierung
    3  Dashboard
    5  Faecher / Suche / Anfragen
    6  Anfragen der Lehrkraft
    7  Konto mit Profilbearbeitung
"""

import sys
import os

# Verwaltungsschicht finden (liegt im Projektstamm)
PROJEKT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJEKT_ROOT not in sys.path:
    sys.path.insert(0, PROJEKT_ROOT)

import customtkinter as ctk

from gui.logik.daten_logik import (
    benutzer_anmelden,
    benutzer_registrieren,
    daten_holen,
    passwort_aendern,
    suche_lehrkraefte,
    alle_faecher,
    faecher_mit_anzahl,
    anfrage_senden,
    anfragen_des_schuelers,
    anfragen_der_lehrkraft,
    anfrage_bearbeiten,
    kontakt_daten_sichtbar,
    schueler_konto_bezahlen,
    suchprofil_faecher_aktualisieren,
    profil_aktualisieren,
    chat_partner,
    nachricht_senden,
    chat_verlauf
)

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")

FAECHER = alle_faecher()
SCHULTYPEN = ["Gymnasium", "Realschule", "Hauptschule", "Gesamtschule"]


class Hauptfenster(ctk.CTk):
    """Hauptfenster mit Seitenwechsel wie in der Web-Version."""

    def __init__(self):
        super().__init__()
        self.title("SORGENLOS - Nachhilfe-Vermittlung (Desktop)")
        self.geometry("780x620")
        self.minsize(680, 540)

        self.aktueller_benutzer = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.seite = ctk.CTkFrame(self, fg_color="transparent")
        self.seite.grid(row=0, column=0, sticky="nsew")

        self.zu_startseite()

    # ------------------------------------------------------------------
    # Hilfsfunktionen
    # ------------------------------------------------------------------

    def _leeren(self):
        for kind in self.seite.winfo_children():
            kind.destroy()

    def _kopf(self, titel, hinweis=""):
        """Kopfzeile einer Seite mit Zurueck-Button zum Dashboard."""
        kopf = ctk.CTkFrame(self.seite, fg_color="transparent")
        kopf.pack(fill="x", padx=20, pady=(18, 8))

        box = ctk.CTkFrame(kopf, fg_color="transparent")
        box.pack(side="left")
        ctk.CTkLabel(box, text=titel, font=("Arial", 22, "bold")).pack(anchor="w")
        if hinweis:
            ctk.CTkLabel(box, text=hinweis, text_color="gray60").pack(anchor="w")

        if self.aktueller_benutzer:
            ctk.CTkButton(kopf, text="Zurueck", width=110, fg_color="gray40",
                          command=self.zu_dashboard).pack(side="right")

    def _meldung(self, text, erfolg=True):
        farbe = "green" if erfolg else "red"
        ctk.CTkLabel(self.seite, text=text, text_color=farbe,
                     font=("Arial", 13, "bold")).pack(pady=6)

    def _eingabe(self, eltern, beschriftung, wert=""):
        ctk.CTkLabel(eltern, text=beschriftung, anchor="w").pack(fill="x", pady=(8, 0))
        feld = ctk.CTkEntry(eltern)
        feld.pack(fill="x", pady=2)
        feld.insert(0, str(wert))
        return feld

    # ------------------------------------------------------------------
    # SCREEN 1: Startmenue
    # ------------------------------------------------------------------

    def zu_startseite(self):
        self._leeren()
        self._kopf("SORGENLOS", "Deine digitale Nachhilfe-Vermittlung")

        box = ctk.CTkFrame(self.seite, fg_color="transparent")
        box.pack(expand=True)
        ctk.CTkLabel(box, text="Willkommen!",
                     font=("Arial", 26, "bold")).pack(pady=(0, 6))
        ctk.CTkLabel(box, text="Finde schnell und unkompliziert passende Lernunterstuetzung.",
                     text_color="gray60").pack(pady=(0, 20))
        ctk.CTkButton(box, text="Einloggen", width=220,
                      command=self.zu_login).pack(pady=5)
        ctk.CTkButton(box, text="Registrieren", width=220, fg_color="gray40",
                      command=self.zu_registrierung).pack(pady=5)

    # ------------------------------------------------------------------
    # SCREEN 2A: Login
    # ------------------------------------------------------------------

    def zu_login(self):
        self._leeren()
        self._kopf("Anmelden", "Login-Daten eingeben")
        ctk.CTkButton(self.seite, text="Zurueck zum Startmenue", width=160,
                      fg_color="gray40", command=self.zu_startseite).pack(anchor="e", padx=20)

        box = ctk.CTkFrame(self.seite)
        box.pack(padx=20, pady=10, fill="x")

        name_feld = self._eingabe(box, "Benutzername")
        pw_feld = ctk.CTkEntry(box, show="*")
        ctk.CTkLabel(box, text="Passwort", anchor="w").pack(fill="x", pady=(8, 0))
        pw_feld.pack(fill="x", pady=2)

        def anmelden():
            if benutzer_anmelden(name_feld.get().strip(), pw_feld.get()):
                self.aktueller_benutzer = name_feld.get().strip()
                self.zu_dashboard()
            else:
                self._meldung("Falscher Name oder Passwort!", erfolg=False)

        ctk.CTkButton(box, text="Anmelden", command=anmelden).pack(pady=14, fill="x")
        ctk.CTkButton(box, text="Noch keinen Account? Jetzt registrieren",
                      fg_color="gray40", command=self.zu_registrierung).pack(fill="x")

    # ------------------------------------------------------------------
    # SCREEN 2B: Registrierung
    # ------------------------------------------------------------------

    def zu_registrierung(self):
        self._leeren()
        self._kopf("Account erstellen", "Schritt 1: Rolle waehlen")

        rolle_var = ctk.StringVar(value="schueler")
        auswahl = ctk.CTkFrame(self.seite, fg_color="transparent")
        auswahl.pack(fill="x", padx=20)
        ctk.CTkRadioButton(auswahl, text="Nachhilfe suchen (Schueler)",
                           variable=rolle_var, value="schueler").pack(side="left", padx=(0, 24))
        ctk.CTkRadioButton(auswahl, text="Nachhilfe anbieten (Lehrkraft)",
                           variable=rolle_var, value="lehrkraft").pack(side="left")

        form = ctk.CTkScrollableFrame(self.seite, height=380)
        form.pack(fill="both", expand=True, padx=20, pady=10)

        name_feld = self._eingabe(form, "Benutzername")
        pw_feld = ctk.CTkEntry(form, show="*")
        ctk.CTkLabel(form, text="Passwort", anchor="w").pack(fill="x", pady=(8, 0))
        pw_feld.pack(fill="x", pady=2)

        zeile = ctk.CTkFrame(form, fg_color="transparent")
        zeile.pack(fill="x")
        vorname_feld = self._eingabe(zeile, "Vorname")
        nachname_feld = self._eingabe(zeile, "Nachname")

        geschlecht_var = ctk.StringVar(value="m")
        zeile2 = ctk.CTkFrame(form, fg_color="transparent")
        zeile2.pack(fill="x")
        geb_feld = self._eingabe(zeile2, "Geburtsdatum (JJJJ-MM-TT)")
        ctk.CTkLabel(zeile2, text="Geschlecht", anchor="w").pack(fill="x", pady=(8, 0))
        ctk.CTkOptionMenu(zeile2, values=["m", "w", "d"],
                          variable=geschlecht_var).pack(fill="x", pady=2)

        zeile3 = ctk.CTkFrame(form, fg_color="transparent")
        zeile3.pack(fill="x")
        strasse_feld = self._eingabe(zeile3, "Strasse")
        hausnr_feld = self._eingabe(zeile3, "Nr.")
        zeile4 = ctk.CTkFrame(form, fg_color="transparent")
        zeile4.pack(fill="x")
        plz_feld = self._eingabe(zeile4, "PLZ")
        ort_feld = self._eingabe(zeile4, "Ort")

        zeile5 = ctk.CTkFrame(form, fg_color="transparent")
        zeile5.pack(fill="x")
        tel_feld = self._eingabe(zeile5, "Telefonnummer")
        mail_feld = self._eingabe(zeile5, "E-Mail")

        # --- Schueler-Spezifisch: Suchprofil ---
        schueler_box = ctk.CTkFrame(form, fg_color="transparent")

        zeile6 = ctk.CTkFrame(schueler_box, fg_color="transparent")
        zeile6.pack(fill="x")
        klasse_feld = self._eingabe(zeile6, "Klassenstufe")
        schultyp_menu = None
        ctk.CTkLabel(zeile6, text="Schultyp", anchor="w").pack(fill="x", pady=(8, 0))
        schultyp_menu = ctk.CTkOptionMenu(zeile6, values=SCHULTYPEN + ["egal"])
        schultyp_menu.pack(fill="x", pady=2)
        schulname_feld = self._eingabe(schueler_box, "Schulname")

        ctk.CTkLabel(schueler_box, text="Faecher (Mehrfachauswahl mit Strg)", anchor="w").pack(fill="x", pady=(8, 0))
        faecher_box = ctk.CTkScrollableFrame(schueler_box, height=110)
        faecher_box.pack(fill="x", pady=2)
        fach_variablen = []
        for fach in FAECHER:
            var = ctk.BooleanVar(value=False)
            ctk.CTkCheckBox(faecher_box, text=fach, variable=var).grid(
                column=(len(fach_variablen) % 4), row=(len(fach_variablen) // 4), padx=6, pady=2, sticky="w")
            fach_variablen.append(var)

        zeile7 = ctk.CTkFrame(schueler_box, fg_color="transparent")
        zeile7.pack(fill="x")
        preis_von_feld = self._eingabe(zeile7, "Preis von (Euro/h)", 10)
        preis_bis_feld = self._eingabe(zeile7, "Preis bis (Euro/h)", 20)

        zeile8 = ctk.CTkFrame(schueler_box, fg_color="transparent")
        zeile8.pack(fill="x")
        umkreis_feld = self._eingabe(zeile8, "Umkreis in km (0 = egal)", 0)
        such_plz_feld = self._eingabe(zeile8, "PLZ fuer Umkreissuche", "")

        # --- Lehrkraft-Spezifisch: Angebotsprofil ---
        lehrkraft_box = ctk.CTkFrame(form, fg_color="transparent")
        ctk.CTkLabel(lehrkraft_box, text="Angebotsprofil", font=("Arial", 15, "bold")).pack(anchor="w", pady=(8, 0))
        fach_menu = ctk.CTkOptionMenu(lehrkraft_box, values=FAECHER)
        ctk.CTkLabel(lehrkraft_box, text="Hauptfach", anchor="w").pack(fill="x", pady=(8, 0))
        fach_menu.pack(fill="x", pady=2)
        klassen_feld = self._eingabe(lehrkraft_box, "Klassenstufen (mit Komma, z.B. 8, 9, 10)")
        lk_schultyp_menu = ctk.CTkOptionMenu(lehrkraft_box, values=SCHULTYPEN)
        ctk.CTkLabel(lehrkraft_box, text="Schultyp", anchor="w").pack(fill="x", pady=(8, 0))
        lk_schultyp_menu.pack(fill="x", pady=2)
        zeile8 = ctk.CTkFrame(lehrkraft_box, fg_color="transparent")
        zeile8.pack(fill="x")
        honorar_von_feld = self._eingabe(zeile8, "Honorar von (Euro/h)", 15)
        honorar_bis_feld = self._eingabe(zeile8, "Honorar bis (Euro/h)", 25)

        def rolle_gewaechselt():
            if rolle_var.get() == "schueler":
                schueler_box.pack(fill="x", pady=4)
                lehrkraft_box.pack_forget()
            else:
                lehrkraft_box.pack(fill="x", pady=4)
                schueler_box.pack_forget()

        for radio in auswahl.winfo_children():
            radio.configure(command=rolle_gewaechselt)
        rolle_gewaechselt()

        def registrieren():
            daten = {
                "username": name_feld.get().strip(),
                "password": pw_feld.get(),
                "rolle": rolle_var.get(),
                "name": nachname_feld.get().strip(),
                "vorname": vorname_feld.get().strip(),
                "geburtsdatum": geb_feld.get().strip(),
                "geschlecht": geschlecht_var.get(),
                "strasse": strasse_feld.get().strip(),
                "hausnummer": hausnr_feld.get().strip(),
                "plz": plz_feld.get().strip(),
                "ort": ort_feld.get().strip(),
                "telefonnummer": tel_feld.get().strip(),
                "email": mail_feld.get().strip(),
                "benachrichtigungsart": "E-Mail"
            }
            if rolle_var.get() == "schueler":
                daten.update({
                    "klassenstufe": klasse_feld.get().strip(),
                    "schultyp": schultyp_menu.get(),
                    "schulname": schulname_feld.get().strip(),
                    "faecher": [fach for fach, var in zip(FAECHER, fach_variablen) if var.get()],
                    "preisVon": preis_von_feld.get().strip(),
                    "preisBis": preis_bis_feld.get().strip(),
                    "umkreisKm": umkreis_feld.get().strip(),
                    "plz": such_plz_feld.get().strip()
                })
            else:
                daten.update({
                    "fach": fach_menu.get(),
                    "klassenstufe": klassen_feld.get().strip(),
                    "schultyp": lk_schultyp_menu.get(),
                    "honorarVon": honorar_von_feld.get().strip(),
                    "honorarBis": honorar_bis_feld.get().strip()
                })

            erfolg, nachricht = benutzer_registrieren(_Form(daten))
            if erfolg:
                self.zu_login()
            else:
                self._meldung(nachricht, erfolg=False)

        ctk.CTkButton(form, text="Jetzt registrieren", command=registrieren).pack(pady=16, fill="x")

    # ------------------------------------------------------------------
    # SCREEN 3: Dashboard
    # ------------------------------------------------------------------

    def zu_dashboard(self):
        if not self.aktueller_benutzer:
            self.zu_login()
            return

        nutzer = daten_holen(self.aktueller_benutzer)
        rolle = nutzer.get("rolle", "")

        self._leeren()
        self._kopf(f"Hallo, {self.aktueller_benutzer}!",
                   "Nachhilfesuchender" if rolle == "schueler" else "Lehrkraft")
        ctk.CTkButton(self.seite, text="Ausloggen", width=110, fg_color="red",
                      command=self.abmelden).pack(anchor="e", padx=20)

        kacheln = ctk.CTkFrame(self.seite, fg_color="transparent")
        kacheln.pack(fill="x", padx=20, pady=10)

        if rolle == "schueler":
            ctk.CTkButton(kacheln, text="Faecher ansehen", height=60,
                          command=self.zu_faecher).pack(side="left", padx=4, expand=True, fill="x")
            ctk.CTkButton(kacheln, text="Lehrkraefte finden", height=60,
                          command=self.zu_suche).pack(side="left", padx=4, expand=True, fill="x")
            ctk.CTkButton(kacheln, text="Meine Anfragen", height=60,
                          command=self.zu_meine_anfragen).pack(side="left", padx=4, expand=True, fill="x")
            ctk.CTkButton(kacheln, text="Chat", height=60,
                          command=self.zu_chat).pack(side="left", padx=4, expand=True, fill="x")
        else:
            ctk.CTkButton(kacheln, text="Anfragen", height=60,
                          command=self.zu_anfragen_lehrkraft).pack(side="left", padx=4, expand=True, fill="x")
            ctk.CTkButton(kacheln, text="Registrierung bezahlen", height=60,
                          command=self.zu_zahlung).pack(side="left", padx=4, expand=True, fill="x")
            ctk.CTkButton(kacheln, text="Chat", height=60,
                          command=self.zu_chat).pack(side="left", padx=4, expand=True, fill="x")

        # Profilvorschau
        vorschau = ctk.CTkFrame(self.seite)
        vorschau.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        if rolle == "schueler":
            sp = nutzer.get("suchprofil", {})
            text = (f"Klassenstufe: {sp.get('klassenstufe', '-')}\n"
                    f"Faecher: {', '.join(sp.get('faecher', [])) or '-'}\n"
                    f"Preis: {sp.get('preisVon', 0)} - {sp.get('preisBis', 0)} Euro/h")
        else:
            zeilen = [f"{a.get('fach', '?')}: {a.get('honorarVon', 0)} - {a.get('honorarBis', 0)} Euro/h"
                      for a in nutzer.get("angebotsprofile", [])]
            text = "\n".join(zeilen) or "Noch keine Angebote"
        ctk.CTkLabel(vorschau, text=text, justify="left", font=("Arial", 14)).pack(padx=14, pady=12, anchor="w")

        ctk.CTkButton(self.seite, text="Mein Konto (Profil anpassen)", width=240,
                      command=self.zu_konto).pack(pady=(0, 14))

    def abmelden(self):
        self.aktueller_benutzer = None
        self.zu_startseite()

    # ------------------------------------------------------------------
    # SCREEN 5: Faecher
    # ------------------------------------------------------------------

    def zu_faecher(self):
        nutzer = daten_holen(self.aktueller_benutzer)
        ist_schueler = nutzer.get("rolle") == "schueler"

        self._leeren()
        self._kopf("Faecheruebersicht",
                   "Haken setzen, um Faecher in dein Suchprofil aufzunehmen" if ist_schueler
                   else "So viele aktive Lehrkraefte bieten jedes Fach an")

        anzahl = faecher_mit_anzahl()
        meine_faecher = nutzer.get("suchprofil", {}).get("faecher", []) if ist_schueler else []

        tabelle = ctk.CTkScrollableFrame(self.seite)
        tabelle.pack(fill="both", expand=True, padx=20, pady=10)

        kopf = ctk.CTkFrame(tabelle, fg_color="transparent")
        kopf.pack(fill="x")
        if ist_schueler:
            ctk.CTkLabel(kopf, text="Suchen", width=90, font=("Arial", 13, "bold")).pack(side="left")
        ctk.CTkLabel(kopf, text="Fach", width=180, font=("Arial", 13, "bold")).pack(side="left")
        ctk.CTkLabel(kopf, text="Lehrkraefte", width=120, font=("Arial", 13, "bold")).pack(side="left")

        variablen = {}
        for fach, count in anzahl.items():
            zeile = ctk.CTkFrame(tabelle, fg_color="transparent")
            zeile.pack(fill="x", pady=2)
            if ist_schueler:
                var = ctk.BooleanVar(value=fach in meine_faecher)
                variablen[fach] = var
                ctk.CTkCheckBox(zeile, text="", width=90, variable=var).pack(side="left")
            ctk.CTkLabel(zeile, text=fach, width=180, anchor="w").pack(side="left")
            ctk.CTkLabel(zeile, text=str(count), width=120, anchor="w").pack(side="left")
            if count > 0:
                ctk.CTkButton(zeile, text="Lehrkraefte anzeigen", width=170, height=26,
                              command=lambda f=fach: self.zu_suche(f)).pack(side="left")

        def speichern():
            ausgewaehlt = [fach for fach, var in variablen.items() if var.get()]
            erfolg, meldung = suchprofil_faecher_aktualisieren(self.aktueller_benutzer, ausgewaehlt)
            self._meldung(meldung, erfolg)

        if ist_schueler:
            ctk.CTkButton(self.seite, text="Auswahl speichern", command=speichern).pack(pady=10)

    # ------------------------------------------------------------------
    # SCREEN 5a: Suche
    # ------------------------------------------------------------------

    def zu_suche(self, fach=None, zum_profil_passend=False):
        """
        Zeigt passende Lehrkraefte. Modi:
        - fach: alle aktiven Lehrkraefte genau dieses Fachs
        - zum_profil_passend: Treffer zum Suchprofil des Schuelers
        - sonst: alle aktiven Lehrkraefte
        """

        from gui.logik.daten_logik import (suche_lehrkraefte_nach_fach,
                                           alle_aktive_lehrkraefte)

        if fach:
            treffer = suche_lehrkraefte_nach_fach(fach)
            untertitel = f"{len(treffer)} Lehrkraefte im Fach {fach}"
        elif zum_profil_passend:
            treffer = suche_lehrkraefte(self.aktueller_benutzer)
            untertitel = f"{len(treffer)} Treffer basierend auf deinem Suchprofil"
        else:
            treffer = alle_aktive_lehrkraefte()
            untertitel = f"{len(treffer)} aktive Lehrkraefte (alle Faecher)"

        self._leeren()
        self._kopf("Lehrkraefte finden", untertitel)

        # Filterleiste: Anzeigemodus umschalten
        filterleiste = ctk.CTkFrame(self.seite, fg_color="transparent")
        filterleiste.pack(fill="x", padx=20, pady=(0, 6))
        ctk.CTkButton(filterleiste, text="Zum Profil passend", width=170,
                      fg_color="blue" if zum_profil_passend and not fach else "gray40",
                      command=lambda: self.zu_suche(zum_profil_passend=True)).pack(side="left", padx=(0, 8))
        ctk.CTkButton(filterleiste, text="Alle Lehrkraefte", width=170,
                      fg_color="blue" if not zum_profil_passend and not fach else "gray40",
                      command=lambda: self.zu_suche()).pack(side="left", padx=(0, 8))

        fach_menu = ctk.CTkOptionMenu(filterleiste, values=["alle Faecher"] + FAECHER,
                                      width=180)
        fach_menu.set(fach if fach else "alle Faecher")

        def fach_gewaehlt():
            gewaehlt = fach_menu.get()
            self.zu_suche(fach=None if gewaehlt == "alle Faecher" else gewaehlt,
                          zum_profil_passend=zum_profil_passend)

        fach_menu.configure(command=fach_gewaehlt)
        fach_menu.pack(side="left", padx=(0, 8))

        if not treffer:
            ctk.CTkLabel(self.seite, text="Leider keine Lehrkraefte gefunden.\n"
                                          "Passe den Filter an oder waehle 'Alle Lehrkraefte'.",
                         text_color="gray60", justify="left").pack(pady=20)
            ctk.CTkButton(self.seite, text="Zurueck zu den Faechern",
                          command=self.zu_faecher).pack()
            return

        liste = ctk.CTkScrollableFrame(self.seite)
        liste.pack(fill="both", expand=True, padx=20, pady=10)

        for t in treffer:
            karte = ctk.CTkFrame(liste)
            karte.pack(fill="x", pady=6)
            profil = t["profil"]
            ctk.CTkLabel(karte, text=t["lehrkraft"], font=("Arial", 16, "bold")).pack(anchor="w", padx=12, pady=(10, 2))
            info = (f"Fach: {profil['fach']}   |   Klassenstufen: {', '.join(map(str, profil['klassenstufe']))}\n"
                    f"Schultyp: {profil['schultyp'] or 'egal'}   |   Honorar: "
                    f"{profil['honorarVon']} - {profil['honorarBis']} Euro/h")
            ctk.CTkLabel(karte, text=info, justify="left").pack(anchor="w", padx=12)

            nachricht_feld = ctk.CTkEntry(karte, placeholder_text="Kurze Nachricht an die Lehrkraft (optional)")
            nachricht_feld.pack(fill="x", padx=12, pady=4)

            lehrkraft_name = t["benutzername"]
            fach = profil["fach"]

            def senden(name=lehrkraft_name, f=fach, feld=nachricht_feld):
                erfolg, meldung = anfrage_senden(self.aktueller_benutzer, name, f, feld.get())
                self._meldung(meldung, erfolg)

            ctk.CTkButton(karte, text="Anfrage senden", width=150,
                          command=senden).pack(anchor="e", padx=12, pady=(2, 10))

    # ------------------------------------------------------------------
    # SCREEN 5e: Meine Anfragen (Schueler)
    # ------------------------------------------------------------------

    def zu_meine_anfragen(self):
        anfragen = anfragen_des_schuelers(self.aktueller_benutzer)
        bezahlt = daten_holen(self.aktueller_benutzer).get("kontoBezahlt", False)

        self._leeren()
        self._kopf("Meine Anfragen", "Stand deiner Vermittlungsanfragen")

        liste = ctk.CTkScrollableFrame(self.seite)
        liste.pack(fill="both", expand=True, padx=20, pady=10)

        for a in anfragen:
            karte = ctk.CTkFrame(liste)
            karte.pack(fill="x", pady=6)
            status = a["status"]
            farbe = {"angenommen": "green", "abgelehnt": "red"}.get(status, "gray50")
            ctk.CTkLabel(karte, text=f"{a['lehrkraft_anzeige']}  -  {a['fach']}  ({a['datum']})",
                         font=("Arial", 14, "bold")).pack(anchor="w", padx=12, pady=(10, 2))
            ctk.CTkLabel(karte, text=f"Status: ", text_color="gray60").pack(side="left", padx=12)
            ctk.CTkLabel(karte, text=status, text_color=farbe, font=("Arial", 13, "bold")).pack(side="left")

            if status == "angenommen":
                if bezahlt:
                    lehrkraft = a["lehrkraft"]
                    ctk.CTkButton(karte, text="Kontaktdaten", width=140,
                                  command=lambda n=lehrkraft: self.zu_kontakt(n)).pack(side="right", padx=12, pady=8)
                else:
                    def bezahlen():
                        erfolg, meldung = schueler_konto_bezahlen(self.aktueller_benutzer)
                        self._meldung(meldung, erfolg)
                        self.zu_meine_anfragen()
                    ctk.CTkButton(karte, text="Kontakt freischalten (10 Euro)", width=200,
                                  fg_color="orange", command=bezahlen).pack(side="right", padx=12, pady=8)

        if not anfragen:
            ctk.CTkLabel(liste, text="Du hast noch keine Anfragen gesendet.",
                         text_color="gray60").pack(pady=16)

        if anfragen and not bezahlt:
            def bezahlen_alle():
                erfolg, meldung = schueler_konto_bezahlen(self.aktueller_benutzer)
                self._meldung(meldung, erfolg)
                self.zu_meine_anfragen()
            ctk.CTkButton(self.seite, text="Jetzt 10 Euro bezahlen (Konto freischalten)",
                          fg_color="orange", command=bezahlen_alle).pack(pady=10)

    # ------------------------------------------------------------------
    # SCREEN 5c: Kontaktdaten
    # ------------------------------------------------------------------

    def zu_kontakt(self, lehrkraftname):
        erlaubt = kontakt_daten_sichtbar(self.aktueller_benutzer, lehrkraftname)
        lehrkraft = daten_holen(lehrkraftname)

        self._leeren()
        self._kopf("Kontaktdaten", lehrkraftname)

        karte = ctk.CTkFrame(self.seite)
        karte.pack(padx=20, pady=10, fill="both", expand=True)

        if erlaubt and lehrkraft:
            person = lehrkraft["person"]
            adresse = person.get("adresse", {})
            text = (f"{person.get('vorname', '')} {person.get('name', '')}\n\n"
                    f"E-Mail: {person.get('email', '-')}\n"
                    f"Telefon: {person.get('telefonnummer', '-')}\n"
                    f"Adresse: {adresse.get('strasse', '')} {adresse.get('hausnummer', '')}, "
                    f"{adresse.get('plz', '')} {adresse.get('ort', '')}")
            ctk.CTkLabel(karte, text=text, justify="left", font=("Arial", 15)).pack(padx=16, pady=14, anchor="w")
            ctk.CTkLabel(karte, text="Die Lehrkraft hat deine Anfrage angenommen. Nimm jetzt Kontakt auf.",
                         text_color="gray60").pack(padx=16, pady=(0, 12))
        else:
            ctk.CTkLabel(karte, text="Noch nicht freigeschaltet", font=("Arial", 16, "bold")).pack(pady=(14, 4))
            ctk.CTkLabel(karte, text=("Du siehst die Kontaktdaten erst, wenn die Lehrkraft deine\n"
                                      "Anfrage angenommen hat und du die Vermittlungsgebuehr bezahlt hast."),
                         text_color="gray60").pack(padx=16, pady=6)

    # ------------------------------------------------------------------
    # SCREEN 8: Chat
    # ------------------------------------------------------------------

    def zu_chat(self, partnername=None):
        """
        Zeigt die Chat-Seite. Ohne partnername: Partnerauswahl,
        mit partnername: Verlauf und Eingabefeld.
        """

        self._leeren()

        if partnername is None:
            self._kopf("Chat", "Waehle einen Chat-Partner aus")

            partner = chat_partner(self.aktueller_benutzer)
            if not partner:
                ctk.CTkLabel(self.seite,
                             text="Noch keine Chat-Partner. Chatten wird moeglich,\nsobald eine Anfrage angenommen wurde.",
                             text_color="gray60", justify="left").pack(pady=20)
                return

            liste = ctk.CTkScrollableFrame(self.seite)
            liste.pack(fill="both", expand=True, padx=20, pady=10)
            for p in partner:
                zeile = ctk.CTkFrame(liste)
                zeile.pack(fill="x", pady=4)
                ctk.CTkLabel(zeile, text=p["anzeige"], font=("Arial", 14)).pack(side="left", padx=12)
                ctk.CTkButton(zeile, text="Chat oeffnen", width=140,
                              command=lambda n=p["benutzername"]: self.zu_chat(n)).pack(side="right", padx=12, pady=6)
            return

        # --- Chat mit einem bestimmten Partner ---
        verlauf = chat_verlauf(self.aktueller_benutzer, partnername)

        self._leeren()
        self._kopf(f"Chat mit {partnername}", "SchÃ¼ler und Lehrkraft schreiben sich hier")

        anzeige = ctk.CTkTextbox(self.seite, height=280)
        anzeige.pack(fill="both", expand=True, padx=20, pady=10)
        anzeige.configure(state="disabled")

        anzeige.configure(state="normal")
        if not verlauf:
            anzeige.insert("end", "Noch keine Nachrichten.\n")
        for nachricht in verlauf:
            rolle_text = "Ich" if nachricht["von"] == self.aktueller_benutzer else nachricht["von_anzeige"]
            hinweis = " (Anfragenachricht)" if nachricht.get("aus_anfrage") else ""
            anzeige.insert("end", f"[{nachricht['datum']}] {rolle_text}{hinweis}: {nachricht['text']}\n")
        anzeige.configure(state="disabled")
        anzeige.see("end")

        eingabe = ctk.CTkEntry(self.seite, placeholder_text="Nachricht schreiben ...")
        eingabe.pack(fill="x", padx=20, pady=(0, 6))

        def senden():
            erfolg, meldung = nachricht_senden(self.aktueller_benutzer, partnername, eingabe.get())
            if erfolg:
                self.zu_chat(partnername)  # Seite mit neuem Verlauf neu aufbauen
            else:
                self._meldung(meldung, erfolg=False)

        def zurueck_zur_auswahl():
            self.zu_chat()

        ctk.CTkButton(self.seite, text="Senden", command=senden).pack(fill="x", padx=20)
        ctk.CTkButton(self.seite, text="Zurueck zur Partnerauswahl", width=200,
                      fg_color="gray40", command=zurueck_zur_auswahl).pack(pady=(6, 14))

    # ------------------------------------------------------------------
    # SCREEN 6a/6b: Anfragen der Lehrkraft
    # ------------------------------------------------------------------

    def zu_anfragen_lehrkraft(self):
        anfragen = anfragen_der_lehrkraft(self.aktueller_benutzer)

        self._leeren()
        self._kopf("Eingegangene Anfragen", "Anfragen von Schuelern an dich")

        liste = ctk.CTkScrollableFrame(self.seite)
        liste.pack(fill="both", expand=True, padx=20, pady=10)

        for a in anfragen:
            karte = ctk.CTkFrame(liste)
            karte.pack(fill="x", pady=6)
            status = a["status"]
            farbe = {"angenommen": "green", "abgelehnt": "red"}.get(status, "gray50")
            ctk.CTkLabel(karte, text=f"{a['schueler_anzeige']}  -  {a['fach']}  ({a['datum']})",
                         font=("Arial", 14, "bold")).pack(anchor="w", padx=12, pady=(10, 2))
            if a.get("nachricht"):
                ctk.CTkLabel(karte, text=f"Nachricht: {a['nachricht']}", justify="left",
                             text_color="gray60").pack(anchor="w", padx=12)
            ctk.CTkLabel(karte, text="Status: ", text_color="gray60").pack(side="left", padx=12)
            ctk.CTkLabel(karte, text=status, text_color=farbe, font=("Arial", 13, "bold")).pack(side="left")

            if status == "offen":
                def annehmen(id=a["id"]):
                    erfolg, meldung = anfrage_bearbeiten(self.aktueller_benutzer, id, annehmen=True)
                    self._meldung(meldung, erfolg)
                    self.zu_anfragen_lehrkraft()

                def ablehnen(id=a["id"]):
                    erfolg, meldung = anfrage_bearbeiten(self.aktueller_benutzer, id, annehmen=False)
                    self._meldung(meldung, erfolg)
                    self.zu_anfragen_lehrkraft()

                ctk.CTkButton(karte, text="Ablehnen", width=110, fg_color="red",
                              command=ablehnen).pack(side="right", padx=(0, 12), pady=8)
                ctk.CTkButton(karte, text="Annehmen", width=110,
                              command=annehmen).pack(side="right", pady=8)
            else:
                ctk.CTkLabel(karte, text="bearbeitet", text_color="gray60").pack(side="right", padx=12)

        if not anfragen:
            ctk.CTkLabel(liste, text="Noch keine Anfragen eingegangen.", text_color="gray60").pack(pady=16)

    # ------------------------------------------------------------------
    # SCREEN 6: Zahlung (Lehrkraft-Registrierung)
    # ------------------------------------------------------------------

    def zu_zahlung(self):
        from gui.logik.daten_logik import zahlung_starten, zahlung_abschliessen, zahlungsstatus_lehrkraft

        self._leeren()
        self._kopf("Gebuehren bezahlen", "Registrierung 10 Euro (einmalig) - Jahresbeitrag 10 Euro")

        zahlungsstatus = zahlungsstatus_lehrkraft(self.aktueller_benutzer)

        karte = ctk.CTkFrame(self.seite)
        karte.pack(padx=20, pady=10, fill="x")

        if zahlung_starten(self.aktueller_benutzer) and zahlungsstatus.get("aktuell"):
            ctk.CTkLabel(karte, text="Alles bezahlt - dein Profil ist aktiv.",
                         font=("Arial", 15, "bold"), text_color="green").pack(padx=16, pady=8)
            ctk.CTkLabel(karte, text=f"Zahlung gueltig bis: {zahlungsstatus.get('ablaufdatum', '-')}",
                         text_color="gray60").pack(padx=16, pady=(0, 8))
            ctk.CTkLabel(karte, text="Jahr nach dem letzten Zahlungseingang wird dein Profil\n"
                                     "automatisch deaktiviert - dann hier 10 Euro Jahresbeitrag zahlen.",
                         text_color="gray60", justify="left").pack(padx=16, pady=(0, 14))
            ctk.CTkButton(karte, text="10 Euro Jahresbeitrag im Voraus zahlen",
                         command=bezahlen).pack(padx=16, pady=(0, 14), fill="x")
        elif zahlungsstatus.get("bezahlt") and not zahlungsstatus.get("aktuell"):
            ctk.CTkLabel(karte, text="Jahresbeitrag faellig - Profil deaktiviert!",
                         font=("Arial", 15, "bold"), text_color="red").pack(padx=16, pady=(14, 6), anchor="w")
            ctk.CTkLabel(karte, text="Deine letzte Zahlung ist laenger als ein Jahr her.\n"
                                     "Zahle 10 Euro, um wieder auffindbar zu sein.",
                         justify="left").pack(padx=16, pady=(0, 14), anchor="w")
            ctk.CTkButton(karte, text="10 Euro Jahresbeitrag jetzt bezahlen",
                         command=bezahlen).pack(padx=16, pady=(0, 14), fill="x")
        else:
            ctk.CTkLabel(karte, text="Bezahle die Registrierungsgebuehr von 10 Euro,\n"
                                     "damit Schueler dich finden koennen.",
                         justify="left").pack(padx=16, pady=(14, 6), anchor="w")

            def bezahlen():
                erfolg, nachricht = zahlung_abschliessen(self.aktueller_benutzer)
                self._meldung(nachricht, erfolg)
                self.zu_zahlung()

            ctk.CTkButton(karte, text="Jetzt 10 Euro bezahlen", command=bezahlen).pack(padx=16, pady=(0, 14), fill="x")

    # ------------------------------------------------------------------
    # SCREEN 7: Konto mit Profilbearbeitung
    # ------------------------------------------------------------------

    def zu_konto(self):
        nutzer = daten_holen(self.aktueller_benutzer)
        rolle = nutzer.get("rolle", "")

        self._leeren()
        self._kopf("Mein Konto", "Persoenliche Daten ansehen und anpassen")

        form = ctk.CTkScrollableFrame(self.seite)
        form.pack(fill="both", expand=True, padx=20, pady=10)

        person = nutzer.get("person", {})
        adresse = person.get("adresse", {})

        vorname_feld = self._eingabe(form, "Vorname", person.get("vorname", ""))
        nachname_feld = self._eingabe(form, "Nachname", person.get("name", ""))
        geb_feld = self._eingabe(form, "Geburtsdatum (JJJJ-MM-TT)", person.get("geburtsdatum", ""))

        geschlecht_var = ctk.StringVar(value=person.get("geschlecht") or "m")
        zeile = ctk.CTkFrame(form, fg_color="transparent")
        zeile.pack(fill="x")
        ctk.CTkLabel(zeile, text="Geschlecht", anchor="w").pack(fill="x", pady=(8, 0))
        ctk.CTkOptionMenu(zeile, values=["m", "w", "d"], variable=geschlecht_var).pack(fill="x", pady=2)

        zeile2 = ctk.CTkFrame(form, fg_color="transparent")
        zeile2.pack(fill="x")
        strasse_feld = self._eingabe(zeile2, "Strasse", adresse.get("strasse", ""))
        hausnr_feld = self._eingabe(zeile2, "Nr.", adresse.get("hausnummer", ""))
        zeile3 = ctk.CTkFrame(form, fg_color="transparent")
        zeile3.pack(fill="x")
        plz_feld = self._eingabe(zeile3, "PLZ", adresse.get("plz", ""))
        ort_feld = self._eingabe(zeile3, "Ort", adresse.get("ort", ""))

        zeile4 = ctk.CTkFrame(form, fg_color="transparent")
        zeile4.pack(fill="x")
        tel_feld = self._eingabe(zeile4, "Telefonnummer", person.get("telefonnummer", ""))
        mail_feld = self._eingabe(zeile4, "E-Mail", person.get("email", ""))

        # --- Schueler: Suchprofil bearbeiten ---
        if rolle == "schueler":
            sp = nutzer.get("suchprofil", {})
            ctk.CTkLabel(form, text="Mein Suchprofil", font=("Arial", 15, "bold")).pack(anchor="w", pady=(14, 0))
            klasse_feld = self._eingabe(form, "Klassenstufe", sp.get("klassenstufe", ""))
            schultyp_menu = ctk.CTkOptionMenu(form, values=SCHULTYPEN + ["egal"])
            schultyp_menu.set(sp.get("schultyp") or "egal")
            ctk.CTkLabel(form, text="Schultyp", anchor="w").pack(fill="x", pady=(8, 0))
            schultyp_menu.pack(fill="x", pady=2)
            schulname_feld = self._eingabe(form, "Schulname", sp.get("schulname", ""))

            ctk.CTkLabel(form, text="Faecher (Mehrfachauswahl mit Strg)", anchor="w").pack(fill="x", pady=(8, 0))
            faecher_box = ctk.CTkScrollableFrame(form, height=110)
            faecher_box.pack(fill="x", pady=2)
            fach_variablen = []
            for fach in FAECHER:
                var = ctk.BooleanVar(value=fach in sp.get("faecher", []))
                ctk.CTkCheckBox(faecher_box, text=fach, variable=var).grid(
                    column=(len(fach_variablen) % 4), row=(len(fach_variablen) // 4), padx=6, pady=2, sticky="w")
                fach_variablen.append(var)

            zeile5 = ctk.CTkFrame(form, fg_color="transparent")
            zeile5.pack(fill="x")
            preis_von_feld = self._eingabe(zeile5, "Preis von (Euro/h)", sp.get("preisVon", 0))
            preis_bis_feld = self._eingabe(zeile5, "Preis bis (Euro/h)", sp.get("preisBis", 0))

            zeile6 = ctk.CTkFrame(form, fg_color="transparent")
            zeile6.pack(fill="x")
            umkreis_feld = self._eingabe(zeile6, "Umkreis in km (0 = egal)", sp.get("umkreisKm", 0))
            such_plz_feld = self._eingabe(zeile6, "PLZ fuer Umkreissuche", sp.get("plz", ""))

        # --- Lehrkraft: Angebotsprofile bearbeiten ---
        else:
            ctk.CTkLabel(form, text="Meine Angebotsprofile", font=("Arial", 15, "bold")).pack(anchor="w", pady=(14, 0))
            profil_felder = []
            for index, angebot in enumerate(nutzer.get("angebotsprofile", [])):
                box = ctk.CTkFrame(form)
                box.pack(fill="x", pady=4)
                fach_menu = ctk.CTkOptionMenu(box, values=FAECHER)
                fach_menu.set(angebot.get("fach") or FAECHER[0])
                ctk.CTkLabel(box, text=f"Fach (Angebot {index + 1})", anchor="w").pack(fill="x", pady=(8, 0))
                fach_menu.pack(fill="x", pady=2)
                klassen_feld = self._eingabe(box, "Klassenstufen (mit Komma)", ", ".join(map(str, angebot.get("klassenstufe", []))))
                schultyp_profil_menu = ctk.CTkOptionMenu(box, values=SCHULTYPEN + ["egal"])
                schultyp_profil_menu.set(angebot.get("schultyp") or "egal")
                ctk.CTkLabel(box, text="Schultyp", anchor="w").pack(fill="x", pady=(8, 0))
                schultyp_profil_menu.pack(fill="x", pady=2)
                zeile_h = ctk.CTkFrame(box, fg_color="transparent")
                zeile_h.pack(fill="x")
                von_feld = self._eingabe(zeile_h, "Honorar von (Euro/h)", angebot.get("honorarVon", 0))
                bis_feld = self._eingabe(zeile_h, "Honorar bis (Euro/h)", angebot.get("honorarBis", 0))
                profil_felder.append((fach_menu, klassen_feld, schultyp_profil_menu, von_feld, bis_feld))

        # --- Passwort aendern ---
        ctk.CTkLabel(form, text="Passwort aendern", font=("Arial", 15, "bold")).pack(anchor="w", pady=(14, 0))
        pw_feld = ctk.CTkEntry(form, show="*", placeholder_text="Neues Passwort (leer = nicht aendern)")
        pw_feld.pack(fill="x", pady=2)

        def speichern():
            daten = {
                "name": nachname_feld.get().strip(),
                "vorname": vorname_feld.get().strip(),
                "geburtsdatum": geb_feld.get().strip(),
                "geschlecht": geschlecht_var.get(),
                "strasse": strasse_feld.get().strip(),
                "hausnummer": hausnr_feld.get().strip(),
                "plz": plz_feld.get().strip(),
                "ort": ort_feld.get().strip(),
                "telefonnummer": tel_feld.get().strip(),
                "email": mail_feld.get().strip(),
                "benachrichtigungsart": "E-Mail"
            }
            if rolle == "schueler":
                daten.update({
                    "klassenstufe": klasse_feld.get().strip(),
                    "schultyp": schultyp_menu.get(),
                    "schulname": schulname_feld.get().strip(),
                    "faecher": [fach for fach, var in zip(FAECHER, fach_variablen) if var.get()],
                    "preisVon": preis_von_feld.get().strip(),
                    "preisBis": preis_bis_feld.get().strip(),
                    "umkreisKm": umkreis_feld.get().strip(),
                    "suchplz": such_plz_feld.get().strip()
                })
            else:
                index = 0
                for fach_menu, klassen_feld, schultyp_menu, von_feld, bis_feld in profil_felder:
                    daten[f"fach_{index}"] = fach_menu.get()
                    daten[f"klassenstufe_{index}"] = klassen_feld.get().strip()
                    daten[f"schultyp_{index}"] = schultyp_menu.get()
                    daten[f"honorarVon_{index}"] = von_feld.get().strip()
                    daten[f"honorarBis_{index}"] = bis_feld.get().strip()
                    index += 1

            erfolg, meldung = profil_aktualisieren(self.aktueller_benutzer, _Form(daten))

            neues_pw = pw_feld.get()
            if neues_pw:
                passwort_aendern(self.aktueller_benutzer, neues_pw)

            self._meldung(meldung if erfolg else meldung, erfolg)

        ctk.CTkButton(form, text="Profil speichern", command=speichern).pack(pady=16, fill="x")
        ctk.CTkButton(self.seite, text="Zurueck zum Dashboard", width=180,
                      fg_color="gray40", command=self.zu_dashboard).pack(pady=(0, 14))


class _Form:
    """
    Kleiner Helfer, der ein Dictionary wie ein Flask-Formular-Objekt
    bereitstellt (get und getlist), damit die Logik-Funktionen der
    Web-Version direkt weiterverwendet werden koennen.
    """

    def __init__(self, daten):
        self._daten = daten

    def get(self, schluessel, standard=""):
        wert = self._daten.get(schluessel, standard)
        if isinstance(wert, list):
            return wert[0] if wert else standard
        return wert

    def getlist(self, schluessel):
        wert = self._daten.get(schluessel, [])
        if isinstance(wert, list):
            return wert
        return [wert] if wert else []


if __name__ == "__main__":
    app = Hauptfenster()
    app.mainloop()
