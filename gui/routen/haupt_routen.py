"""
Dateiname: haupt_routen.py
Autor: Anton Kruppa, Fabian Bormeister (Anfragen, Chat, Zahlung)
Version: 1.0

Verwaltet alle Screens (1 bis 8) und verbindet die HTML-Oberfläche mit der Logik.
"""

from flask import Blueprint, render_template, request, redirect, session

# Hier binden wir die Logik-Funktionen von Person A ein
from gui.logik.daten_logik import (
    benutzer_anmelden,
    benutzer_registrieren,
    daten_holen,
    aufgabe_hinzufuegen,
    aufgabe_loeschen,
    passwort_aendern,
    suche_lehrkraefte,
    zahlung_starten,
    zahlung_abschliessen,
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
    chat_verlauf,
    zahlungsstatus_lehrkraft,
    suche_lehrkraefte_nach_fach,
    alle_aktive_lehrkraefte
)

# Blueprint erstellen (muss in app.py importiert und registriert werden!)
haupt_bp = Blueprint("haupt", __name__)


# --- SCREEN 1: Startmenü (Willkommens-Screen) ---
@haupt_bp.route("/")
def startseite():
    # Falls jemand schon eingeloggt ist, direkt ins Dashboard leiten
    if "aktueller_benutzer" in session:
        return redirect("/dashboard")
    return render_template("index.html")


# --- Kontext: Suche- und Zahlungslinks im Dashboard (separater Handler) ---


# --- SCREEN 2B: Registrierungs-Screen ---
@haupt_bp.route("/register", methods=["GET", "POST"])
def registrieren():
    faecher_liste = alle_faecher()
    if request.method == "POST":
        # Funktion von Person A aufrufen (prueft Rolle & Namen, hasht Passwort
        # & speichert Person + Profil in der users.json)
        erfolg, nachricht = benutzer_registrieren(request.form)

        if erfolg:
            # Weiterleitung zu Screen 2A (Login) mit grüner Erfolgsmeldung
            return render_template("login.html", success=nachricht)
        else:
            # Bleibt auf Screen 2B mit roter Fehlermeldung (z. B. "Name vergeben")
            return render_template("registrierung.html", error=nachricht, form=request.form, faecher_liste=faecher_liste)

    return render_template("registrierung.html", faecher_liste=faecher_liste)


# --- SCREEN 2A: Login-Screen ---
@haupt_bp.route("/login", methods=["GET", "POST"])
def anmelden():
    if request.method == "POST":
        benutzername = request.form.get("username")
        passwort = request.form.get("password")

        # Funktion von Person A aufrufen (vergleicht Passwort-Hash im Arbeitsspeicher)
        if benutzer_anmelden(benutzername, passwort):
            # Aktiven Nutzer in der Sitzung speichern
            session["aktueller_benutzer"] = benutzername
            return redirect("/dashboard")
        else:
            # Bleibt auf Screen 2A mit Fehlermeldung
            return render_template("login.html", error="Falscher Name oder Passwort!")

    return render_template("login.html")


# --- SCREEN 3: Hauptmenü / Dashboard ---
@haupt_bp.route("/dashboard")
def dashboard():
    # Sicherheits-Check: Ist überhaupt jemand eingeloggt?
    if "aktueller_benutzer" not in session:
        return redirect("/login")

    benutzername = session["aktueller_benutzer"]
    nutzer_daten = daten_holen(benutzername)

    return render_template(
        "dashboard.html",
        username=benutzername,
        rolle=nutzer_daten.get("rolle", ""),
        profil=nutzer_daten,
        aufgaben=nutzer_daten.get("aufgaben", [])
    )


# Aktion im Dashboard: Neue Nachhilfe-Anfrage speichern
@haupt_bp.route("/add_task", methods=["POST"])
def neue_aufgabe():
    if "aktueller_benutzer" in session:
        fach = request.form.get("fach")
        if fach:
            aufgabe_hinzufuegen(session["aktueller_benutzer"], fach)
    return redirect("/dashboard")


# Aktion im Dashboard: Nachhilfe-Anfrage löschen
@haupt_bp.route("/delete_task/<int:index>")
def loesche_aufgabe(index):
    if "aktueller_benutzer" in session:
        aufgabe_loeschen(session["aktueller_benutzer"], index)
    return redirect("/dashboard")


# Aktion im Dashboard: Passwort ändern
@haupt_bp.route("/change_password", methods=["POST"])
def neues_passwort():
    if "aktueller_benutzer" in session:
        neues_pw = request.form.get("new_password")
        benutzername = session["aktueller_benutzer"]
        
        passwort_aendern(benutzername, neues_pw)
        nutzer_daten = daten_holen(benutzername)
        
        return render_template(
            "dashboard.html",
            username=benutzername,
            rolle=nutzer_daten.get("rolle", ""),
            profil=nutzer_daten,
            aufgaben=nutzer_daten.get("aufgaben", []),
            success="Passwort erfolgreich geändert!"
        )
    return redirect("/login")


