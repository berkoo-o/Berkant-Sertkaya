# Bauanleitung „Kennst du alle 6 Zeichen?“, zweite Nachtfahrt

1080 × 1920, 50 Bilder/s, L = 56,727 s, nahtlose Schleife, Three.js 0.170. Drehbuch, Bedeutungen und Faktencheck: `Drehbuch_Neue_Zeichen.md`. Diese Datei gilt für alle, die eine Station bauen.

## Umbau vom 27.12.2026 (gilt vor allem, was unten steht)
Der Nutzer fand die erste Vorschau „ok aber auch nicht so geil die Kameraführung und wenig Action“. Kamera, Fahrzeugwege und Action je Station stehen seitdem in `UMBAU.md`.
- Die Kamera kommt nicht mehr aus den Stationen, sondern aus den Tabellen `src/fahrt/f1.js` bis `f7.js` (`F` = Ort, Blick, Bildwinkel, Schärfe, Neigung; `LICHT` = Scheinwerfer und Himmel), zusammengesetzt in `src/strecke.js`. `UEBERGABE` und `m.kamera` gibt es nicht mehr.
- Zeitlupe beim Rehsprung: `weltzeit(t)` in `strecke.js`. Wassertropfen auf der Linse: `LINSE` in `video.js`, nie auf einem Zeichen.
- Nach jeder Änderung an `src/fahrt/` oder an Ereigniszeiten zuerst `ereignisse.json` und `fahrt.json` neu schreiben (`werkzeug/kamera.mjs`, dann `werkzeug/kamera.py`), dann erst den Ton mischen.
- Teile in `ohneSpiegel` dürfen seitdem wieder über `visible` ausgeblendet werden (`werk.js` merkt sich den Zustand).
- `thumb.mjs` rechnet noch mit dem alten Panzerweg; das fertige Thumbnail bleibt, vor einem neuen Bild die Kamera dort nachziehen.

## Wünsche des Nutzers (wörtlich)
- „Da hat mir das erste Video mit den Zeichen viel mehr gefallen, da war etwas Action (aber nicht zu viel) und Bewegung drinnen“ → an jeder Station ein bewegtes Ereignis, die Kamera reist immer weiter, Nahaufnahme eines Zeichens höchstens rund 2 s und auch dann mit leiser Bewegung.
- „bitte in high end Qualität“ → Modelle mit Fasen, Schrauben, Nähten, Dichtungen, Schmutz, Nässe; echte Maße; glaubwürdige Materialien; nichts Kindisches, keine Klotzformen, keine leeren Flächen in der Nähe der Kamera. Vergleichsbilder: `../stiltests/bilder/zeichen_3_nacht.png` und `vorschau/Bewegungstest_Panzer.mp4`. Das neue Video soll sichtbar feiner sein als beides.
- Nicht zu schnell: eine Hauptbewegung zugleich, jede Bewegung sitzt auf ihrem Wort.
- Kein Fehler, den ein Zuschauer bemerkt: nichts steckt ineinander, springt, flackert, schwebt, wird angeschnitten oder verdeckt das Zeichen. Übergänge sehr sauber.
- Sachlich: kein Aufprall, keine Verletzten. Keine echten Firmenlogos, keine echten Kennzeichen, kein „function.“ im Bild. Fahrer höchstens als dunkle, gesichtslose Silhouette.

