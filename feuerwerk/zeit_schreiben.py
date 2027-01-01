# Schreibt src/zeit.js aus voice/saetze.json und voice/worte.json (geschätzt oder echte Aufnahme).
import json
D = 'feuerwerk/voice'; q = json.load(open(f'{D}/saetze.json', encoding='utf-8')); w = json.load(open(f'{D}/worte.json', encoding='utf-8'))
j = lambda x: json.dumps(x, ensure_ascii=False)
open('feuerwerk/src/zeit.js', 'w', encoding='utf-8', newline='\n').write(f'''// Zeitplan des Videos (Sekunden ab Videobeginn), erzeugt von feuerwerk/zeit_schreiben.py, nicht von Hand ändern. {"GESCHÄTZT, bis Toms Aufnahme vorliegt." if q.get("geschaetzt") else "Echte Wortzeiten der Aufnahme."}
//   B('panzer'), E('panzer') = Beginn, Ende eines Satzes · wort('Lastenklasse') = Beginn eines Wortes (nr = wievieltes Vorkommen ab 0) · im('pfosten', 'Rechteck') = Beginn eines Wortes innerhalb eines Satzes · L = Länge (ganze Takte bei 110 BPM, nahtloser Loop)
export const SATZ = {j(q["satz"])};
export const TAKT = 240 / 110, L = {q["takte"]} * TAKT, FPS = 50, N = Math.round(L * FPS);
export const B = n => SATZ[n][0], E = n => SATZ[n][1];
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => {{x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}}, s5 = (a, b, x) => {{x = cl((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10);}};
export const WORTE = {j([[x["text"], x["a"], x["b"]] for x in w])};
const rein = s => s.replace(/[.,:?!]/g, '');
export const wort = (s, nr = 0) => {{const l = WORTE.filter(w => rein(w[0]) === s); if (!l[nr]) throw new Error('Wort fehlt: ' + s); return l[nr][1];}};
export const im = (satz, s, nr = 0) => {{const l = WORTE.filter(w => rein(w[0]) === s && w[1] >= B(satz) - .02 && w[1] <= E(satz) + .02); if (!l[nr]) throw new Error(`Wort fehlt in ${{satz}}: ${{s}}`); return l[nr][1];}};
export const FOLGEN = [E('komm') - 1.2, E('komm') + .62];      // Folgen-Blase, etwa in der Mitte; ist weg, bevor das Lenkrad mit P1 ins Bild kommt
''')
