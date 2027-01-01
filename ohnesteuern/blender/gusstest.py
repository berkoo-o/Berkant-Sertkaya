"""vergleicht Bild und Rechenzeit mit und ohne guss.py:  GUSS=0|1 python gusstest.py <ordner> <bild> …"""
import sys, os, time; from zeig import Sperre
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); platz = Sperre('platz', 3).__enter__(); import film
    with Sperre('bau', 2): pose, zeit = film.aufbau(405, 10)
    from stadt import render
    for f in map(int, sys.argv[2:]):
        t = time.time(); pose(f / 50); a = time.time() - t
        with Sperre('gpu'): b = render(f'{out}/g{os.environ.get("GUSS", "1")}_{f:04d}.png')
        print('BILD', f, round(a, 2), '+', round(b, 2), flush=True)
