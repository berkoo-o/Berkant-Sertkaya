// node kit/evalpage.mjs "<seite>" "<js-ausdruck>": lädt die Seite und gibt das Ergebnis eines Ausdrucks aus (Fehlersuche)
import {chromium} from 'playwright';
const b = await chromium.launch({args: ['--use-gl=swiftshader', '--ignore-gpu-blocklist']}); const p = await b.newPage({viewport: {width: 1080, height: 1920}});
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8780/' + process.argv[2]); await p.waitForFunction(() => window.ready, null, {timeout: 240000});
console.log(JSON.stringify(await p.evaluate(process.argv[3]))); await b.close();
