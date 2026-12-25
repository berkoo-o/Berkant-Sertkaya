# Bauanleitung „Deutschland ohne Zugewanderte“ (Leere Garderobe)

Video 1080 × 1920, 50 Bilder/s, 28 Takte = 61,09 s = 3055 Bilder, nahtloser Loop, Three.js. **Idee:** Eine einzige lange, edle Wand, die in sich geschlossen ist. Wir fahren an ihr entlang; wer fehlt, dessen Stück gleitet samt Bügel ruhig vom Haken, zurück bleiben ein heller, scharfer Abdruck und ein leeres Schild. Gewählter Stil (Messlatte): `../stiltests/bilder/zugewandert_6_garderobe.png`. Text, Zahlen und Belege: `drehbuch.json` (die Bildideen mit Papier dort gelten nicht mehr).

## Regeln
- Hochwertig, erwachsen, realistisch, viele Details, nichts Kindisches. Je Satz **eine** klare Hauptbewegung genau auf dem Wort, groß in der Bildmitte; nie länger als rund 2,5 s Stillstand.
- Politisch neutral und respektvoll: keine Menschen, Flaggen, Wappen, Klischees. An keinem Stück ist zu sehen, wem es gehört. Nichts fällt zu Boden, nichts wird weggerissen. Der Reisepass trägt nur das Wort REISEPASS.
- Mengen stimmen: 5 von 25, 2 von 10, 1 von 4, 6 von 10, 4 von 10, 1 von 2, 9 Kleider = 9 Millionen. Schlüsselbrett: 35 Haken, **vier** Schlüssel FREI, denn der Beleg lautet 11,4 % (Konstante `FREI` in `w7_wohnungen.js`).
- Beide Münzröhren sinken gleich weit (`SENKT`), die Waage pendelt um die Mitte und entscheidet sich nicht.

## Dateien (`src/`)
- `zeit.js`: `B('op')`, `E('op')`, `wort('Fünfte')`, `wort('jeder', 2)` (nr ab 0), `s5`, `ss`, `cl`, `L`, `FOLGEN`. `ov.js`: Titel, Untertitel, Quellen, Folgen-Blase (gehört einem anderen Auftrag).
- `wand.js`: Bühne `Buehne` (Licht, Belichtung, Kamera), Wandmaterialien `ARTEN` (beton, fliesen, holz, stahl, ziegel, marmor, putz, boden), Stoffmaterial mit Schwingen im Vertex-Shader. `P = 504` dm, Boden Weltmaß z = −36.
- `schnitt.js`: Netze (`form`, `gitter`, `rohr`, `kasten`), Klasse `Kleid` (Stoff aus `daten/`, simuliert mit `stoff.py` in Blender) und die Berufe `B.kittel`, `koch`, `bus`, `sakko`, `kasack`, `weste`, `werk`, `feuer`, `robe`, `schurze`, `reinig`, `handschuhe`, `opkittel`, `patient`, `fahrer`, `mantel`, dazu `helm`, `muetze`, `ranzen`, `stethoskop`.
- `kleider.js`: `sorte(name, fn, {stoff, fein, holz, spiegel, umriss})`, `Stueck`, `Abschnitt` (in den Modulen `D`). `teile.js`: Pfeiler, Rohre, Bügel, Tasche, Schlüssel, Drehkörper, Farben und Oberflächen.
- `strecke.js`: Orte der Abschnitte, Licht je Abschnitt (`LICHTER`), Kamerafahrt. `video.js`: alles zusammen. `w1_garderobe.js` … `w9_waage.js`: je ein Abschnitt, **jeder Agent ändert nur seine Datei**.

## Modul
`export async function bauen(D) { … return {stelle(t), kamera, ereignisse, von, bis, g}; }` (`stelle`, `von`, `bis`, `g` dürfen fehlen)
- Örtliche Maße in **Dezimetern**: x nach rechts, z oben (z = 0 Halsansatz, Haken bei z + 1,2), Wandfläche bei y = `WY` = 0,64, Kamera steht bei y < 0. Boden örtlich `D.boden` (−21, im Abschnitt 1 −36).
- `D.wand(x0, x1, {art, f1, f2, hf, m, y, z0, z1})`: `f1`, `f2` Farben, `hf` Farbe des Abdrucks, `m` Maße (Plattenbreite, Plattenhöhe, Versatz z, Versatz x; Fugen nie durch Haken legen). `D.bodenflaeche`, `D.vorsprung` (Pfeiler aus Wandmaterial), `D.fest(() => …)` (unbewegte Kleinteile in ein Netz), `D.teil(() => …)` (bewegliche Gruppe), `D.viele(fn, n)` (Instanzen), `D.bild(b, h, malen, M(x, y, z), {px, glut, durchsichtig, eltern})`, `D.leuchte`, `D.glas`, `D.licht({x, z, r, c, k})` mit `.an` (höchstens vier zugleich), `D.haken(x, z, 'Schild')`.
- `const s = D.haenge(sorte(…), x, z, {schild, skala, breit, y, ruhe, abdruck, haken})`, dann `s.abgleiten(t, {dauer, nach: [dx, dy, dz]})` (dy ≤ −3,8, damit es vor den Nachbarn vorbeigleitet; dx so weit, dass es am Ende **außerhalb des Bildes** ist), `s.zurueck(t, {dauer, nach})`, `s.stoss(t, k, {f, d, bauch, pendel})`. Abdruck und leeres Schild kommen von selbst.
- `stelle(t)` hängt nur von t ab (keine aufsummierten Zustände).
- `kamera`: Stützen `[t, x, z, az, ho, breite, abstand, blende, {y, hell, lx, lz, lr}]`, erklärt in `strecke.js`. Bildhöhe = 1,78 × breite. Ankunft rund 0,1 bis 0,4 s nach Satzbeginn, Abfahrt am Satzende, Tempo höchstens rund 3 Bildbreiten je Sekunde.
- `ereignisse`: `[{t, bis, art, x, staerke}]` für den Ton.

