# auftrag.py: schreibt render.json aus blender/filmplan.py (nach jeder Änderung am Zeitplan neu starten)
import json, os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/blender'); sys.dont_write_bytecode = True; import filmplan as P
C = []
for sz, a, b, z in P.teile():
    if a == b: continue
    o = '{OUT}/alt' if z == 'alt' else '{OUT}'
    if sz == 'foto': C.append(['fotos.py', 'foto', 'anim', '810', '1', o, str(a), str(b)]); continue
    n = max(1, round((b - a) / 170)); r = [a + (b - a) * i // n for i in range(n + 1)]
    C += [['run.py', sz, 'anim', '810', '16', o, str(x), str(y)] for x, y in zip(r, r[1:])]
SPAET = ['i_m02_februar', 'i_m03_maerz', 'i_m01b_berlin', 'i_m07b_kerzen', 'i_m10b_laden', 'i_m07_juli', 'wand']   # hier ändert sich am ehesten noch etwas, deshalb zuletzt
C.sort(key=lambda c: (SPAET.index(c[1]) + 1 if c[1] in SPAET else 0, -(int(c[-1]) - int(c[-2]))))
kopf = {'width': 1080, 'height': 1920, 'fps': P.FPS, 'crf': 16, 'upload': ['_mit_Musik']}
bl = {'cwd': 'rueckblick2026/blender', 'pattern': 'f%04d.png', 'procs': 2, 'stark': {'breite': 1080, 'spp': 40, 'procs': 3}, 'env': {'FPS': str(P.FPS)}}
if os.path.exists(H + '/gleich.json'): bl.update(json.load(open(H + '/gleich.json')))         # von Hand geprüft: Bilder früherer Stände, die weiter gelten (siehe kit/blender_pc.mjs)
jobs = [{'name': 'Rueckblick_2026', 'frames': P.BILDER, 'audio': [{'file': 'mix_rueckblick_music.flac', 'suffix': '_mit_Musik'}, {'file': 'mix_rueckblick_nomusic.flac', 'suffix': '_nur_Effekte'}]}]
j = lambda x: json.dumps(x, ensure_ascii=False)
open(H + '/render.json', 'w').write('{' + j(kopf)[1:-1] + ',\n "blender": {' + j(bl)[1:-1] + ',\n  "cmds": [\n   ' + ',\n   '.join(j(c) for c in C) + '],\n  "nachlauf": [["montage.py", "{OUT}"]], "overlay": {"script": "rueckblick2026/ov.mjs"}, "filter": 2},\n "jobs": ' + j(jobs) + '}\n')
json.load(open(H + '/render.json')); print(len(C), 'Abschnitte')
