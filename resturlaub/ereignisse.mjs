// Bewegungen, die ein Geräusch verdienen: node resturlaub/ereignisse.mjs → ereignisse.json [{t, was, x, dauer}]
//   t = Beginn in Sekunden (0 … 48) · x = Seite von −1 (links) bis 1 (rechts) · dauer = Länge der Bewegung, 0 = einzelner Anschlag
//   „uhr_tickt“ = die Sekundenuhr springt in Toms Pause um · „liste_haelt“ und „blatt_haelt“ liegen dort, wo das Auge den Stillstand sieht (die Kurven laufen noch einen Hauch weiter)
//   „zeile_zieht“ beginnt bei 47,34 s und läuft über die Naht bis 1,72 s weiter (dort „zeile_rastet“).
import {T, L} from './src/zeit.js'; import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const s = px => +(px / 540 - 1).toFixed(2), E = [], e = (was, t, x, dauer = 0) => E.push({t: +(((t % L) + L) % L).toFixed(3), was, x: s(x), dauer: +dauer.toFixed(3)});
e('zeile_zieht', T.zieht, 860, T.rastet - T.zieht); e('zeile_rastet', T.rastet, 700); e('zeile_spannt', T.spannt[0], 760, T.spannt[1] - T.spannt[0]); e('uhr_tickt_1', 2.04, 215); e('uhr_tickt_2', 3.04, 215); e('zeile_zurueck', T.zurueck[0], 800, T.zurueck[1] - T.zurueck[0]);
['marker_1', 'marker_2', 'marker_3_rot'].forEach((n, i) => e(n, T.m[i][0], 430, T.m[i][3] - T.m[i][0]));
e('mail_schrumpft', T.klein[0], 484, T.klein[1] - T.klein[0]); e('liste_rollt_start', T.rollt[0], 484, T.rollt[1] - T.rollt[0]); e('liste_haelt', T.rollt[1] - .10, 484);
e('null_treffer', T.treffer, 300); e('chip_gleitet', T.chip[0], 480, T.chip[1] - T.chip[0]); e('chip_rastet', T.chip[1], 660);
e('konto_auf', T.konto[0], 484, T.konto[1] - T.konto[0]); e('extra_schiebt', T.extra[0], 380, T.extra[1] - T.extra[0]);
e('rahmen_zieht', T.rahmen[0], 484, T.rahmen[1] - T.rahmen[0]); e('foto', T.foto, 484); e('karte_faehrt', T.karte[0], 484, T.karte[1] - T.karte[0]);
e('blatt_laeuft_start', T.blatt[0], 360, T.blatt[1] - T.blatt[0]); e('blatt_haelt', T.blatt[1] - .30, 360);
E.sort((a, b) => a.t - b.t); fs.writeFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), 'ereignisse.json'), '[\n' + E.map(q => '  ' + JSON.stringify(q)).join(',\n') + '\n]\n'); console.log(E.length, 'Ereignisse');
