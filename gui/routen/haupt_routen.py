"""
Dateiname: haupt_routen.py
Autor: Fabian Bormeister
Version: 2.0

Verwaltet alle Bildschirme (Screens) und verbindet die
HTML-Oberflaeche mit der Logik-Schicht.
"""

from flask import Blueprint, render_template, request, redirect, session

from gui.logik.daten_logik import (
    registrieren,
    anmelden,
    holeProfil,
    holeRolle,
    sucheStarten,
    vermittlungBezahlen,
    holeErgebnisliste,
    registrierungBezahlen,
    istLehrkraftAktiv,
    angebotHinzufuegen
)

haupt_bp = Blueprint("haupt", __name__)


@haupt_bp.route("/")
def startseite():
    """Screen 1: Startseite. Eingeloggte Nutzer kommen zum Dashboard."""

    if "benutzername" in session:
        return redirect("/dashboard")
    return render_template("index.html")


@haupt_bp.route("/registrierung", methods=["GET", "POST"])
def registrierung():
    """Screen 2B: Registrierung mit Rollenauswahl."""

    if request.method == "POST":
        erfolg, nachricht = registrieren(request.form)

        if erfolg:
            return render_template("login.html", success=nachricht)
        return render_template(
            "registrierung.html", error=nachricht, form=request.form)

    return render_template("registrierung.html")


@haupt_bp.route("/login", methods=["GET", "POST"])
def login():
    """Screen 2A: Anmeldung."""

    if request.method == "POST":
        benutzername = (request.form.get("benutzername") or "").strip()

        if anmelden(benutzername, request.form.get("passwort") or ""):
            session["benutzername"] = benutzername
            return redirect("/dashboard")

        return render_template(
            "login.html", error="Benutzername oder Passwort falsch.")

    return render_template("login.html")


@haupt_bp.route("/dashboard")
def dashboard():
    """Screen 3: Hauptmenue mit rollenspezifischen Funktionen."""

    if "benutzername" not in session:
        return redirect("/login")

    benutzername = session["benutzername"]
    profil = holeProfil(benutzername)
    rolle = holeRolle(benutzername)

    kontext = {
        "benutzername": benutzername,
        "profil": profil,
        "rolle": rolle,
        "suchmeldung": session.pop("suchmeldung", None),
        "sucherfolg": session.pop("sucherfolg", False)
    }

    if rolle == "lehrkraft":
        kontext["aktiv"] = istLehrkraftAktiv(benutzername)

    return render_template("dashboard.html", **kontext)


@haupt_bp.route("/suche", methods=["POST"])
def suche():
    """Aktion: Zuordnungsfunktion starten (nur Schueler)."""

    if "benutzername" not in session:
        return redirect("/login")

    erfolg, anzahl, nachricht = sucheStarten(session["benutzername"])
    session["suchmeldung"] = nachricht
    session["sucherfolg"] = erfolg
    return redirect("/dashboard")


@haupt_bp.route("/zahlung-vermittlung", methods=["POST"])
def zahlungVermittlung():
    """Aktion: Vermittlungsgebuehr (10 EUR) bezahlen."""

    if "benutzername" not in session:
        return redirect("/login")

    erfolg, nachricht = vermittlungBezahlen(session["benutzername"])
    if erfolg:
        session["erfolgsmeldung"] = nachricht
    else:
        session["fehlermeldung"] = nachricht
    return redirect("/dashboard")


@haupt_bp.route("/zahlung-registrierung", methods=["POST"])
def zahlungRegistrierung():
    """Aktion: Registrierungsgebuehr (10 EUR) als Lehrkraft bezahlen."""

    if "benutzername" not in session:
        return redirect("/login")

    erfolg, nachricht = registrierungBezahlen(session["benutzername"])
    if erfolg:
        session["erfolgsmeldung"] = nachricht
    else:
        session["fehlermeldung"] = nachricht
    return redirect("/dashboard")


@haupt_bp.route("/ergebnisliste")
def ergebnisliste():
    """Screen 4: Liste der potenziellen Lehrkraefte (nach Zahlung)."""

    if "benutzername" not in session:
        return redirect("/login")

    if holeRolle(session["benutzername"]) != "schueler":
        return redirect("/dashboard")

    liste = holeErgebnisliste(session["benutzername"])
    return render_template("ergebnisliste.html",
                           liste=liste,
                           benutzername=session["benutzername"])


@haupt_bp.route("/angebot-hinzufuegen", methods=["POST"])
def neuesAngebot():
    """Aktion: Weiteres Angebotsprofil als Lehrkraft anlegen."""

    if "benutzername" not in session:
        return redirect("/login")

    erfolg, nachricht = angebotHinzufuegen(session["benutzername"], request.form)
    if erfolg:
        session["erfolgsmeldung"] = nachricht
    else:
        session["fehlermeldung"] = nachricht
    return redirect("/dashboard")


@haupt_bp.route("/logout")
def logout():
    """Screen 5: Abmeldung."""

    session.pop("benutzername", None)
    return redirect("/")


# Meldungen aus der Session an die Templates weitergeben
@haupt_bp.app_context_processor
def meldungen():
    meldung = {}
    if "erfolgsmeldung" in session:
        meldung["success"] = session.pop("erfolgsmeldung")
    if "fehlermeldung" in session:
        meldung["error"] = session.pop("fehlermeldung")
    return meldung
