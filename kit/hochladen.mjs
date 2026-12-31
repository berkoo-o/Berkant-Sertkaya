// Baut den Ordner 00_Hochladen/ aus kit/hochladen.json: je Video Videodatei, Thumbnail und alle Texte an einem Ort.
//   node kit/hochladen.mjs
//   node kit/hochladen.mjs handy <datei> …   (nur die Handy-Fassungen dieser Videos rechnen)
// Neues Video: Eintrag oben in kit/hochladen.json ergänzen. Schon hochgeladen: Eintrag löschen, das Original bleibt im Projektordner.
// "wartet": "<Grund>" lässt das Video weg, bis es fertig ist.
// Die Videodatei im Ordner hat höchstens 42 MB (GRENZE): Beim Laden aufs Handy brachen größere Dateien am 25.12.2026 nach rund 50 MB ab, das Video war dann ab Sekunde 32 abgeschnitten.
// Größere Originale (sie bleiben unverändert im Projektordner) werden dafür in zwei Durchgängen neu gepackt; das Ergebnis liegt in pc-out/handy/ und wird wiederverwendet. Auflösung, Bildrate und Länge bleiben gleich.
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url'; import {spawnSync} from 'node:child_process';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), Z = '00_Hochladen', L = JSON.parse(fs.readFileSync(path.join(ROOT, 'kit/hochladen.json'), 'utf8'));
const URL = 'https://github.com/berkoo-o/Berkant-Sertkaya/raw/claude/nice-galileo-neyrpn/' + Z, MARKE = '<!-- von kit/hochladen.mjs -->', p = (...a) => path.join(ROOT, ...a);
const kopie = (von, nach) => { const a = fs.statSync(von); if (fs.existsSync(nach) && fs.readFileSync(von).equals(fs.readFileSync(nach))) return; fs.copyFileSync(von, nach); console.log('neu:', path.relative(ROOT, nach), (a.size / 1e6).toFixed(1), 'MB'); };
const GRENZE = 42e6, ff = (b, ...a) => {const q = spawnSync(b, a, {encoding: 'utf8', maxBuffer: 1 << 28}); if (q.status !== 0) throw new Error(`${b}: ${(q.stderr || '').slice(-400)}`); return q.stdout;};
const bilder = f => +ff('ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f).trim().split(',')[0];
function handy(von) {   // Fassung fürs Handy, höchstens GRENZE groß
  const st = fs.statSync(von); if (st.size <= GRENZE) return von;
  const D = p('pc-out/handy'), aus = path.join(D, path.basename(von)), merk = aus + '.json', key = `${st.size}_${GRENZE}`; fs.mkdirSync(D, {recursive: true}); if (fs.existsSync(aus) && fs.existsSync(merk) && fs.readFileSync(merk, 'utf8') === key) return aus;
  const dauer = +ff('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', von).trim(), log = path.join(D, 'zwei'), n = bilder(von);
  for (const f of [.965, .93]) {const rate = Math.floor((GRENZE * f * 8 / dauer - 260000) / 1000), x = ['-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-b:v', rate + 'k', '-maxrate', Math.round(rate * 2.2) + 'k', '-bufsize', Math.round(rate * 3) + 'k', '-pix_fmt', 'yuv420p', '-passlogfile:v', log];
    ff('ffmpeg', '-v', 'error', '-y', '-i', von, ...x, '-pass:v', '1', '-an', '-f', 'null', process.platform === 'win32' ? 'NUL' : '/dev/null'); ff('ffmpeg', '-v', 'error', '-y', '-i', von, ...x, '-pass:v', '2', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', aus); if (fs.statSync(aus).size <= GRENZE) break;}
  if (bilder(aus) !== n) throw new Error(`${path.basename(aus)}: ${bilder(aus)} statt ${n} Bilder`); fs.writeFileSync(merk, key); console.log(`Handy-Fassung: ${path.basename(aus)}, ${(st.size / 1e6).toFixed(1)} → ${(fs.statSync(aus).size / 1e6).toFixed(1)} MB, ${n} Bilder`); return aus;
}
if (process.argv[2] === 'handy') {for (const f of process.argv.slice(3)) handy(p(f)); process.exit(0);}
fs.mkdirSync(p(Z), {recursive: true});
for (const d of fs.readdirSync(p(Z), {withFileTypes: true})) if (d.isDirectory() && !L.some(e => e.ordner === d.name)) {      // nur Ordner aufräumen, die dieses Skript angelegt hat
  const r = p(Z, d.name, 'README.md'); if (fs.existsSync(r) && fs.readFileSync(r, 'utf8').startsWith(MARKE)) { fs.rmSync(p(Z, d.name), {recursive: true}); console.log('aufgeräumt:', d.name); }
}
let liste = '';
for (const e of L) {
  const O = p(Z, e.ordner), v = path.basename(e.video).replace('_mit_Musik', ''), t = path.basename(e.thumbnail); fs.mkdirSync(O, {recursive: true});
  const soll = new Set(['README.md', 'Texte.txt', t, ...(e.wartet ? [] : [v])]); for (const f of fs.readdirSync(O)) if (!soll.has(f)) fs.rmSync(path.join(O, f));
  if (!e.wartet) { kopie(handy(p(e.video)), path.join(O, v)); }
  kopie(p(e.thumbnail), path.join(O, t));
  const s = fs.readFileSync(p(e.texte), 'utf8').replace(/\r/g, ''), T = [...s.matchAll(/^## (.+)\n+```(?:text)?\n([\s\S]*?)\n```/gm)].map(m => [m[1].trim(), m[2].trim()]);
  for (const k of [...(e.nur === 'YouTube' ? [] : ['TikTok', 'Instagram', 'Facebook']), 'YouTube-Titel', 'YouTube-Beschreibung', 'Angepinnter Kommentar']) if (!T.some(x => x[0] === k)) throw new Error(`${e.texte}: „${k}“ fehlt`);
  const video = e.wartet ? `**${e.wartet}**` : `[Video herunterladen](${URL}/${e.ordner}/${v})`;
  const lang = e.wartet ? '' : `Das Video ist **${Math.round(+ff('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path.join(O, v)).trim())} Sekunden** lang (${(fs.statSync(path.join(O, v)).size / 1e6).toFixed(0)} MB). Zeigt das Handy weniger an, ist es nicht ganz geladen: dann löschen und neu laden.\n\n`;
  fs.writeFileSync(path.join(O, 'README.md'), `${MARKE}\n# ${e.titel}\n\n${video}\n\n${lang}[Thumbnail herunterladen](${URL}/${e.ordner}/${t})\n\n<img src="${t}" width="240">\n\n${T.map(([a, b]) => `## ${a}\n\n\`\`\`text\n${b}\n\`\`\``).join('\n\n')}\n`);
  fs.writeFileSync(path.join(O, 'Texte.txt'), '\ufeff' + `${e.titel}\n\n${T.map(([a, b]) => `===== ${a} =====\n\n${b}`).join('\n\n\n')}\n`.replace(/\n/g, '\r\n'));
  liste += `| <img src="${e.ordner}/${t}" width="90"> | [**${e.titel}**](${e.ordner}) | ${e.wartet ? 'Video folgt' : 'bereit'} |\n`;
}
fs.writeFileSync(p(Z, 'README.md'), `# Hochladen\n\nJeder Ordner enthält das fertige Video, das Thumbnail und alle Texte. Am Handy einfach auf den Titel tippen: Dort stehen die Download-Links und die Texte zum Kopieren.\n\n| Thumbnail | Video | Stand |\n|---|---|---|\n${liste}`);
console.log(L.length, 'Videos im Ordner', Z);