## Ablauf (Sekunden, Wortzeiten in `src/zeit.js`)
| Station (y0) | Kamera gehört ihr | Satz | Was passiert |
|---|---|---|---|
| s1_bruecke (0) | 53,85 … 12,05 (über die Naht) | panzer .12–3.15 · klasse 4.12–7.11 · fuenf 8.09–11.13 · naht 54.07–56.43 | Panzer rollt aus dem Nebel über die Stahlbrücke, Schild rechts groß, er zieht nah an uns vorbei, der Boden zittert. Nahaufnahme Schild: 50 mit zwei Pfeilen (Gegenverkehr), 90 mit einem Pfeil (allein), höchstens 2 s. Dann steigt die Kamera übers Portal, fliegt über das Tragwerk, auf „Fünf Zeichen“ gehen entlang der Straße fünf Lichter nacheinander an; Sinkflug in die Nebelbank |
| s2_nebel (54) | 12,15 … 19,9 | pfosten 12.70–19.24 | Dichter Bodennebel verschluckt die Straße, ein Fahrzeug kommt mit gelblichem Schein langsam entgegen und zieht links vorbei. Auf „Rechteck“ (15.04) strahlt rechts der Pfosten mit Rechteck groß auf, dahinter der nächste. Auf „zwei Punkte“ (17.28) links die zwei Punkte |
| s3_laster (80) | 20,0 … 27,5 | laster 21.14–24.78 · komm 25.39–26.50 | Laster in Gischt vor uns, weiße Tafel mit A hinten (Wort „A“ bei 22.0). Kamera schwenkt am Heck, zieht links raus und auf „Schreib es in die Kommentare“ an drehenden Rädern, Plane und Fahrerhaus vorbei. **Das A bleibt offen: Plane zu, keine Ladung, kein Hinweis** |
| s4_wald (142) | 27,6 … 36,5 | blau 28.27–31.20 · studien 32.36–35.65 | Rechts Leitpfosten mit blauem Halbzylinder nah, weitere Pfosten entlang der Straße, auf „Wild“ (29.83) hebt hinten am Waldrand ein Reh den Kopf. Das rote Auto zieht bei 31.6 an uns vorbei. Reh springt trotzdem über die Straße (rund 32.9–35.4, Straßenmitte etwa 34.1 bei y ≈ 163 Weltmaß), Auto bremst (Bremslichter 32.75) und steht bei y = 156,9 mit Abstand. Kein Zusammenstoß. Von 28,67 bis 32,17 s liegt die Folgen-Blase im Bild (x 798 bis 1004, y 855 bis 942) |
| s5_baustelle (178) | 36,6 … 43,0 | bake 37.35–42.28 | Reihe rot-weißer Baken mit gelben Leuchten (Lauflicht) verschwenkt unsere Spur nach links. Nahaufnahme einer Bake, die Streifen „fließen“ einmal nach links unten (39.8–40.9). Rotes Auto blinkt links und zieht hinüber (Mitte bei 40.5), auf „links vorbei“ fahren wir hinterher |
| s6_dach (203) | 43,1 … 49,1 | dach 43.77–48.55 | Gelber Pfahl mit orangem Dach rechts, groß von schräg unten. Auf „Kontrolle aus der Luft“ (45.4) kommt der Hubschrauber über uns, Suchlicht streift das Dach und springt auf „Hier verläuft“ (47.1) von Pfahl zu Pfahl quer über die Straße |
| s7_bucht (224) | 49,3 … 53,7 | frage 50.13–52.27 | Derselbe Laster rollt vor uns in die Haltebucht rechts, bremst, Druckluft zischt; wir fahren aufs A zu (Wort „A“ 51.65), dann am Laster vorbei zur Brücke, wo im Nebel schon die Panzerlichter stehen |
| s_auto (Weltmaß) | – | – | rotes Auto, Weg `AUTO` in `strecke.js`, fertig |

**Übergaben:** `UEBERGABE` in `strecke.js` enthält feste Kamerastützen bei 12,10 · 19,95 · 27,55 · 36,55 · 43,05 · 49,20 · 53,80 (Weltmaß). Eure eigenen Stützen liegen streng dazwischen (Abstand zur Übergabe mindestens 0,3 s) und laufen sauber hinein. `strecke.js`, `video.js`, `ov.js`, `leiste.js`, `zeit.js`, `bau.js`, `s_auto.js`, `wagen_modell.js` ändert nur die Leitung; wer dort etwas braucht, schreibt es in seinen Bericht. Fehlt im Baukasten etwas, baut es im eigenen Modul.

## Änderungen der Leitung (nach Baubeginn)
**Laster in der Haltebucht (betrifft Station 6 und 7).** Der erste Weg führte durch den gelben Pfahl, und bei 49,20 stand die Kamera neben statt hinter dem Laster. In `strecke.js` gilt jetzt:
- Station 6 hat y0 = 203 (vorher 206), die örtlichen Maße bleiben gleich.
- `LASTER.zwei`: sichtbar erst ab 48,15 s (Heck dann bei Weltmaß y 204,1), schert zwischen 48,2 und 50,3 s ein, Stillstand ab 51,2 s mit Heck y 216, Bug y 225,6, Mitte x 5,20, linke Seite x 3,93.
- Übergabe 49,20: Kamera auf y 205,1 / x 2,4, Heck auf y 210,9.
- Station 6: Beim Einblenden um 48,15 s darf der Laster nicht im Bild sein, er kommt erst durch den Schwenk zurück auf die Straße ins Bild.
- Station 7: Bucht örtlich etwa x 3,85 bis 7,0, y −22 bis 4 mit langer Einfahrt; ab Weltmaß y 231 beginnt die Brücke. Kamera nach 52,3 s links am Laster vorbei mit x höchstens 3,1, bis der Bug hinter ihr ist, erst danach nach rechts zur Übergabe 53,80 (Kamera dort x 4,2 / y 228). Ab 53,8 s ist der Laster nicht mehr im Bild.

