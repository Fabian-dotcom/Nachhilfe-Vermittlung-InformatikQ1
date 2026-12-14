"""
Dateiname: main_tk.py
Autor: Anton Kruppa
Version: 1.0

Startet die Desktop-GUI von SORGENLOS mit CustomTkinter.
"""

import os
import sys

# Projektordner zum Python-Suchpfad hinzufügen
PROJEKT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJEKT_ROOT not in sys.path:
    sys.path.insert(0, PROJEKT_ROOT)

from gui_tk.hauptfenster import Hauptfenster

# Desktop-GUI starten
if __name__ == "__main__":
    fenster = Hauptfenster()
    fenster.mainloop()
