"""
Dateiname: main_tk.py
Autor: Anton Kruppa
Version: 1.0

Startet die Desktop-Gui von SORGENLOS (CustomTkinter).
"""

import os
import sys

PROJEKT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJEKT_ROOT not in sys.path:
    sys.path.insert(0, PROJEKT_ROOT)

from gui_tk.hauptfenster import Hauptfenster

if __name__ == "__main__":
    fenster = Hauptfenster()
    fenster.mainloop()