## Modul
`export async function bauen(D) {… return {g, stelle(t), kamera, ereignisse, von, bis, baumfrei, strasse(g), zittern?(t)};}` mit D = {y0, P, w, M, lampe}
- `g`: Gruppe der Station. Örtliche Maße in Metern: x rechts, **y Fahrtrichtung**, z oben, y = 0 am Hauptzeichen. Straße flach, Fahrbahn x −3,85 … 3,85, Mittellinie x = 0, unsere Spur x ≈ 1,9, Randlinien ±3,55. Schilder rechts ab x 4,4, sie schauen nach −y zu uns. Bis |x| = 12 flach, dahinter `hoehe(x, y0 + y)` aus `werk.js`.
- `stelle(t)`: stellt alles für Sekunde t **ohne Zustand aus früheren Bildern** (Bilder werden in beliebiger Reihenfolge gerechnet, Teilchen als Funktion von t). Wird nur gerufen, wenn die Station in Sicht ist (Kamera bis 82 m davor).
- `kamera`: Stützen `[t, x, y, z, az, ho, breite, abstand, blende, {E, kegel, dx, dy, dz, blau, abend, regen}]`, y örtlich, erklärt in `strecke.js`. Zwischen den Stützen monotone Kurven; für ruhige Fahrt 2 bis 5 Stützen je Station. `breite` = Bildbreite am Ziel in m (Bildhöhe = breite × 1,78), `blende` = Linsenradius (0,02 bei 9 m, bei 1 m Abstand rund 0,006). Kamera nie durch Gegenstände, nie tiefer als z = 0,25, mindestens 0,5 m Abstand zu allem, was nicht das Ziel ist. Unser Scheinwerfer zielt von selbst aufs Kameraziel (dx, dy, dz verschieben, E Stärke, kegel Öffnung). Drehgeschwindigkeit von az höchstens rund 45°/s.
- `D.lampe({p, z, c, I, w, pen, d, an})`: echte Lampe (mit z = Strahler, ohne = Punktlicht); `an`, `p`, `z` in `stelle` ändern. Im ganzen Film höchstens 5 Strahler und 6 Punktlichter zugleich in 45 m Umkreis, also je Station höchstens 2 Strahler und 2 Punktlichter.
- `strasse(g)`: malt in die Straßenkarte (örtliche Meter): `#f00` Asphalt, `#ff0` weiße Farbe, `#00f` Kies, `#000` Gras. Nur |x| < 9.
- `baumfrei`: `[[x0, x1, y0, y1], …]` ohne Wald. `von`, `bis`: Ausdehnung in y.
- `ereignisse`: `[{t, bis, art, x, staerke}]` für den Ton (art = kurzes deutsches Wort, x = −1 links … 1 rechts, staerke 0 … 1), genau auf der sichtbaren Bewegung.
- Baukasten `src/bau.js` (Köpfe der Funktionen und Materialarten stehen oben in der Datei): `gruppe`, `teil`, `mit(L(p, rot, s), f)`, `kiste`, `zyl`, `kugel`, `dreh`, `rohr`, `zug`, `glied`, `band`, `bildTafel`. Rückstrahlende Arten (`leucht…`, `bildTafel`) leuchten nur im Kegel unseres Scheinwerfers. `src/s1_teilchen.js`: `Wolke` für Nebel, Gischt, Staub. `src/s1_bruecke.js` ist ein Beispiel für ein Modul.
- GLB aus Blender: `new GLTFLoader().loadAsync(new URL('../modelle/x.glb', import.meta.url).href)`; Material nach dem Namen des Netzes setzen wie in `wagen_modell.js` (Lack mit Klarlack und Wassertropfen, Glas, Gummi). Bewegliche Teile als eigene Netze mit Drehpunkt.

## Bildaufbau
Zeichenleiste y 288 bis 336 und Titel y 366 bis 620 (x 84 bis 996), Untertitel und Quelle y 1390 bis 1575. **Hauptmotiv immer zwischen y 640 und 1370, x 80 bis 890** (rechts davon liegen ab y 950 die Knöpfe von TikTok). Kamera oder Ziel entsprechend verschieben. Das Zeichen, um das es im Satz geht, ist auf dem Handy sofort zu lesen: mindestens 330 Bildpunkte hoch, hell, scharf. Nicht düster: Umgebung bleibt erkennbar.

