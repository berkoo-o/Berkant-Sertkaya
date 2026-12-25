#!/usr/bin/env python
"""Kleidungs-Vorlagen (Cycles, CPU).
python mock.py <shirt|stick|label> <maske.png> <stoff hex> <druck hex> <aus.png> [groesse]
python mock.py liste <auftraege.json>     Liste aus [szene, maske, stoff, druck, aus, (groesse)] oder {"szene","maske","stoff","druck","aus","groesse"}"""
import sys, os, json, time
D = os.path.dirname(os.path.abspath(__file__)); KZ = '/tmp/claude-0/s/292135342584/scratchpad/kz'
sys.path[:0] = [D, KZ]
sys.dont_write_bytecode = True
def main(a):
    if a[0] == 'liste': jobs = json.load(open(a[1]))
    else: jobs = [a]
    for j in jobs:
        if isinstance(j, dict): j = [j['szene'], j['maske'], j['stoff'], j['druck'], j['aus'], j.get('groesse', 1200)]
        sz, mk, st, dr, aus = j[:5]; g = int(j[5]) if len(j) > 5 else 1200; t = time.time()
        if sz == 'shirt': import shirt as M
        else: import garn as M
        getattr(M, sz)(mk, st, dr, os.path.abspath(aus), g); print(f'{aus}  {time.time()-t:.0f} s', flush=True)
if __name__ == '__main__': main(sys.argv[1:])
