# Legt ein neues Pop-up-Buch-Video nach dem Muster von steuern_popup/ an: python kit/popup_neu.py <ordner>
# Braucht <ordner>/popup.json {titel_datei, wenden: [[satz, versatz, dauer], …], zurueck: [satz, versatz], folgen: [von, bis], module: [...], matte, tisch, grund, schatten: "r,g,b", titel: [[art, vonSatz/zahl, …]], quellen} und <ordner>/voice/saetze.json, worte.json
import json, re, sys, os, shutil
O = sys.argv[1]; Q = 'steuern_popup'; P = json.load(open(f'{O}/popup.json', encoding='utf-8')); S = json.load(open(f'{O}/voice/saetze.json', encoding='utf-8')); W = json.load(open(f'{O}/voice/worte.json', encoding='utf-8')); T = json.load(open(f'{O}/voice/saetze_text.json', encoding='utf-8'))
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8', newline='\n').write(s)
for f in ('formen.js', 'szene.js', 'papier.js', 'teile.js'): os.makedirs(f'{O}/src', exist_ok=True); shutil.copy(f'{Q}/src/{f}', f'{O}/src/{f}')
z = rd(f'{Q}/src/zeit.js'); z = re.sub(r'export const SATZ = \{.*?\};', 'export const SATZ = ' + json.dumps(S['satz'], ensure_ascii=False) + ';', z, count=1, flags=re.S); z = re.sub(r'L = 31 \* TAKT', f"L = {S['takte']} * TAKT", z); z = z.replace('31 Takte', f"{S['takte']} Takte"); z = re.sub(r'export const FOLGEN = .*?;', f"export const FOLGEN = {json.dumps(P['folgen'])};", z)
z = re.sub(r'export const WORTE = .*?\];\n', 'export const WORTE = ' + json.dumps([[w['text'], w['a'], w['b']] for w in W], ensure_ascii=False) + ';\n', z, flags=re.S); wr(f'{O}/src/zeit.js', z)
b = rd(f'{Q}/src/buch.js'); we = ', '.join(f"[E('{k}') + {v}, {d}]" for k, v, d in P['wenden']); b = re.sub(r'export const WENDEN = .*?;\n', f'export const WENDEN = [{we}];\n', b, count=1); b = re.sub(r"export const ZURUECK = \[E\('\w+'\) \+ [\d.]+", f"export const ZURUECK = [E('{P['zurueck'][0]}') + {P['zurueck'][1]}", b, count=1)
b = b.replace('#6f927f', P['matte']).replace('#86a391', P['tisch']); wr(f'{O}/src/buch.js', b)
v = rd(f'{Q}/src/video.js'); v = re.sub(r"export const MODULE = \[.*?\];", 'export const MODULE = ' + json.dumps(P['module']) + ';', v); v = v.replace("'#8aa593'", f"'{P['grund']}'"); v = v.replace('neun Doppelseiten', f"{len(P['module'])} Doppelseiten"); wr(f'{O}/src/video.js', v)
h = rd(f'{Q}/video.html'); alt = re.findall(r'rgba\((\d+,\d+,\d+),', h[h.index('#shade'):h.index('#shade') + 900]); [None for a in set(alt)]
for a in sorted(set(alt)): h = h.replace(f'rgba({a},', f"rgba({P['schatten']},")
h = re.sub(r'<title>.*?</title>', f"<title>{P['name']}</title>", h); wr(f'{O}/video.html', h)
# Untertitel: Stücke von höchstens 44 Zeichen, Wechsel an Satzzeichen; Zeiten aus den Worten
U = {s['key']: s['untertitel'] for s in json.load(open(f'{O}/drehbuch.json', encoding='utf-8'))['saetze']}; SUB = []; k = 0
for n, t, *_ in T:
    ws = [w for w in t.split() if re.search(r'\w', w)]; m = len(ws); zeit = W[k:k + m]; k += m; ut = P.get('untertitel', {}).get(n) or None
    if ut: teile = ut
    else:
        teile, a = [], []
        for i, w in enumerate(ws):
            a.append(w); l = len(' '.join(a)); rest = len(' '.join(ws[i + 1:]))
            if i == m - 1 or (l > 24 and w[-1] in ',:;' and rest > 10) or (l >= 34 and rest > 12): teile.append([' '.join(a), len(a)]); a = []
    j = 0
    for x, c in teile: SUB.append([zeit[j]['a'], zeit[j + c - 1]['b'], x]); j += c
    assert j == m, (n, j, m)
E = [[round(a, 2), round(min(b + .22, SUB[i + 1][0] - .05) if i + 1 < len(SUB) else 99, 2), x] for i, (a, b, x) in enumerate(SUB)]; E[0][0] = -.2
sz = S['satz']; zp = lambda q: q if isinstance(q, (int, float)) else round(sz[q[1:].split('+')[0].split('-')[0]][0 if q[0] == 'B' else 1] + (float(re.search(r'[+-][\d.]+$', q).group()) if re.search(r'[+-][\d.]+$', q) else 0), 2) if q[0] in 'BE' else round(next(w['a'] for w in W if re.sub(r'[.,?!:]', '', w['text']) == q[1:]), 2)
TI = [[a, zp(b), zp(c), h] for a, b, c, h in P['titel']]; QU = [[zp(a), x] for a, x in P['quellen']]
o = rd(f'{Q}/src/ov.js'); a0 = o.index('const T0'); a1 = o.index('const EL = '); o = o[:a0] + 'export const TITEL = ' + json.dumps(TI, ensure_ascii=False) + ';\nexport const SUB = ' + json.dumps(E, ensure_ascii=False) + ';\nconst QU = ' + json.dumps(QU, ensure_ascii=False) + ';\n' + o[a1:]
o = o.replace("`Gedankenspiel · Quelle: ${QU[k][1]}`", f"`{P.get('vorsatz', 'Gedankenspiel')} · ${{QU[k][1]}}`").replace("'Gedankenspiel · Modell vereinfacht'", f"'{P.get('leer', 'Gedankenspiel · Modell vereinfacht')}'"); wr(f'{O}/src/ov.js', o)
for f in ('film.mjs', 'ereignisse.mjs', 'thumb.mjs'): wr(f'{O}/{f}', rd(f'{Q}/{f}').replace('steuern_popup', O))
L = S['takte'] * 240 / 110; json.dump({"page": "video.html", "width": 1080, "height": 1920, "fps": 50, "crf": 16, "tabs": 2, "upload": ["_mit_Musik"], "title": P['name'], "jobs": [{"name": P['titel_datei'], "query": "?fps=50&n=96", "frames": round(L * 50), "audio": [{"file": f"mix_{O}_music.flac", "suffix": "_mit_Musik"}]}]}, open(f'{O}/render.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(O, 'angelegt,', round(L * 50), 'Bilder'); [print(e) for e in E]; [print(t) for t in TI]
