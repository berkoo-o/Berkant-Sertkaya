# Pop-up-Buch: Anleitung für Doppelseiten

Video aus `drehbuch.json` (1080 × 1920, 50 Bilder/s, nahtloser Loop) als **Pop-up-Buch aus Papier** in Three.js.

**Idee dieses Buchs:** „Wäre heute Bundestagswahl, müssten Union und SPD 83 Stühle räumen.“ Leitmotiv ist der **Papierstuhl** in Parteifarben im Halbrund des Plenarsaals. Farben: Union Schiefer-Schwarz #33393f, SPD Rot #d3323b, AfD Hellblau #35a6d8, Grüne #57a05a, Linke Magenta #b8437f, SSW Dunkelblau #2f4a86, FDP Gelb #eac33b, BSW Violett #7b4f9e, neutral Creme. Diese Farben stehen nur für die Parteien (Rot also nur für die SPD).
**Besonders wichtig:** politisch strikt neutral. Alle Parteien gleich groß, gleich liebevoll und gleich gebaut behandeln, keine Wertung (kein Daumen, keine traurigen oder bösen Figuren, keine Warnzeichen). Keine Parteilogos, keine echten Personen, kein Bundesadler (neutrales Halbrund-Zeichen). Sitzordnung im Saal wie im echten Bundestag vom Rednerpult aus: von links nach rechts Linke, SPD, Grüne, CDU/CSU, AfD (vom Betrachter vor dem Pult aus also gespiegelt; entscheide dich einmal und bleibe dabei), SSW einzeln.
**Zahlen:** Wahl 2025: CDU/CSU 208, AfD 152, SPD 120, Grüne 85, Linke 64, SSW 1 = 630. Umfrageschnitt jetzt: AfD 201, CDU/CSU 146, SPD 99, Grüne 111, Linke 72, SSW 1 = 630 (Union + SPD 328 → 245). Mehrheit 316. AfD + Union 347, Union + SPD + Grüne 356. Genaue Belege in drehbuch.json.

Vorbild für Aussehen, Bauweise und Detailreichtum ist das fertige Buch `../steuern_popup/` (Module `src/s1_stadt.js` bis `s9_leer.js`; daraus darf übernommen werden, was passt: Häuser, Fahrzeuge, Staatskasse, Schule, Krankenhaus). Drehbuch mit allen Seiten, Bildideen, Einblendungen und Belegen: `drehbuch.json`. Satz- und Wortzeiten: `src/zeit.js`.

## Wünsche des Nutzers
- „Lass die Einstürze nicht zu real wirken“: kein Schutt, kein Staub, kein Zerbrechen. Papier klappt, gleitet, blättert, rollt.
- „Das hat zu wenige Details“ (zu einem schlichten Bild): Die Welt ist **voller liebevoller Papierdetails** (mehrere Lagen, Ornamente, Fenster mit Licht, Schilder, Blumenkästen, Girlanden, Laternen, Bäume, Tiere, Menschen, Fahrzeuge, Druck auf der Seite). Jede Doppelseite soll mindestens so reich sein wie Doppelseite 1.
- Trotzdem **eine klare Hauptbewegung** je Satz, sofort zu verstehen, damit man Tom gut zuhören kann. Nichts Hektisches.

