// Bewegungen des Films. Alles hängt nur von der Zeit ab. a und b sind immer Anfang und Ende in Sekunden, t die Zeit.
export const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k;
export const lmix = (a, b, k) => Math.exp(mix(Math.log(a), Math.log(b), k));   // Größen immer so mischen, sonst wirkt ein Zoom ungleichmäßig
export const TAU = 2 * Math.PI;
export const ss = (a, b, t) => {const u = cl((t - a) / (b - a)); return u * u * (3 - 2 * u);};   // weich
export const sanft = (a, b, t) => {const u = cl((t - a) / (b - a)); return u * u * u * (u * (6 * u - 15) + 10);};   // sehr weich, für Umbauten
export const gleit = (a, b, t, ein = .28, aus = .4) => {const u = cl((t - a) / (b - a)), F = x => x * x * x - x * x * x * x / 2, v = 1 / (1 - ein / 2 - aus / 2); return v * (u < ein ? ein * F(u / ein) : u < 1 - aus ? u - ein / 2 : 1 / v - aus * F((1 - u) / aus));};   // fährt weich an, läuft gleichmäßig, bremst lang aus
export const rein = (a, b, t, p = 2.2) => cl((t - a) / (b - a)) ** p, raus = (a, b, t, p = 3) => 1 - (1 - cl((t - a) / (b - a))) ** p;   // nur beschleunigen · nur bremsen
export const puls = (t, a, auf, ab) => ss(a, a + auf, t) * (1 - ss(a + auf, a + auf + ab, t));   // 0 → 1 → 0
// Nachfedern: feder läuft 0 → 1 mit Überschwingen, ruck ist der Ausschlag nach einem Schlag (0 → Ausschlag → 0). hz = Schwingungen je Sekunde, d = Dämpfung
export const feder = (t, hz = 2.6, d = 11) => t <= 0 ? 0 : 1 - Math.exp(-d * t) * (Math.cos(TAU * hz * t) + d / (TAU * hz) * Math.sin(TAU * hz * t));
export const ruck = (t, hz = 5, d = 11) => t <= 0 ? 0 : Math.exp(-d * t) * Math.sin(TAU * hz * t);
// Ein Ding kommt mit gleichmäßigem Tempo an, schlägt bei ta auf und federt nach: Abstand zum Ziel in „Flugstrecken“ (-1 = Start, 0 = Ziel, leicht über 0 = Überschwingen)
export const einschlag = (t, ta, flug = .12, ueber = .03, hz = 6, d = 15) => t < ta ? Math.max(-1, (t - ta) / flug) : ueber * ruck(t - ta, hz, d) * 2;
export const zufall = i => {const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x);};
// Zwei Haltungen mischen: {x, y, s, r, kipp, luft, …}. s und h werden als Größen gemischt, alles andere gerade
export const haltung = (a, b, k) => {const o = {...a}; for (const n of new Set([...Object.keys(a), ...Object.keys(b)])) {const p = a[n], q = b[n]; if (typeof (p ?? q) !== 'number') {if (q !== undefined && k > .5) o[n] = q; continue;} const v = n === 's' || n === 'h' || n === 'z'; o[n] = v && p > 0 && q > 0 ? lmix(p, q, k) : mix(p ?? q, q ?? p, k);} return o;};
