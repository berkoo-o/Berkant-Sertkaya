// Lokaler Webserver für alle Seiten (Port 8780), ohne Python:  node kit/server.mjs   (bash kit/server.sh startet ihn im Hintergrund)
// Jede Seite findet die Pakete im Hauptordner (<ordner>/node_modules/… → node_modules/…), wie in render-pc.mjs.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MIME = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.css': 'text/css', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg', '.svg': 'image/svg+xml', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.flac': 'audio/flac', '.glb': 'model/gltf-binary',
  '.webm': 'video/webm', '.mp4': 'video/mp4'};
http.createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const i = p.indexOf('/node_modules/');
  let file = path.normalize(i >= 0 ? path.join(ROOT, 'node_modules', p.slice(i + 14)) : path.join(ROOT, p));
  if (file.startsWith(ROOT) && fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
  if (!file.startsWith(ROOT) || !fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, {'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store'});
  fs.createReadStream(file).pipe(res);
}).on('error', e => { console.error(e.code === 'EADDRINUSE' ? 'Der Server läuft schon (Port 8780).' : e.message); process.exit(e.code === 'EADDRINUSE' ? 0 : 1); })
  .listen(8780, '127.0.0.1', () => console.log('Server läuft: http://localhost:8780/'));
