# Bauanleitung „Wenn heute Bundestagswahl wäre“ (Schwarzes Studio)

Video 1080 × 1920, 50 Bilder/s, 63,27 s (3164 Bilder), nahtloser Loop, Three.js. **Idee:** ein schwarzer Studioraum mit spiegelndem Glasboden. Im Halbrund stehen 630 Stühle aus gefrästem Metall mit Lichtkante. Alles, was Tom erklärt, fährt vorn aus dem Boden und wieder hinein. Eine einzige Kamerafahrt, kein Schnitt. Messlatte: `../stiltests/bilder/neuwahl_5_schwarz.png`.

Politisch strikt neutral: alle Parteien gleich gebaut und gleich hell, keine Parteilogos, kein Bundesadler, keine echten Personen, keine Warnzeichen. Text und Belege stehen in `../neuwahl/drehbuch.json` (die Bildideen dort gelten nicht mehr).

## Dateien
- **Gemeinsam mit der Plenarsaal-Fassung, nicht ändern und nicht kopieren:** `../neuwahl/src/zeit.js` (`B`, `E`, `wort`, `L`, `ss`, `s5`, `cl`), `../neuwahl/src/ablauf.js` (`zustand(s, t)`, `LICHT`, `T`, `PARTEI`, `anzeige`), `../neuwahl/src/ov.js` (Titel, Untertitel, Quellen, Folgen-Blase). Die Gestaltung der Textebene liegt eigenständig in `video.html`.
- `src/bau.js`: Baukasten. Körper `fase(b, t, h, f)` (44 Dreiecke), `rund` (stark gerundet), `zyl`, `dreh` (Drehkörper), `platte` (Glasplatte, steht auf z = 0), `verschmelze`, `netz(geo, material, [x, y, z], [rx, ry, rz], schatten)`. Material `metall(farbe, {rau, strich: 'x' | 'z' | 'kreis', env, stark})`, `lack`, `leuchte(farbe, k)` mit `m.userData.set(k)`, `glas(farbe, {deck, kante, kf})` mit `m.userData.U.uKante`. Schrift `wortKoerper(text, größe, dicke, fase)` (ausgefräst), `gravur(b, h, malen, {px, glut, art})` mit `.neu(…)` und `.glut(k)`, `schrift(g, text, x, y, px, {w, a, f, max})`. Parteifarben `LICHTF` (Licht, linear) und `HEXF`.
- `src/werk.js`: Bildmaschine (Licht, Spiegelbild, Belichtung, Dunst, Lichthof, Entwicklung). `src/raum.js`: Boden, Lamellenwand, Traverse, Staub, Lichtkegel. `src/sitze.js`: Stühle, Schächte, Stufen, Schein. `src/kamera.js`: alle Kamerastützen und die Helligkeit des Saals `HELL`. `src/anzeige.js`: große Ziffern und Namensstelen. `src/video.js`: setzt alles zusammen.
- Stationen: `st2_umfragen.js`, `st4_huerde.js` (Säulen und Kanzlersessel), `st5_mehrheit.js` (Lichtskala), `st6_waende.js`, `st7_termin.js` (Lichtring), `st8_abstimmung.js` (Urne, Waage, Pult mit Unterschrift). Jede Datei: `export function bauen(D) → {g, stelle(t), ereignisse}`. `D = {P (bau.js), w (Werk), sitze, raum, SITZE, STAND, lampe(o)}`.
- `stelle(t)` stellt alles für Sekunde t neu, unabhängig von der Reihenfolge der Bilder. Außerhalb des Zeitfensters `g.visible = false` setzen und eigene Lampen auf `an = 0`.

## Maße und Orte
Meter, x rechts, **y in den Saal hinein**, z oben, Nullpunkt = Mittelpunkt des Halbrunds auf dem Boden. Reihen: 15, innerer Radius 4,45, Abstand 0,58, Stufe 0,37 (`rr(i)`, `zz(i)`), Winkel 9,5° bis 170,5°. Links steht die Linke, rechts die AfD. Stühle rund 1 m hoch, Schächte 1,42 m tief.