# --- SCREEN 5: Fächerübersicht — wie viele Lehrkräfte pro Fach ---
@haupt_bp.route("/faecher", methods=["GET", "POST"])
def faecher_uebersicht():
    """
    Zeigt alle Fächer und wie viele Lehrkräfte sie anbieten.
    Schüler können hier per Abhaken Fächer in ihr Suchprofil aufnehmen.
    """
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    nutzer = daten_holen(benutzername)
    ist_schueler = nutzer.get("rolle") == "schueler"

    meldung = None
    erfolg = None
    if request.method == "POST" and ist_schueler:
        ausgewaehlt = request.form.getlist("faecher")
        erfolg, meldung = suchprofil_faecher_aktualisieren(benutzername, ausgewaehlt)
        nutzer = daten_holen(benutzername)

    anzahl = faecher_mit_anzahl()
    meine_faecher = nutzer.get("suchprofil", {}).get("faecher", []) if ist_schueler else []
    return render_template(
        "faecher.html",
        username=benutzername,
        faecher=anzahl,
        ist_schueler=ist_schueler,
        meine_faecher=meine_faecher,
        meldung=meldung,
        erfolg=erfolg
    )


# --- SCREEN 5a: Suche — passende Lehrkräfte für ein Fach ---
@haupt_bp.route("/suche")
def suche():
    """Zeigt passende Lehrkräfte; mit ?fach=... nur zu genau diesem Fach."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    nutzer = daten_holen(benutzername)

    fach_filter = (request.args.get("fach") or "").strip()
    modus = request.args.get("modus") or ""  # "profil" = zum Suchprofil passend

    if fach_filter:
        treffer = suche_lehrkraefte_nach_fach(fach_filter)
    elif modus == "profil":
        treffer = suche_lehrkraefte(benutzername)
    else:
        # Standard: alle aktiven Lehrkraefte aller Fächer
        treffer = alle_aktive_lehrkraefte()

    bezahlt = nutzer.get("kontoBezahlt", False)

    umkreis = nutzer.get("suchprofil", {}).get("umkreisKm", 0)
    umkreis_text = f" (Umkreis: {umkreis} km)" if umkreis else ""
    if fach_filter:
        titel_text = f"Lehrkräfte im Fach {fach_filter}"
    elif modus == "profil":
        titel_text = "Passende Lehrkräfte zu deinem Suchprofil"
    else:
        titel_text = "Alle Lehrkräfte"
    hinweis_zahlung = None
    if not bezahlt and treffer:
        hinweis_zahlung = ("Die Vermittlung kostet 10 Euro. Nach deiner Zahlung wird dir "
                           "die Liste potenzieller Lehrkräfte entsprechend deiner "
                           "Benachrichtigungsart zugestellt.")
    return render_template(
        "suche.html",
        username=benutzername,
        treffer=treffer,
        anzahl=len(treffer),
        konto_bezahlt=bezahlt,
        umkreis_text=umkreis_text,
        titel_text=titel_text,
        fach_filter=fach_filter,
        modus=modus,
        faecher_liste=alle_faecher(),
        hinweis_zahlung=hinweis_zahlung
    )


# --- SCREEN 5b: Anfrage an eine Lehrkraft senden ---
@haupt_bp.route("/anfrage/<lehrkraftname>", methods=["POST"])
def anfrage_senden_route(lehrkraftname):
    """Schüler sendet eine Anfrage an die gewählte Lehrkraft."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    if daten_holen(benutzername).get("rolle") != "schueler":
        return redirect("/dashboard")

    fach = request.form.get("fach") or ""
    nachricht = request.form.get("nachricht") or ""
    erfolg, meldung = anfrage_senden(benutzername, lehrkraftname, fach, nachricht)

    treffer = suche_lehrkraefte(benutzername)
    bezahlt = daten_holen(benutzername).get("kontoBezahlt", False)
    return render_template(
        "suche.html",
        username=benutzername,
        treffer=treffer,
        anzahl=len(treffer),
        konto_bezahlt=bezahlt,
        erfolg=erfolg,
        meldung=meldung
    )


# --- SCREEN 5c: Kontaktdaten einer Lehrkraft einsehen ---
@haupt_bp.route("/kontakt/<lehrkraftname>")
def kontakt_route(lehrkraftname):
    """Zeigt Kontaktdaten der Lehrkraft, wenn Anfrage angenommen + bezahlt."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]

    lehrkraft = daten_holen(lehrkraftname)
    erlaubt = kontakt_daten_sichtbar(benutzername, lehrkraftname)
    return render_template(
        "kontakt.html",
        username=benutzername,
        lehrkraft=lehrkraft,
        lehrkraftname=lehrkraftname,
        erlaubt=erlaubt
    )


# --- SCREEN 5d: Schüler bezahlt Vermittlungsgebühr (Kontaktfreischaltung) ---
@haupt_bp.route("/konto_bezahlen", methods=["POST"])
def konto_bezahlen_route():
    """Simulierter Bezahlvorgang für den Schüler (Vermittlungsgebühr)."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    erfolg, meldung = schueler_konto_bezahlen(benutzername)

    anfragen = anfragen_des_schuelers(benutzername)
    return render_template(
        "anfragen_schueler.html",
        username=benutzername,
        anfragen=anfragen,
        profil_konto_bezahlt=erfolg or daten_holen(benutzername).get("kontoBezahlt", False),
        erfolg=erfolg,
        meldung=meldung
    )


