import json

def lade_und_filter_lehrer(dateipfad="benutzer.json"):
    try:
        # 1. JSON-Datei öffnen und einlesen
        with open(dateipfad, "r", encoding="utf-8") as datei:
            alle_benutzer = json.load(datei)
            
        # Zur Sicherheit prüfen, ob es eine Liste ist
        if not isinstance(alle_benutzer, list):
            print("Die JSON-Datei enthält keine Liste von Nutzern.")
            return []

        # 2. Nach dem Status "Lehrer" filtern (Groß-/Kleinschreibung beachten)
        # Wenn der Status bei euch z.B. "Lehrer" oder "tutor" heißt, hier anpassen:
        lehrer_liste = [
            benutzer for benutzer in alle_benutzer 
            if benutzer.get("status") in ["Lehrer", "Tutor"]
        ]

        return lehrer_liste

    except FileNotFoundError:
        print(f"Die Datei '{dateipfad}' wurde nicht gefunden.")
        return []

# --- Beispiel für die Anwendung / Iteration ---
if __name__ == "__main__":
    lehrer_liste = lade_und_filter_lehrer()

    print(f"Gefundene Lehrer: {len(lehrer_liste)}")
    
    # 3. Durch die gefilterten Lehrer iterieren
    for lehrer in lehrer_liste:
        vorname = lehrer.get("person", {}).get("vorname", "Unbekannt")
        nachname = lehrer.get("person", {}).get("name", "Unbekannt")
        
        print(f"\nLehrer: {vorname} {nachname}")
        
        # Optional: Durch die Angebotsprofile des jeweiligen Lehrers iterieren
        print("Angebotsprofile:")
        for profil in lehrer.get("angebotsprofile", []):
            fach = profil.get("fach")
            honorar_von = profil.get("honorarVon")
            honorar_bis = profil.get("honorarBis")
            print(f" - Fach: {fach} ({honorar_von}-{honorar_bis} €/h)")