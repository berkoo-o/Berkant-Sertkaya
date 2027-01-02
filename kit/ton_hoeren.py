# Lässt das Hörmodell von „earshot“ viele Dateien in einem Durchgang beurteilen (Laden dauert am längsten, deshalb ein Prozess für alles).
# Aufruf: C:/Users/sertk/.earshot/venv/Scripts/python.exe kit/ton_hoeren.py <liste.json> <ergebnis.json>
#   liste.json: [{"datei": "…wav", "soll": "a credit card sliding on a table", "start": 0, "ende": 2}, …]   („soll“ auf Englisch, start/ende freiwillig)
# z ist der Abgleich mit der Beschreibung: ab 2 passt deutlich, 1 bis 2 plausibel, unter 0 klingt nach etwas anderem. Ein Hinweis, kein Ersatz für ein Ohr, bei Ausschnitten unter 0,3 s unsicher.
import json, sys, time
from earshot import api
liste = json.load(open(sys.argv[1], encoding='utf-8')); aus = []; t0 = time.time()
for e in liste:
    r = {**e}
    try:
        seg = {k: e[q] for k, q in (('start', 'start'), ('end', 'ende')) if q in e}
        if e.get('soll'):
            m = api.match(e['datei'], e['soll'], **seg); r['z'] = (m.get('matches') or m.get('results') or [m])[0].get('z') if isinstance(m, dict) else None; r['roh'] = None if r['z'] is not None else str(m)[:300]
        d = api.describe(e['datei'], top=4, **seg)
        r['klingt'] = str(d.get('summary') or d.get('text') or d.get('tags'))[:220]
        r['audioset'] = d.get('audioset')
    except Exception as f: r['fehler'] = f'{type(f).__name__}: {f}'[:300]
    aus.append(r); print(f"{time.time() - t0:5.0f} s  {e['datei'].split('/')[-1]:34} z {r.get('z')}  {r.get('klingt')} {r.get('fehler', '')} {r.get('roh') or ''}", flush=True)
json.dump(aus, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
