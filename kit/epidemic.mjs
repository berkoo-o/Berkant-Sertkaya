// Epidemic Sound ohne Connector: Geräusche und Musik suchen und laden (nötig, solange der Connector beim Download „FORBIDDEN“ meldet).
// Der Schlüssel des Nutzers liegt NICHT im Repository: Umgebungsvariable EPIDEMIC_KEY oder Datei ~/.function-secrets/epidemic_key.
//   node kit/epidemic.mjs tools                          → Werkzeuge des Epidemic-Servers
//   node kit/epidemic.mjs sfx "rubber stamp" [anzahl]     → Geräusche suchen (id, Länge, Titel)
//   node kit/epidemic.mjs get <id> <ordner> [MP3|WAV]     → Geräusch laden (Dateiname ES_… bleibt)
//   node kit/epidemic.mjs music <id> <ordner> [FULL|BASS|DRUMS|INSTRUMENTS|MELODY] → Musikstück als WAV laden
//   node kit/epidemic.mjs call <Werkzeug> '<json>'        → beliebiges Werkzeug, z. B. SearchRecordings, DownloadRecording
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const keyFile = path.join(os.homedir(), '.function-secrets', 'epidemic_key');
const KEY = process.env.EPIDEMIC_KEY || (fs.existsSync(keyFile) ? fs.readFileSync(keyFile, 'utf8').trim() : '');
if (!KEY) { console.error('Kein Epidemic-Schlüssel gefunden (EPIDEMIC_KEY oder ' + keyFile + ').'); process.exit(1); }
let n = 0;
async function rpc(method, params) {
  const r = await fetch('https://www.epidemicsound.com/a/mcp-service/mcp', {method: 'POST', headers: {Authorization: 'Bearer ' + KEY, 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream'},
    body: JSON.stringify({jsonrpc: '2.0', id: ++n, method, params})});
  const t = await r.text(); const line = t.split('\n').find(l => l.startsWith('data: ')); const j = JSON.parse(line ? line.slice(6) : t);
  if (j.error) throw new Error(JSON.stringify(j.error)); return j.result;
}
async function call(name, args) { const r = await rpc('tools/call', {name, arguments: args}); const txt = r.content?.[0]?.text ?? ''; let d; try { d = JSON.parse(txt); } catch { d = txt; }
  if (r.isError || d?.errors) throw new Error(typeof d === 'string' ? d : JSON.stringify(d.errors ?? d)); return d; }
const [, , cmd, a, b, c] = process.argv;
if (cmd === 'tools') for (const t of (await rpc('tools/list', {})).tools) console.log(t.name);
else if (cmd === 'sfx') { const d = await call('SearchSoundEffects', {query: {term: a}, first: +(b || 10)});
  for (const {soundEffect: s} of d.data.soundEffects.nodes) console.log(s.id, (s.audioFile.durationInMilliseconds / 1000).toFixed(2) + ' s', s.title); }
else if (cmd === 'get') { const d = await call('DownloadSoundEffect', {id: a, options: {fileType: (c || 'WAV').toUpperCase()}}); const url = d.data.soundEffectDownload.assetUrl;
  const name = decodeURIComponent((url.match(/filename%3D%22([^&]*?)%22/) || [, a + '.' + (c || 'wav').toLowerCase()])[1]); fs.mkdirSync(b, {recursive: true});
  const f = path.join(b, name); fs.writeFileSync(f, Buffer.from(await (await fetch(url)).arrayBuffer())); console.log(f, fs.statSync(f).size + ' Bytes'); }
else if (cmd === 'music') { const d = await call('DownloadRecording', {id: a, options: {fileType: 'WAV', stemType: (c || 'FULL').toUpperCase()}}); const url = d.data.recordingDownload.assetUrl;
  const name = decodeURIComponent((url.match(/filename%3D%22([^&]*?)%22/) || [, a + '.wav'])[1]); fs.mkdirSync(b, {recursive: true});
  const f = path.join(b, name); fs.writeFileSync(f, Buffer.from(await (await fetch(url)).arrayBuffer())); console.log(f, fs.statSync(f).size + ' Bytes'); }
else if (cmd === 'call') console.log(JSON.stringify(await call(a, JSON.parse(b || '{}')), null, 1).replace(/(https?:\/\/[^"]{80})[^"]*/g, '$1…'));
else console.log('Befehle: tools | sfx <begriff> [n] | get <id> <ordner> [MP3|WAV] | music <id> <ordner> | call <Werkzeug> <json>');