| Was | Ort | Zeit |
| --- | --- | --- |
| Große Ziffern mit Sockel | y = −6,3, Breite 18,4 | 1,6–5,1 · 13,4–17,8 · 27,4–34,0 · 43,9–47,4 · 59,8–62,3 |
| Namensstelen (zählen live) | Radius 13,6, z ≈ 8 | immer, hinter dem Titel ausgeblendet |
| Umfragen | (0, −11,4) | 4,95–11,2 |
| Säulen und Laserlinie | (−4,6, −8,2), 0,62 m je Prozentpunkt | 19,75–24,9 |
| Kanzlersessel, Regierungsbank | (0, 0,35) | 24,45–27,7 |
| Lichtskala 0–630 | y = −8,55, x −9…9, `xs(n)` | 26,95–49,75 |
| Glaswände | an der Skala, `FUGE` | 36,4–38,7 · 40,9–42,4 |
| Lichtring | (0, 0,35), Radius 2,28–3,02 | 47,6–53,0 |
| Urne und Waage | (0, −1,6) | 52,1–57,5 |
| Pult mit Schriftstück | (2,35, −4,6), Maßstab 0,6 | 54,6–58,5 |

## Kamera
Stützen `[t, x, y, z, az, ho, breite, abstand, blende]` in `src/kamera.js`: Ziel (x, y, z), az = 0 schaut in den Saal, az > 0 steht rechts, `breite` = Bildbreite am Ziel in m (Bildhöhe = breite × 1,78), `blende` = Linsenradius in m. Dazwischen monotone Kurven, zusätzlich über rund ±0,3 s geglättet. Die Fahrt ist in sich geschlossen, Bild L = Bild 0 (geprüft, kein Bildpunkt Unterschied).
Bildaufbau: Titel bis y 470 px, Hauptmotiv y 520 bis 1390, Untertitel um 1410, rechts unten (x > 940, y > 850) TikTok-Knöpfe, Folgen-Blase laut `FOLGEN`.

## Licht und Glas
- Zwei harte Streiflichter und eine weiche Fläche stehen fest, dazu höchstens **zwei Strahler zugleich**: `D.lampe({p, z, c, I, w, pen, dunst, streu})`, `an` in `stelle` ändern. `dunst` ist die Stärke des sichtbaren Kegels.
- Kein Zufall je Bildpunkt in Materialien (kein Korn, kein Flackern). Sehr dünne Lichtlinien mindestens 0,01 m, sonst flimmern sie in der Totale.
- Durchsichtige Teile, die hintereinanderstehen, brauchen `renderOrder` (Beispiel `st2_umfragen.js`). Schrift auf Glas liegt 5 bis 7 mm davor.

## Prüfen
- Bogen: `node neuwahl_studio/film.mjs <bild.jpg> "0,1.5,3" 24 360 8 "&z=4"` (Zeiten auch `von:bis:schritt`; n = 24 zum Prüfen, 96 mit z = 8 = Endqualität). Der Server läuft auf Port 8780, nur ein Browser gleichzeitig.
- Zusätze: `&ohne` (ohne Text), `&nur=st5,anzeige` (nur diese Module), `&cam=x,y,z,az,ho,breite,abstand,blende` (feste Kamera), `&t=12.5`.
- `node neuwahl_studio/ereignisse.mjs` schreibt die Tonereignisse nach `ereignisse.json`.
- `node neuwahl_studio/pruefe_spruenge.mjs [von] [bis]` zeichnet jedes Bild grob und meldet Einzelbild-Sprünge (rund 3 Minuten für das ganze Video; Ziffernwechsel und Dinge, die dicht an der Kamera vorbeiziehen, erscheinen dort ebenfalls).
- Rechenzeit: rund 8 ms je Teilbild, bei n = 96 also 0,73 bis 0,85 s je Bild (gemessen, während andere Agenten zeitweise mitrechneten). Das erste Bild jeder neuen Station braucht wegen der Übersetzung der Schader 1 bis 8 s.

## Was noch grob ist
- **st2:** Halter der Glasplatten sind einfache Klötze, Schrauben, Fräskanten und Gravuren fehlen.
- **st4:** Leder ohne Nähte und Falten, Regierungsbank noch schlicht, Säulen ohne feine Skala.
- **st5/st6:** Zweierbündnisse stehen in der Totale recht klein; Skala könnte Randgravuren und mehr Tiefe bekommen. 43 bis 44,3 s bewegt sich nur die Kamera, dazu glimmt die Marke 316.
- **st7:** Monatsteilung feiner gravieren, Jahreswechsel mit kleiner Mechanik.
- **st8:** Karten fliegen ohne eigene Drehung, Urne braucht Schrauben und Siegel, Hand ohne Hauttextur, Ärmel ohne Falten.
- **Raum:** Rückseiten und Stirnseiten der Tribüne sind schlicht, Lamellenwand ohne Details.