## Bildaufbau (am Handy in TikTok gemessen)
Sichtbar x 52 bis 1028. Titel y 270 bis 480, **Hauptmotiv y 500 bis 1390**, rechts ab y 950 liegt bei x 895 bis 1010 die Knopfspalte (keine Beschriftung dorthin), Untertitel und Quelle y 1390 bis 1575, Folgen-Blase x > 790, y 860 bis 945 von 29,4 bis 32,9 s. Oben und unten läuft das Bild von selbst in Unschärfe und Dunkel (`ende` in `wand.js`).

## Neue Kleidung
Eintrag in `G` in `stoff.py`, dann `"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python zugewandert/stoff.py -- <name>` (1 bis 6 Minuten, höchstens zwei zugleich) und in `schnitt.js` unter `B` Kragen, Taschen, Knöpfe ergänzen. `th` = Winkel der Ärmel, klein für enge Reihen. Vorhanden: kittel, kittel2, kittel3 (schmal), jacke, jacke2, blouson, sakko, mantel, kasack, kasack2, reinig, opkittel, patient, weste, robe, schurze, schurze2.

## Prüfen (Server auf Port 8780, nur ein Browser gleichzeitig)
- `node zugewandert/film.mjs <bild.jpg> "12.8,14.3" 48 360 8 "&nur=3"` (Zeiten auch `von:bis:schritt`; n = 24 grob, 128 = Endqualität; Breite `einzeln` legt volle Bilder in den Ordner). `&cam=x,z,az,ho,breite,abstand,blende` = feste Kamera (Weltmaß), `&ohne` = ohne Text.
- `node zugewandert/pruef.mjs`: meldet Stücke, die im Bild verschwinden, sich berührende Hüllkästen gleitender Stücke und zu schnelle Kamerafahrten. Muss ohne `SPRUNG` und `NAH` durchlaufen.
- `node zugewandert/ereignisse.mjs` schreibt `ereignisse.json` für den Ton. Rendern nach dem „Go“: `node render-pc.mjs zugewandert`.
- Rechenzeit: rund 0,4 bis 0,9 s je Bild mit 128 Teilbildern auf der GTX 1060, Grenze 1,1 s.

## Noch grob (Feinarbeit)
- **1 Garderobe:** Schilder sind in der Totalen sehr klein; Kittel in der Nahaufnahme könnte weichere Falten und feinere Steppnähte vertragen.
- **2 Jeder Fünfte:** Zu Beginn sind neun bis zehn Mäntel zu sehen, danach acht; Hüte und Schal auf der Ablage noch schlicht, Messingfächer sehr glatt.
- **3 Ärzte:** Boden und Fußmatte leer, neben der Tür fehlen Details (Türöffner, Desinfektionsspender, Wegweiser). Zwischen 13,0 und 14,9 s bewegt sich nur die Kamera.
- **4 OP und Reinigung:** Leuchte ohne sichtbaren Lichtschein, Kittel alle gleich gefaltet, Edelstahltisch noch grob, Mopp steht am Bildrand.
- **5 Busdepot:** Jacken sehr dunkel; Lenkrad liegt halb unter dem Untertitel; Spinde ohne Griffe und Schlösser.
- **6 Zusammen, Kunden:** Beben ist sanft, dürfte sichtbarer sein; Bank ohne Schuhe; Baguette und Gemüse vereinfacht.
- **7 Wohnungen:** Die drei anderen Schlüssel sind klein; Brett ohne Glastür oder Patina.
- **8 Staat:** Münzen fallen nicht, sie sinken als Ganzes; die neun Kleider gleiten teils kreuzend vor anderen vorbei.
- **9 Waage:** Papierbündel ohne Beschriftung; Skala hinter dem Zeiger sehr zart.
- **Übergänge:** Pfeiler, Rohre und Rahmen sind da, aber schlicht. Boden wechselt an den Grenzen hart (liegt fast immer im Dunkel unter dem Untertitel).
- **Ton:** `ereignisse.json` ist erzeugt, Mischung `mix_zugewandert_music.flac` fehlt noch (Tonskript der älteren Papier-Fassung gibt es nicht).