## Look
- Farben nur aus `F` (papier.js): Creme, Salbei, Himmelblau, Honig, Schiefer, Apricot, Flieder, Mint. Farbregeln siehe oben.
- Alles aus Papier: `Blatt.lage(form, lage, farbe, {muster, glut})` schneidet Formen aus und klebt sie in Lagen übereinander (0 = tragender Bogen, 1, 2, 3 = davor, 'v' = Pergament dahinter für leuchtende Fenster). Muster: 1 Ziegel, 2 Quader, 3 Schindeln, 4 senkrechte Rillen, 5 Bretter, 6 feine Rillen, 7 Blattadern. Kein glattes Plastik, keine Kugeln und Zylinder (Münzen sind Papierscheiben).
- Dieselben Häuser sehen auf jeder Seite gleich aus (Farben und Formen aus s1_stadt.js übernehmen, nur größer und reicher).
- Menschen: `mensch(nr, größe)` aus teile.js, gesichtslos. Kein „function.“, keine echten Wappen oder Marken.
- Schrift im Bild nur groß und kurz: `B.druck(key, w, h, x, z, schrift('TEXT', farbe))` auf Papier (key je Doppelseite eindeutig; ein Druckbogen fasst 2048 × 2048 Punkte bei 150 je Meter, sparsam sein) oder `P.text(…)` auf der Seite. Echte Umlaute.

## Aufbau
- Buch: Falz entlang x bei y = 0. Vordere Seite y −11 … 0 (zur Kamera), hintere Seite y 0 … 11, x −7,15 … 7,15, z = 0 Papier, z nach oben. Die Kamera schaut von vorn leicht von oben (Azimut etwa 0 … 18°, Höhe 24 … 36°, Bildbreite 13 … 19). Was groß wirken soll, steht auf der vorderen Seite.
- **Bild:** Oben (rund 640 von 1920 Punkten) liegt der Titel, unten ab etwa y 1400 der Untertitel. Das Wichtige gehört in die Mitte (y 560 … 1380) und in x zwischen 60 und 1020.
- Ein Modul `src/s<nr>_<name>.js` exportiert `bauen(D)` und gibt zurück: `{druck(P), stelle(t), kamera, ereignisse}`.
  - `D` = Kontext (Klasse `Doppelseite` in `src/buch.js`, bitte lesen): `D.haus(x, y, {verzug})` → Klapphaus mit `h.phi = t => [0 … 1 je Bogen]`, `h.licht = t => 0 … 1`; `D.steh(x, y, bau, {klapp, richtung, dreh, verzug})` stehendes Papierteil (Rückgabe hat `.wackel`); `D.teil(y, bau, (t, g) => …)` frei bewegte Gruppe; `D.flach(form, z0, d, farbe, {y})` flache Papierform; `D.lasche({rand, pos, innen, breite, farbe, zug})`; `D.offen(t, y, verzug, dauer)` Öffnungsgrad; `D.ziel(y)` Gruppe der Seite; `D.mat` Papiermaterial; `D.f` = {von, offen, zu, weg} Zeitfenster.
  - Klapphaus (papier.js): `h.bogen(dy, B => …)` parallele Bögen hintereinander (dy = Abstand nach hinten), `h.klappe(e, A, B, ruhe, bau, {spiegel, um})` Dach oder Seite an einer Kante, `h.seiten(e, breite, höhe, tiefe, bau)`. Beispiele: alle Häuser in s1_stadt.js. Rückseitenzeichnung mit `zeichnung(…)` aus teile.js.
  - `druck(P)`: bedruckt die Doppelseite in Seitenkoordinaten (P.fl, P.kreis, P.pfad, P.text, P.gras, P.strasse, P.zebra, P.umriss, dazu P.g, P.px, P.py, P.PK). Rahmen und Seitenzahl kommen von selbst.
  - `stelle(t)`: eigener Zustand zur Videozeit t, nur aus t berechnet (jedes Bild einzeln, beliebige Reihenfolge, mehrfach je Bild aufgerufen; nichts aufsummieren, kein Math.random).
  - `kamera`: Stützen `[t, x, y, z, Azimut, Höhe, Breite, Abstand, Blende]` zwischen `D.f.von + 0.8` und `D.f.zu − 0.1`. Davor und danach gilt beim Umblättern `BLICK` (buch.js). Wenige Stützen, ruhige, weiche Fahrt, keine Sprünge, höchstens etwa 6 m Weg je Sekunde.
  - `ereignisse`: Liste für den Ton `[{t, bis?, was, art, x}]`, art aus: zug (Papierlasche gleitet), zug_gross, klapp (Papierhaus klappt zu), klapp_gross, auf (Papier richtet sich auf), auf_gross, muenze, muenzen (viele), rad (Drehscheibe rattert), stempel, riss, faehrt (Fahrzeug, mit bis), bremst, klick, glocke, schulglocke, sirene_kurz, flattert, rascheln. x = −1 … 1 (links … rechts). Nur sichtbare, wichtige Bewegungen, höchstens rund zwölf je Doppelseite.
