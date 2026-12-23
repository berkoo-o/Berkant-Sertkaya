// Baut den Ordner 00_Hochladen/ aus kit/hochladen.json: je Video Videodatei, Thumbnail und alle Texte an einem Ort.
//   node kit/hochladen.mjs
// Neues Video: Eintrag oben in kit/hochladen.json ergänzen. Schon hochgeladen: Eintrag löschen, das Original bleibt im Projektordner.
// "wartet": "<Grund>" lässt das Video weg, bis es fertig ist.
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), Z = '00_Hochladen', L = JSON.parse(fs.readFileSync(path.join(ROOT, 'kit/hochladen.json'), 'utf8'));
const URL = 'https://github.com/berkoo-o/Berkant-Sertkaya/raw/claude/nice-galileo-neyrpn/' + Z, MARKE = '<!-- von kit/hochladen.mjs -->', p = (...a) => path.join(ROOT, ...a);
const kopie = (von, nach) => { const a = fs.statSync(von); if (fs.existsSync(nach) && fs.readFileSync(von).equals(fs.readFileSync(nach))) return; fs.copyFileSync(von, nach); console.log('neu:', path.relative(ROOT, nach), (a.size / 1e6).toFixed(1), 'MB'); };
fs.mkdirSync(p(Z), {recursive: true});
for (const d of fs.readdirSync(p(Z), {withFileTypes: true})) if (d.isDirectory() && !L.some(e => e.ordner === d.name)) {      // nur Ordner aufräumen, die dieses Skript angelegt hat
  const r = p(Z, d.name, 'README.md'); if (fs.existsSync(r) && fs.readFileSync(r, 'utf8').startsWith(MARKE)) { fs.rmSync(p(Z, d.name), {recursive: true}); console.log('aufgeräumt:', d.name); }
}
let liste = '';
for (const e of L) {
  const O = p(Z, e.ordner), v = path.basename(e.video), t = path.basename(e.thumbnail); fs.mkdirSync(O, {recursive: true});
  const soll = new Set(['README.md', 'Texte.txt', t, ...(e.wartet ? [] : [v])]); for (const f of fs.readdirSync(O)) if (!soll.has(f)) fs.rmSync(path.join(O, f));
  if (!e.wartet) { const mb = fs.statSync(p(e.video)).size / 1e6; if (mb > 99) throw new Error(`${e.video} ist mit ${mb.toFixed(0)} MB zu groß für GitHub`); kopie(p(e.video), path.join(O, v)); }
  kopie(p(e.thumbnail), path.join(O, t));
  const s = fs.readFileSync(p(e.texte), 'utf8').replace(/\r/g, ''), T = [...s.matchAll(/^## (.+)\n+```(?:text)?\n([\s\S]*?)\n```/gm)].map(m => [m[1].trim(), m[2].trim()]);
  for (const k of ['TikTok', 'Instagram', 'Facebook', 'YouTube-Titel', 'YouTube-Beschreibung', 'Angepinnter Kommentar']) if (!T.some(x => x[0] === k)) throw new Error(`${e.texte}: „${k}“ fehlt`);
  const video = e.wartet ? `**${e.wartet}**` : `[Video herunterladen](${URL}/${e.ordner}/${v})`;
  fs.writeFileSync(path.join(O, 'README.md'), `${MARKE}\n# ${e.titel}\n\n${video}\n\n[Thumbnail herunterladen](${URL}/${e.ordner}/${t})\n\n<img src="${t}" width="240">\n\n${T.map(([a, b]) => `## ${a}\n\n\`\`\`text\n${b}\n\`\`\``).join('\n\n')}\n`);
  fs.writeFileSync(path.join(O, 'Texte.txt'), '\ufeff' + `${e.titel}\n\n${T.map(([a, b]) => `===== ${a} =====\n\n${b}`).join('\n\n\n')}\n`.replace(/\n/g, '\r\n'));
  liste += `| <img src="${e.ordner}/${t}" width="90"> | [**${e.titel}**](${e.ordner}) | ${e.wartet ? 'Video folgt' : 'bereit'} |\n`;
}
fs.writeFileSync(p(Z, 'README.md'), `# Hochladen\n\nJeder Ordner enthält das fertige Video, das Thumbnail und alle Texte. Am Handy einfach auf den Titel tippen: Dort stehen die Download-Links und die Texte zum Kopieren.\n\n| Thumbnail | Video | Stand |\n|---|---|---|\n${liste}`);
console.log(L.length, 'Videos im Ordner', Z);
