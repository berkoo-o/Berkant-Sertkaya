// Gemeinsame Zeitwerte für Seite und Stoffrechnung (stoff.mjs). Maße in Metern, z ist oben (Höhe über dem Platz).
// stoff.bin: Stück E (Einholen, Hand über Hand, am Ende liegt der Stoff im Arm), Stück H (Hissen aus dem Arm), danach drei Fassungen wehender Stoff zu je 376 Bildern
export const L = 3.0, HF = 2.0, NX = 44, NY = 30, FPS = 30, OBEN = 6.72, UNTEN = 1.36;       // Flagge 3 × 2 m, Oberkante am Mast oben und nach dem Einholen
export const ARM = {x: 0.66, y: -0.05, z: 1.20};      // Mitte des Stoffbündels, vom Mast aus gemessen (rechts neben dem Sockel, in den Armen eines Soldaten)
export const EIN = {vor: 0.60, dauer: 1.75, nach: 0.45}, HIS = {vor: 0.30, dauer: 1.50, nach: 1.30}, ZUEGE = 6, RUNDE = 376;
const cl = x => Math.min(1, Math.max(0, x)), w3 = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);};
export const zug = (u, n = ZUEGE) => {u = cl(u); const f = u * n, k = Math.min(n - 1, Math.floor(f)), r = f - k; return (k + 0.22 * r + 0.78 * w3(0.02, 0.80, r)) / n;};      // 0 … 1 in n Zügen, Hand über Hand: kräftig ziehen, kurz nachgreifen
export const griff = (u, n = ZUEGE) => {const f = cl(u) * n; return {nr: Math.min(n - 1, Math.floor(f)), r: cl(f - Math.min(n - 1, Math.floor(f)))};};      // welcher Zug gerade läuft und wie weit (0 … 1), für die Arme: gerade Nummern linke, ungerade rechte Hand
export const hochEin = s => OBEN + (UNTEN - OBEN) * zug(s / EIN.dauer), hochHis = s => UNTEN + (OBEN - UNTEN) * zug(s / HIS.dauer);      // Höhe der oberen Flaggenecke, s = Sekunden seit Beginn
export const armEin = s => w3(EIN.dauer - 0.34, EIN.dauer - 0.02, s), armHis = s => 1 - w3(0.03, 0.30, s);
