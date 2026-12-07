"""
Dateiname: haupt_routen.py
Verwaltet alle Screens (1 bis 4) und verbindet die HTML-Oberfläche mit der Logik.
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
    zahlung_abschliessen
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
    if request.method == "POST":
        # Funktion von Person A aufrufen (prueft Rolle & Namen, hasht Passwort
        # & speichert Person + Profil in der users.json)
        erfolg, nachricht = benutzer_registrieren(request.form)

        if erfolg:
            # Weiterleitung zu Screen 2A (Login) mit grüner Erfolgsmeldung
            return render_template("login.html", success=nachricht)
        else:
            # Bleibt auf Screen 2B mit roter Fehlermeldung (z. B. "Name vergeben")
            return render_template("registrierung.html", error=nachricht, form=request.form)

    return render_template("registrierung.html")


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


# --- SCREEN 5: Suche — passende Lehrkräfte für den Schüler ---
@haupt_bp.route("/suche")
def suche():
    """Zeigt alle Lehrkräfte an, die zum Suchprofil des Schülers passen."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]
    treffer = suche_lehrkraefte(benutzername)
    return render_template(
        "suche.html",
        username=benutzername,
        treffer=treffer,
        anzahl=len(treffer)
    )


# --- SCREEN 6: Bezahlvorgang der Registrierung (Lehrkraft) ---
@haupt_bp.route("/zahlung", methods=["GET", "POST"])
def zahlung():
    """Simuliert den Bezahlvorgang der Registrierungsgebühr."""
    if "aktueller_benutzer" not in session:
        return redirect("/login")
    benutzername = session["aktueller_benutzer"]

    if request.method == "POST":
        erfolg, nachricht = zahlung_abschliessen(benutzername)
        return render_template("zahlung.html", username=benutzername,
                               erfolg=erfolg, nachricht=nachricht, bezahlt=erfolg)

    bezahlt = zahlung_starten(benutzername)
    return render_template("zahlung.html", username=benutzername,
                           bezahlt=bezahlt)


# --- SCREEN 4: Logout / Rückkehr ---
@haupt_bp.route("/logout")
def abmelden():
    # Nutzer aus der aktiven Sitzung löschen (JSON-Daten bleiben im Speicher!)
    session.pop("aktueller_benutzer", None)
    return redirect("/")