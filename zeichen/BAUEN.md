# Bauanleitung „Geheime Zeichen auf der Straße“ (Nachtfahrt)

Video 1080 × 1920, 50 Bilder/s, 63,27 s, nahtloser Loop, Three.js. **Idee:** Wir fahren selbst durch eine regennasse Dämmerung. Unser Scheinwerfer trifft ein Zeichen nach dem anderen, und genau dann strahlt es auf. Am Schluss kommt uns derselbe Tanklaster wieder entgegen. Gewählter Stil: `../stiltests/bilder/zeichen_3_nacht.png` (vom Nutzer ausdrücklich gewählt, das ist die Messlatte). Drehbuch mit Bedeutung und Bildideen: `Drehbuch_Geheime_Zeichen.md`; **genaue Maße, Farben und Fakten: `Pruefung_Original.md`, Abschnitt 4**. Abweichung vom Drehbuch: Es bleibt die ganze Zeit Dämmerung/Nacht, der Laster kommt nur am Anfang und am Schluss vor, der rote Faden ist unser Scheinwerfer.

## Wünsche des Nutzers
- Hochwertig, realistische Materialien, **viele liebevolle Details**, nichts Kindisches, kein Spielzeug-Look. Figuren gesichtslos und mit echten Proportionen (Vorbild `feuerwehr()` in `bau.js`).
- In jedem Satz **eine klare Hauptbewegung genau auf dem Wort**, groß in der Bildmitte. Nichts passiert länger als rund 2,5 s gar nicht.
- Keine Fehler: nichts steckt ineinander, springt, flackert, schwebt, wird angeschnitten. Übergänge sehr sauber. Nicht düster: Hauptmotiv immer gut beleuchtet und auf dem Handy sofort erkennbar.
- Sachlich: keine Verletzten, kein Feuer, kein Schock. Keine Firmenlogos, keine echten Kennzeichen, kein „function.“.

## Aufbau
- `src/zeit.js`: `B('ring')`, `E('ring')` (Beginn/Ende eines Satzes), `wort('Laterne')`, `wort('und', 2)` (nr = wievieltes Vorkommen ab 0), `ss`, `s5`, `cl`, `L`.
- `src/bau.js`: Baukasten. `gruppe(f)`, `teil(f, p, r)` (bewegliches Teil), `mit(L(p, rot, s), f)`, `kiste(art, farbe, [b, t, h], [x, y, z], rundung, rot)`, `zyl`, `kugel`, `dreh`, `rohr`, `zug` (Umriss ausziehen, mit `quer(x)` oder `vorn(p, r)`), `glied`, `band`, `bildTafel(b, h, malen, durchsichtig, L(...), glut, px, {immer})`, fertige Zeichen und Häuser. Materialarten stehen oben in der Datei. Rückstrahlende Arten (`leucht…`, `bildTafel`) leuchten nur im Kegel unseres Scheinwerfers. `g.glut(k)` regelt die Helligkeit selbstleuchtender Flächen einer Gruppe.
- `src/werk.js`: Bühne (Straße, Himmel, Wald, Regen, Licht, Belichtung). `src/strecke.js`: Orte der Stationen und Kamerafahrt. `src/s1_laster.js`: Beispiel eines Moduls (erste Fassung).
- **Modul:** `export function bauen(D) {… return {g, stelle(t), kamera, ereignisse, von, bis, baumfrei, strasse(g)};}`
  - `g`: Gruppe der Station, örtliche Maße: x rechts, **y Fahrtrichtung (von uns weg)**, z oben, y = 0 am Hauptzeichen. Straße ist flach (z = 0), Fahrbahn x −3,85 … 3,85, Mittellinie x = 0, **unsere Spur rechts (x ≈ 1,9)**, Randlinien ±3,55. Schilder stehen rechts (x ab 4,4) und schauen nach −y zu uns. Bis |x| = 12 ist das Gelände flach, dahinter `hoehe(x, y0 + y)` aus `werk.js`.
  - `stelle(t)`: stellt alle beweglichen Teile für Sekunde t, **unabhängig von der Reihenfolge der Bilder** (keine Zustände aufsummieren).
  - `kamera`: Stützen `[t, x, y, z, az, ho, breite, abstand, blende, {E, kegel, dx, dy, dz, blau, abend, regen}]`, erklärt in `strecke.js`. Ziel (x, y, z) örtlich; az = 0 schaut in Fahrtrichtung, az = −90 steht links und schaut nach rechts, az = 90 umgekehrt; `breite` = Bildbreite am Ziel in Metern (Hochformat, Bildhöhe = breite × 1,78); `blende` = Linsenradius in m (0,02 bei 9 m Abstand, bei Nahaufnahmen mit 1 m Abstand etwa 0,006). Unser Scheinwerfer zielt von selbst auf das Kameraziel (verschieben mit dx, dy, dz; Stärke E, Öffnung kegel in rad). blau/abend/regen dimmen Dämmerlicht, Abendrot, Regen (1 = Vorgabe).
  - `D.lampe({p, z, c, I, w, pen, d, an})`: echte Lampe (mit `z` = Strahler, ohne = Punktlicht); `an` in `stelle` ändern. Zusammen höchstens 5 Strahler und 6 Punktlichter in Sichtweite, also sparsam (je Station etwa 2 Strahler und 3 Punkte).
  - `strasse(g)`: malt in die Straßenkarte (Canvas in örtlichen Metern): `#f00` = Asphalt, `#ff0` = weiße Farbe auf Asphalt, `#00f` = Kies, `#000` = Gras. Nur |x| < 9.
  - `baumfrei`: `[[x0, x1, y0, y1], …]` ohne Wald. `von`, `bis`: Ausdehnung in y (für die Sichtbarkeit).
  - `ereignisse`: `[{t, bis, art, x, staerke}]` für den Ton (art = kurzes deutsches Wort).
- **Übergänge:** Zwischen den Stationen fahren wir schnell die Straße entlang. Jede Station beginnt mit einer Ankunftsstütze (rund 0,15 s vor bis 0,1 s nach Satzbeginn, weit: Ziel etwa `[1.8, -2, 1.9]`, az um −6, ho um 7, breite 7 bis 9, abstand 12 bis 14) und endet mit einer Abfahrtsstütze gleicher Art (0,1 bis 0,25 s nach Satzende, Ziel bei y ≈ 5 bis 8). Dazwischen wenige ruhige Stützen. Kamera nie durch Gegenstände, nie unter z = 0,1, rechts und links Platz lassen.
- **Bildaufbau:** Titel oben links bis etwa y 470 px, Zeichenleiste y 146 bis 206, Untertitel um y 1410. Hauptmotiv zwischen y 520 und 1390, x 60 bis 1020 (rechts unten ab y 850 liegen bei x > 940 die Knöpfe von TikTok). Von 31,0 bis 34,4 s liegt rechts oben (x > 790, y 855 bis 950) die Folgen-Blase.

## Prüfen
- `node film.mjs <bild.jpg> "12.8,14.3,…" 48 360 8 "&nur=2"` (Zeiten auch als `von:bis:schritt`; n = 48 zum Prüfen, 96 = Endqualität). Der Server läuft auf Port 8780. Nur ein Browser gleichzeitig.
- `&cam=x,y,z,az,ho,breite,abstand,blende` (Weltmaß, y = Station + örtlich) für eine feste Kamera, `&ohne` ohne Text.
- Rechenzeit je Bild mit 96 Teilbildern höchstens rund 1,2 s; Station möglichst unter 400.000 Dreiecke (`window.INFO.render.triangles`), kleine Wiederholungen als `InstancedMesh`.
