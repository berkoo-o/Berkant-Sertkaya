# Fassade mit allen Fächern (siehe film.py); die Importe stehen hier, damit kit/blender_pc.mjs Änderungen an den Miniaturen erkennt
from film import wand
import os
try: import m01_januar, m01b_berlin, m02_februar, m02b_zapfsaeule, m03_maerz, m04_april, m05_mai, m06_juni, m07_juli, m07b_kerzen, m08_august, m09_september, m10_oktober, m10b_laden, m11_november, m12_dezember
except ImportError as e: print("fehlt noch:", e)
def build(w, h, spp): return wand(w, h, spp, os.environ['NUR'].split(',') if os.environ.get('NUR') else None)