# --- SCREEN 5e: Anfragenübersicht des Schülers ---
@haupt_bp.route("/meine_anfragen")
def meine_anfragen():
    """Zeigt dem Schüler den Stand aller seiner Anfragen."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    anfragen = anfragen_des_schuelers(benutzername)
    bezahlt = daten_holen(benutzername).get("kontoBezahlt", False)
    return render_template(
        "anfragen_schueler.html",
        username=benutzername,
        anfragen=anfragen,
        profil_konto_bezahlt=bezahlt
    )


# --- SCREEN 6a: Anfragenübersicht der Lehrkraft ---
@haupt_bp.route("/anfragen_lehrkraft")
def anfragen_lehrkraft_route():
    """Zeigt der Lehrkraft alle eingegangenen Anfragen."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    anfragen = anfragen_der_lehrkraft(benutzername)
    return render_template(
        "anfragen_lehrkraft.html",
        username=benutzername,
        anfragen=anfragen
    )


# --- SCREEN 6b: Anfrage annehmen/ablehnen ---
@haupt_bp.route("/anfrage_entscheidung/<anfrage_id>/<entscheidung>", methods=["POST"])
def anfrage_entscheidung(anfrage_id, entscheidung):
    """Lehrkraft nimmt Anfrage an oder lehnt sie ab."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    if daten_holen(benutzername).get("rolle") != "lehrkraft":
        return redirect("/dashboard")

    anfrage_bearbeiten(benutzername, anfrage_id, annehmen=(entscheidung == "annehmen"))
    anfragen = anfragen_der_lehrkraft(benutzername)
    return render_template(
        "anfragen_lehrkraft.html",
        username=benutzername,
        anfragen=anfragen
    )


# --- SCREEN 6: Bezahlvorgang der Gebühren (Lehrkraft) ---
@haupt_bp.route("/zahlung", methods=["GET", "POST"])
def zahlung():
    """Simuliert den Bezahlvorgang der Registrierungs-/Jahresgebühr."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]

    if daten_holen(benutzername).get("rolle") != "lehrkraft":
        return redirect("/dashboard")

    if request.method == "POST":
        erfolg, nachricht = zahlung_abschliessen(benutzername)
        return render_template("zahlung.html", username=benutzername,
                               erfolg=erfolg, nachricht=nachricht,
                               zahlungsstatus=zahlungsstatus_lehrkraft(benutzername))

    return render_template("zahlung.html", username=benutzername,
                           zahlungsstatus=zahlungsstatus_lehrkraft(benutzername))


# --- SCREEN 7: Konto (persönliche Daten) ---
@haupt_bp.route("/konto", methods=["GET", "POST"])
def konto():
    """Zeigt die persönlichen Daten und erlaubt die Profilbearbeitung."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    nutzer_daten = daten_holen(benutzername)

    meldung = None
    erfolg = None
    if request.method == "POST":
        erfolg, meldung = profil_aktualisieren(benutzername, request.form)
        nutzer_daten = daten_holen(benutzername)

    return render_template(
        "konto.html",
        username=benutzername,
        rolle=nutzer_daten.get("rolle", ""),
        profil=nutzer_daten,
        faecher_liste=alle_faecher(),
        meldung=meldung,
        erfolg=erfolg
    )


# --- SCREEN 8: Chat-Übersicht ---
@haupt_bp.route("/chat")
def chat_uebersicht():
    """Zeigt alle Chat-Partner (verbundene Nutzer)."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    partner = chat_partner(benutzername)
    return render_template(
        "chat.html",
        username=benutzername,
        partner=partner
    )


# --- SCREEN 8a: Chat mit einem Partner ---
@haupt_bp.route("/chat/<partnername>", methods=["GET", "POST"])
def chat_mit(partnername):
    """Zeigt den Verlauf und sendet neue Nachrichten."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]

    meldung = None
    erfolg = None
    if request.method == "POST":
        text = request.form.get("text") or ""
        erfolg, meldung = nachricht_senden(benutzername, partnername, text)

    verlauf = chat_verlauf(benutzername, partnername)
    partner = chat_partner(benutzername)
    return render_template(
        "chat.html",
        username=benutzername,
        partner=partner,
        aktiver_partner=partnername,
        verlauf=verlauf,
        erfolg=erfolg,
        meldung=meldung
    )


# --- SCREEN 4: Logout / Rückkehr ---
@haupt_bp.route("/logout")
def abmelden():
    # Nutzer aus der aktiven Sitzung löschen (JSON-Daten bleiben im Speicher!)
    session.pop("aktueller_benutzer", None)
    return redirect("/")