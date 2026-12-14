"""
Dateiname: app.py
Autor: Anton Kruppa
Version: 1.0

Startet die Flask-Anwendung SORGENLOS.
"""

import os
import sys

# Projektpfad hinzufügen, damit alle Module gefunden werden
PROJEKT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJEKT_ROOT not in sys.path:
    sys.path.insert(0, PROJEKT_ROOT)

from flask import Flask, render_template

from gui.routen.haupt_routen import haupt_bp


app = Flask(__name__)
app.secret_key = "sorgenlos-geheimer-schluessel"  # Für die Anmeldung und Sitzungen

# Routen der Anwendung registrieren
app.register_blueprint(haupt_bp)


# Fehlerseite anzeigen, wenn eine Seite nicht gefunden wird
@app.errorhandler(404)
def seiteNichtGefunden(fehler):
    return render_template("fehler.html"), 404


if __name__ == "__main__":
    # Flask-Anwendung starten
    app.run(debug=True)
