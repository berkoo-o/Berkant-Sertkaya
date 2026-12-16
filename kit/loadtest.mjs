// node kit/loadtest.mjs "<seite>": lädt die Seite und gibt Fehler und Warnungen aus (schneller Test nach Änderungen)
import {chromium} from 'playwright';
const b = await chromium.launch({args: ['--use-gl=swiftshader', '--ignore-gpu-blocklist']}); const p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('console', m => {if (m.type() === 'error' || m.type() === 'warning') console.log(m.type(), m.text().slice(0, 300));}); p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8780/' + process.argv[2]); await p.waitForFunction(() => window.ready || window.__err, null, {timeout: 240000}).catch(e => console.log('timeout'));
console.log('ready'); await b.close();
