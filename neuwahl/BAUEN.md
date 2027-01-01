# Bauanleitung „Wenn heute Bundestagswahl wäre“ (Fassung Plenarsaal)

1080 × 1920, 50 Bilder/s, 63,27 s (3164 Bilder), nahtloser Loop, Three.js. Eine einzige ruhige Kamerafahrt durch einen hellen Plenarsaal aus Stein, Eiche, Glas und Stahl mit 630 Drehsesseln. Stil: `../stiltests/bilder/neuwahl_4_plenarsaal.png`. Text, Wortzeiten und Belege: `drehbuch.json`, `src/zeit.js` (die Bildideen mit Papier im Drehbuch gelten nicht mehr).

## Regeln
- Hochwertig, erwachsen, realistisch, viele Details, nichts Kindisches. Je Satz eine klare Hauptbewegung genau auf dem Wort, groß in der Bildmitte; nie länger als rund 2,5 s Stillstand.
- Politisch strikt neutral: alle Parteien gleich gebaut und gleich hell, keine Wertung, keine Logos, kein Adler, keine echten Personen, keine Warnzeichen. Hervorgehobene Blöcke bringt `sitze.js` auf dieselbe Helligkeit, auch die dunklen Sessel der Union.
- Keine Fehler: nichts durchdringt sich, springt, flackert, schwebt oder wird angeschnitten.
- Bildaufbau (Video-Pixel): Titel y 270 bis 470, Hauptmotiv y 520 bis 1390, Untertitel ab y 1390, TikTok-Knöpfe x > 895 ab y 953, sichtbar ist nur x 52 bis 1028. Folgen-Blase 36,2 bis 39,7 s.

## Dateien (`src/`)
| Datei | Inhalt |
|---|---|
| `ablauf.js` | gemeinsamer Ablauf der Sitze für beide Fassungen (geprüft, **nicht ändern**) |
| `bau.js` | Baukasten: `kiste, zyl, kugel, dreh, rohr, gitter, wand, ring, L(p, rot, s)`, `setz(Gruppe, Geometrie(n), Stoff, {wirft, faengt, seite, uv, reihe})`, `viele` (Instanzen), `bunt` + `eins` (Vertex-Farben, ein Netz), `leinwand(b, h, px je m, malen)`, `stoff('eiche' 'stahl' 'chrom' 'dunkel' 'schwarz' 'papier' 'leder' 'messing' 'teppich' 'bunt' 'buntM')`, `mat({…}, {farbe, rau, norm, glut})` mit `vW` (Weltlage), `vO` (örtlich, für Bewegtes), `vI` (Zufall je Instanz), `ns()`, `fb()`, `glas()`, `glueh()` |
| `werk.js` | Zeichner, Licht, Kamera, Belichtung (n Teilbilder in z Zeitstufen), Lichtstrahlen, Bodenspiegelung, Lichthof |
| `raum.js` | Architektur, Bänke, Tische, Menschen, Himmel; Maße `PULT, TISCH, PRAES, BANK` |
| `sitze.js` | 630 Sessel mit Pulten (2 Feinheiten nach Entfernung), Bodenklappen, Leuchtrahmen, Lichtwelle, `SITZ`, `REIHEN`, `grenze(a, b)`, `sessel(stufe, Schalenfarbe)` |
| `anzeige.js` | gebogene Tafel unter der Kuppel, `text()`, `LEUCHT` (Blockfarben auf Leuchtflächen), `DUNKEL` (Zeiten, in denen sie hinter dem Titel steht und dunkel bleibt) |
| `kamera.js` | **alle** Kamerastützen |
| `film.js`, `video.js` | Zusammenbau, Licht je Zeitpunkt, Tonereignisse, Seite |
| `st2_…` bis `st8_…` | je Station eine Datei |
| `hand.js`, `figuren.js` | Hand aus Abstandsfunktionen, gesichtslose Figuren |

## Maße
Meter, z oben, Ursprung am Boden in der Mitte des Sitzfächers, +y vom Präsidium zu den Rängen, +x von dort aus rechts (links Linke, dann SPD, Grüne, Union, rechts AfD). `pol(r, th, z)`: th = 0 ist +y, rechts positiv. Erste Reihe r 7,96, letzte r 27,5 (je Reihe 1,15 m tiefer, 0,24 m höher). Rednerpult (0, 2,2), Stenografentisch (−2,75, 4,75, Platte z 0,752), Sitzungsdienst spiegelbildlich, Säulen und Hürde (±0,62, 5,35), Präsidiumstisch Bogen r 4,62 bis 5,05 um (0, −6,6), Platte z 1,64, Regierungsbank rechts (Kanzlersessel r 6,0, th 1,13), Tafel r 13, z 8,95 bis 12,7, Decke 14,2, Kuppel r 13,6.