- **Zeiten** nie als feste Zahl, sondern an Toms Worte hängen: `B('lohn')`, `E('lohn')` (Sätze) und `wort('Krankenkassen')` (Wortbeginn), alles aus `./zeit.js`.
- **Öffnen und Schließen:** Beim Umblättern liegt anfangs alles flach. `D.haus`, `D.steh` und `D.lasche` richten sich von selbst auf, sobald die Seite frei ist, und legen sich vor dem nächsten Umblättern von selbst flach. Eigene Teile (`D.teil`) müssen das mit `D.offen(…)` selbst tun: flach oder unsichtbar, solange die Seite nicht offen ist, und 0,3 s vor `D.f.zu` wieder flach (Höhe unter 0,15). Wenn die Seite aufschlägt (ab `D.f.von + 0.5`), soll in höchstens 0,7 s die Hauptsache stehen.
- Flach geklappt muss alles **auf seiner Seite** liegen: vorn y −11 … −0,2, hinten y 0,2 … 11, x ±7. Ein Haus der Höhe h bei y klappt nach vorn bis y − h. Auf der hinteren Seite also nur so hoch wie weit hinten (h ≤ y − 0,2), oder nach hinten klappen lassen (richtung −1).
- Rote Laschen fahren beim Ziehen ganz aus dem Bild (`zug` auf mindestens 12, vorn 25). Laschen ragen nur links, rechts oder vorn über den Rand.

## Regeln gegen Fehler
- Nichts durchdringt sich, auch nicht beim Klappen (Bogen k darf nie vor Bogen k − 1 fertig sein, das regelt `Klapphaus.stelle`). Keine Flächen in derselben Ebene (Flackern): Lagen benutzen oder mindestens 0,008 versetzen.
- Nichts springt: Alles, was erscheint, gleitet, klappt oder blättert herein. Keine angeschnittene Schrift.
- Fahrzeuge fahren in einem gedruckten Schlitz (dünne dunkle Linie auf der Seite) und bewegen sich nur entlang x (sie sind Seitenansichten aus zwei Papierwänden, `auto()` in teile.js; gern reicher ausbauen). Räder als Papierscheiben, die sich drehen.
- Gleiche Matrizen je Teilbild, kein Aufbau von Geometrie in `stelle` (höchstens Sichtbarkeit, Lage, Drehung, Maßstab).
- Je Doppelseite höchstens rund 700 000 Dreiecke.

## Prüfen
```
cd /c/Users/sertk/function/neuwahl
node film.mjs <bild.jpg> "7,8,9.5" 48 540 6 "&nur=2"          # Zeiten in Videosekunden; n = Teilbilder, Breite je Bild, Spalten; &nur=<nr> lädt nur diese Doppelseite (schnell)
node film.mjs <bild.jpg> "5.4:12.4:0.1" 16 240 10 "&nur=1,2"  # Reihe von:bis:schritt, zeigt auch das Umblättern
```
Zusatz `&ohne` ohne Text, `&cam=x,y,z,az,ho,breite,abstand,blende` feste Kamera. Bilder selbst ansehen (Read auf die JPG), auch einzelne in voller Größe (Breite 1080, n = 96). Testbilder in den Scratchpad, nicht ins Projekt. Nur einen Browser gleichzeitig je Agent. Der Server auf Port 8780 läuft schon. Fremde Dateien nicht ändern, nichts committen, keine fremden Prozesse beenden.