## Maße und Fakten (gegengeprüft, nicht ändern)
- **Panzer-Schild:** rund, gelb, kein Rand, 50 | 90 gleich groß, zwei Pfeile / ein Pfeil, Rohr nach links. Ist fertig gebaut.
- **Leitpfosten:** 12 cm breit, 100 cm hoch an der Straßenseite, 105 außen; Kopf und schwarzes Feld (25 cm hoch) fallen mit 30° zur Fahrbahn hin ab, Unterkante 55 cm an der Straßenseite, 62 außen; äußere Kante gerundet. Rechts der Straße: stehendes weißes Rechteck 4 × 18 cm. Links: zwei runde weiße Punkte, 6 cm, übereinander, 10 cm Lücke. Beide weiß rückstrahlend. Rückseite trägt jeweils die andere Form. Abstand 50 m, in Kurven und Senken dichter (hier 12 bis 25 m), mindestens 0,5 m vom Asphaltrand.
- **A am Laster:** weiße rückstrahlende Tafel quer, 40 × 30 cm, schlankes schwarzes A 20 cm hoch, Striche nur 2 cm, kein Rand, vorn und hinten. Kein Müllwagen, kein Container, kein Abfall zu sehen.
- **Blauer Reflektor:** senkrechter Halbzylinder mit blauer Folie und schmalem dunklem Rahmen, an der straßenabgewandten Kante des Pfostens auf Höhe des schwarzen Feldes, etwas kürzer als dieses; der normale weiße Reflektor bleibt sichtbar. An jedem Pfosten der Strecke, beide Seiten. Nur ein schwacher, kurzer bläulicher Schimmer, dunkler als Weiß, kein Neon.
- **Bake (rechts von uns, Zeichen 605-10):** 100 × 25 cm, Fuß knapp über dem Boden, Streifen fallen von rechts oben nach links unten; von oben: rotes Dreieck oben links, Weiß, Rot, Weiß, rotes Dreieck unten rechts (beide Seiten der Bake für ihre Fahrtrichtung richtig). Gelbe Leuchte auf jeder Bake der Verschwenkung, Abstand ≤ 9 m (hier dichter). Vorbeifahrt links.
- **Pfahl der Gasleitung:** gelber Kunststoffpfahl Ø 10,6 cm, 2 bis 2,5 m hoch, darauf orange, dachförmige Haube rund 60 × 33 cm, darunter kleine gelbe Tafel 14 × 20 cm mit Zahlen (erfunden); lange Seite des Dachs in Leitungsrichtung, also hier quer zur Straße. Mehrere Pfähle in einer Linie links und rechts der Straße bis über die Hügel. Hubschrauber nicht zu tief (mindestens 18 m).

## Prüfen
- Server 8780 und Bilddienst 8781 laufen schon, **nicht neu starten**, keinen eigenen Browser öffnen. Bilder: `node zeichen3/film.mjs <aus.jpg> "28.3,29,30" 24 360 8 "&nur=4&ohne"` (n = 24 zum Prüfen, 96 = Endqualität; Zeiten auch `von:bis:schritt`; `&nur=4,8` = nur diese Module nach Nummer in `STATIONEN` ab 1, das rote Auto ist 8). Freie Kamera: `&cam=x,y,z,az,ho,breite,abstand,blende` (Weltmaß). Bewegung: `node zeichen3/clip.mjs <aus.mp4> 28 33 12 25 432 "&nur=4,8"`, danach mit ffmpeg als Bildreihe ansehen. Höchstens 12 Bilder bzw. 6 s Clip je Aufruf, andere warten mit.
- Bilder und Zwischenstände nur in den eigenen Unterordner des Arbeitsordners (steht im Auftrag), nichts davon ins Projekt.
- Modelle in Blender: `"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python zeichen3/blender/<name>.py` → `zeichen3/modelle/<name>.glb`. Vorlagen: `nato_fahnen2/blender/`, `autozeichen/blender/` (Bauweise und Export). Fasen als Modifikator, Netze nach Material zusammenfassen, saubere Normalen.
- Grenzen: Station unter 450.000 Dreiecke, bei n = 96 höchstens rund 1,2 s je Bild. Wiederholtes als `InstancedMesh`.
- Vor dem Abgeben: eigene Station über ihr ganzes Zeitfenster alle 0,3 s ansehen, dazu beide Übergaben (auch mit den Nachbarn, sobald es sie gibt), Kamera an jeder Stelle gegen Durchfahren prüfen, `&ohne` weglassen und Schrift gegen Motiv prüfen. Nichts commiten, nichts pushen; git nur lesend.