## Station (Modul)
`export function bauen(D) → {g, stelle(t), licht(t), extra(s, t, z), farbe(s, t, z), tafel, ereignisse}`; alles außer `ereignisse` ist freiwillig.
- `g` Gruppe in Weltmaßen; `stelle(t)` stellt alles für Sekunde t, **unabhängig von der Bildreihenfolge**, und muss bei 0 und L gleich sein. Rückstellen nur, wenn die Stelle nicht im Bild ist.
- `licht(t)`: Schlüssel auf K (`sonneK, kuppelK, raumK, hemiK, umK`) sowie `hell`, `dunst` werden mit den Grundwerten malgenommen, `wx, wy` (Wolken) dazugezählt, andere (`tag, jahr, sonne, sonneC, kuppelC`) ersetzen.
- `extra` → `[licht, matt]` je Platz zusätzlich zu `ablauf.zustand`, `farbe` → andere Polsterfarbe (THREE.Color) je Platz.
- `tafel: [{von, bis, key(t), malen(g, W, H, t)}]`: eigener Inhalt der großen Anzeige; neu gemalt nur bei anderem `key`.
- `D.w.strahl(0|1, {p, z, I, w, pen})`: zwei Strahler ohne Schatten (0 gehört Station 4).
- `D.w.ohneSpiegel.push(netz)`: nicht im Steinboden spiegeln (Lichtkegel, Scheine).

## Kamera
Stütze `[t, x, y, z, az, ho, breite, abstand, blende]`, erklärt in `kamera.js`. Dazwischen laufen Standort, Blickrichtung und Brennweite je für sich, die Kamera fährt also gerade Wege wie an einem Kran. Nahaufnahmen unter 9 m Bildbreite bekommen von selbst eine zweite, feinere Schattenkarte, unter 1,2 m Bildbreite entfällt die Bodenspiegelung. Nach jeder Änderung `pruefe_kamera.mjs`.

## Ablauf
0 bis 1,9 Kamera gleitet heran, Lichtwelle, 83 Plätze werden markiert · 2,2 bis 4,1 sie versinken, Kamera zieht zurück · 5,5 bis 7,5 Bögen gleiten auf den Tisch · 8,5 bis 9,8 schieben sich zum „Durchschnitt“ zusammen · 12,1 bis 13,9 49 Plätze steigen auf · 13,9 Block leuchtet, 16,4 die 49 neuen treten zurück · 18,3 bis 19,8 Grüne und Linke · 20,6 bis 24,1 Säulen unter der Hürde · 24,2 bis 27,5 Kanzlersessel · 27,9 bis 29,7 Zählen bis 316 · 30,8 bis 36,7 Bündnisse · 36,5 Glaswand Union | AfD, 40,4 Glaswand Linke | SPD · 44,4 bis 47,1 Dreierbündnis 356 · 48,3 bis 49,7 Grenzen schwanken · 49,4 bis 51,9 Zeitraffer (zwei weiche Nächte) · 52,5 bis 55,9 Urne · 56,1 bis 57,0 Unterschrift · 57,6 bis 58,8 alle Plätze versinken · 59,3 bis 61,7 Saal füllt sich.

## Prüfen
- `node neuwahl/film.mjs <bild.jpg> "12.8,14.3"` oder `"0:63.27:0.5" [n] [breite] [spalten] ["&ohne&z=2&nur=4&cam=…"]`; n 16 zum Ansehen, 64 mit z 8 = Endqualität. Nur ein Browser gleichzeitig, Server Port 8780.
- `node neuwahl/pruefe_kamera.mjs` (Abstand zu Gegenständen, Tempo, Naht), `node neuwahl/pruefe_spruenge.mjs [von] [bis]` (Sprünge, Flackern), `node neuwahl/ereignisse.mjs` (Tonliste).
- Endqualität `?n=64&z=8` (render.json) braucht auf der freien GTX 1060 im Mittel rund 0,9 s je Bild, Grenze 1,1 s.

## Noch grob (für die Feinarbeit)
- **Station 1:** Lichtwelle und Markierung der 83 Plätze könnten noch kräftiger sein; auf den Pulten fehlen Namensschilder ohne Text, Kopfhörer, Kabel.
- **Station 2:** Bögen haben nur leichte Wölbung, keine Eselsohren; Bogenstapel vor dem Austeilen liegt offen am Tischrand; Glas und Brille einfach.
- **Station 4:** Säulen schlicht (Stein, Farbband, Schild); Messlatte mit Prozentstrichen fehlt; Lichtkegel sehr zart; Schwenk zum Kanzlersessel 24,2 bis 25,7 s ist der schnellste der Fahrt (rund 64° je Sekunde).
- **Station 6:** Glaswände ohne Halter und Fugenprofile; Oberkante leuchtet durchgehend weiß.
- **Station 7:** Jahreszeiten nur über Himmelsfarbe; Schnee oder Laub auf der Kuppel wäre möglich. Sitze liegen hier zum Teil unter dem dunklen Verlauf der Untertitel.
- **Station 8:** Karten fallen einzeln von oben, keine Hand am Schlitz; Füller ohne Clip; Papier biegt sich nicht unter der Hand.
- **Menschen:** Besucher und zwei Saaldiener stehen still. Decke über der Empore und die Seitengänge haben wenig Einbauten (Lautsprecher, Kameras, Uhr, Rettungszeichen).
- **Titel und Anzeige:** Wo die große Tafel hinter dem Titel steht, ist sie über `DUNKEL` abgeblendet; nach neuen Titelzeiten in `ov.js` dort nachsehen.
