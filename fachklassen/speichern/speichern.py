
from flask import Flask, render_template, request, redirect, url_for, flash
import json
import os
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.secret_key = "sorgenlos_geheim"

DATEI = "benutzer.json"



def datenLaden():

    if os.path.exists(DATEI):

        with open(DATEI, "r", encoding="utf-8") as datei:
            return json.load(datei)

    return {
        "schueler": [],
        "lehrer": []
    }




def datenSpeichern(daten):

    with open(DATEI, "w", encoding="utf-8") as datei:

        json.dump(
            daten,
            datei,
            indent=4,
            ensure_ascii=False
        )




def neueID(daten):

    nummer = len(daten["schueler"]) + 1

    return str(nummer).zfill(3)



@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        daten = datenLaden()

        # Eingaben aus HTML lesen

        benutzername = request.form.get("username", "").strip()
        passwort = request.form.get("password", "")

        name = request.form.get("nachname", "").strip()
        vorname = request.form.get("vorname", "").strip()
        geburtsdatum = request.form.get("geburtsdatum", "")
        geschlecht = request.form.get("geschlecht", "")

        strasse = request.form.get("strasse", "")
        hausnummer = request.form.get("hausnummer", "")
        plz = request.form.get("plz", "")
        ort = request.form.get("ort", "")

        telefonnummer = request.form.get("telefon", "")
        email = request.form.get("email", "")

        benachrichtigungsart = request.form.get(
            "benachrichtigung", ""
        )

        klassenstufe = request.form.get("klassenstufe", "")
        schultyp = request.form.get("schultyp", "")
        schulname = request.form.get("schulname", "")

        faecher = request.form.get("faecher", "")

        preisVon = request.form.get("preis_von", "")
        preisBis = request.form.get("preis_bis", "")

        # Pflichtfelder prüfen

        if not benutzername or not passwort:
            flash("Benutzername und Passwort erforderlich!")
            return redirect(url_for("register"))

        if not name or not vorname:
            flash("Name und Vorname erforderlich!")
            return redirect(url_for("register"))

        # Benutzername prüfen

        for schueler in daten["schueler"]:

            if schueler.get("benutzername") == benutzername:
                flash("Benutzername bereits vergeben!")
                return redirect(url_for("register"))

        # Zahlen überprüfen

        try:
            klassenstufe = int(klassenstufe)
            preisVon = float(preisVon)
            preisBis = float(preisBis)

            if preisVon < 0 or preisBis < preisVon:
                raise ValueError

        except ValueError:
            flash("Bitte Klassenstufe und Preise überprüfen!")
            return redirect(url_for("register"))

        # Fächer in Liste umwandeln

        faecherListe = [
            fach.strip()
            for fach in faecher.split(",")
            if fach.strip()
        ]

        # Schülerobjekt erstellen

        schueler = {

            "id": neueID(daten),

            "benutzername": benutzername,

            "passwort": generate_password_hash(passwort),

            "person": {

                "name": name,
                "vorname": vorname,
                "geburtsdatum": geburtsdatum,
                "geschlecht": geschlecht,

                "adresse": {

                    "strasse": strasse,
                    "hausnummer": hausnummer,
                    "plz": plz,
                    "ort": ort
                },

                "telefonnummer": telefonnummer,
                "email": email
            },

            "benachrichtigungsart": benachrichtigungsart,

            "suchprofil": {

                "klassenstufe": klassenstufe,
                "schultyp": schultyp,
                "schulname": schulname,
                "faecher": faecherListe,
                "preisVon": preisVon,
                "preisBis": preisBis
            }
        }

        # In JSON übernehmen

        daten["schueler"].append(schueler)

        datenSpeichern(daten)

        flash("Registrierung erfolgreich!")

        return redirect(url_for("register"))

    return render_template("register.html")



@app.route("/")
def startseite():

    return "Willkommen bei SORGENLOS!"



if __name__ == "__main__":

    datenSpeichern(datenLaden())

    app.run(debug=True)
