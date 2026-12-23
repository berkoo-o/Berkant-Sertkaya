# Legt laufend kleine Kopien (540 px, JPEG) der fertig gerenderten Bilder zum Abholen hin, damit die Prüfung schon während des Renderns laufen kann.
# miet_vorschau.py <pc-out/ordner> <ziel> [einmal]; liste.txt enthält je Bild Name und Zeitstempel (neu gerenderte Bilder bekommen einen neuen)
import glob, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
aus, ziel = sys.argv[1:3]; einmal = len(sys.argv) > 3; war = {}; os.makedirs(ziel, exist_ok=True)
def klein(q):
    z, t = q
    try: Image.open(z).convert('RGB').resize((540, 960), Image.LANCZOS).save(f'{ziel}/{os.path.basename(z)[:-4]}.jpg', quality=90); return z, t
    except Exception: return None      # wird gerade erst geschrieben, kommt beim nächsten Mal dran
while True:
    neu = []
    for z in glob.glob(aus + '/bilder_*/f*.png'):
        try: t = os.stat(z).st_mtime
        except OSError: continue
        if war.get(os.path.basename(z)) != t and time.time() - t > 2: neu.append((z, t))
    if neu:
        with ThreadPoolExecutor(2) as X:
            for r in X.map(klein, sorted(neu)[:200]):
                if r: war[os.path.basename(r[0])] = r[1]
        open(ziel + '/liste.tmp', 'w').write(''.join(f'{k[:-4]}.jpg {war[k]:.0f}\n' for k in sorted(war))); os.replace(ziel + '/liste.tmp', ziel + '/liste.txt')
    if einmal and not neu: break
    time.sleep(.5 if neu else 4)
