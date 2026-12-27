# Bauanleitung „Kennst du alle 6 Zeichen auf deinem Feuerwerk?“ (Nachtflug, Quiz Teil 3)

1080 × 1920, 50 Bilder/s, L = 58,91 s, nahtlose Schleife. Wunsch des Nutzers (27.12.2026): „Nachtflug … ein paar Hochhäuser, ein Skyline Tower … sieht gut aus, viel Action bitte, aber trotzdem erklärbar, Leute mitkommen.“ Messlatte ist `zeichen3/` (Qualität und Action). Je Station EINE große, klare Action; danach steht das Zeichen ruhig und lesbar im Bild.

## Grundregeln

- **Jede Lage ist eine reine Funktion von t.** Kein Zustand von Bild zu Bild, keine Zufallszahl zur Laufzeit (nur `saat()/rnd()` beim Bauen). Teilchenbahnen vorab berechnen (`Funken` in `src/feuer.js`).
- **Schleife:** Bild bei t = L ist Bild bei t = 0. Was am Ende läuft, läuft am Anfang weiter.
- Maße in Metern, z oben, x Osten, y Norden. Alle Orte in `src/orte.js` (`ORTE`, `FREI`), alle Sprechzeiten in `src/zeit.js` (`B('satz')`, `E('satz')`, `im('satz','Wort')`). Zeiten im Code immer aus den Wörtern ableiten, nie als nackte Zahl.
- Kamera: `src/strecke.js` glättet die Tabellen `src/fahrt/f1.js` … `f6.js`. Jede Station darf NUR ihre eigene Tabelle ändern; die erste und letzte Zeile einer Tabelle bleibt, wie sie ist (Übergabe an die Nachbarn).
- Bildaufteilung: Zeichenleiste y 288–336, Titel y 366–620, Untertitel und Quelle y 1390–1575. **Das Hauptmotiv gehört in y 640–1370 und x 80–890**, das Zeichen selbst mindestens 330 px hoch (bei Nummern: Ziffern mindestens 110 px hoch) und vom Titel und den Untertiteln nie berührt. Rechts unten (x > 890, y > 940) liegen die Knöpfe von TikTok.
- Das Zeichen steht mindestens 1,8 s ruhig und scharf (Kamera höchstens leichtes Schweben), nichts fliegt länger als 0,2 s davor.
- Aufdrucke genau nach der Tabelle im `Drehbuch_Feuerwerk_Zeichen.md` („Aufdrucke“). Schrift nur Inter Tight 600/700/800, CE über `ce()` aus `src/rakete.js`. Erfundene Produktnamen, keine Marken, keine Personen, keine Warnung, die nicht im Drehbuch steht. **Nirgends ein Hinweis, was NEM heißt.**
- Aussehen: echte Proportionen und Materialien (Pappe mit Kanten, Falz, Kleber, Folie; Metall mit Kratzern), Schnee mit Körnung, Nässe mit Spiegelung, warmes Licht gegen blaue Nacht. Nicht kindisch, nicht bunt überladen. Nie überstrahlt: Weiß nur im Kern von Funken, Schnee bleibt unter 85 % Helligkeit.
- Nichts steckt ineinander, nichts schwebt, nichts springt oder flackert. Dinge erscheinen und verschwinden nur, wenn sie nicht im Bild sind.
- Grafikkarte: GTX 1060 mit 6 GB. Je Modul höchstens rund 600.000 Dreiecke, höchstens vier Texturen mit 2048 px (Rest kleiner), `InstancedMesh` für Wiederholtes, `castShadow` nur, wo man es sieht.

## Die Welt (Draufsicht)

Die Kamera startet in der Altstadtgasse (x ±5,6, Häuser bis y = 17), dahinter öffnet sich der **Platz am Turm** (x −20 … 13, y 17 … 62): dunkle, geräumte, nasse Granitplatten mit Schneeresten, Schneehaufen am Rand, sechs Laternen (Orte stehen in `platzlampen` in `src/buehne.js`), Christbaum bei (−16, 41). Östlich steht der **Glasturm Ost** (Grundriss x 20 … 48, y 20 … 64, 132 m hoch, Fassade nach Westen bei x = 20). Sein Erdgeschoss (z 0 … 7, x 13 … 20) mit Vordach, Lieferrampe und beleuchteter Halle ist der Hintergrund von Station 4 und 5. Nördlich ab y = 78 die Skyline, darin der **Skyline Tower** bei etwa (−25, 330), rund 250 m hoch.

| Modul (Datei in `src/`) | Nummer für `&nur=` | Inhalt |
|---|---|---|
| `himmel_film.js` | 1 | fertig: ferne Bomben über der Stadt und ihr Licht. `D.himmelslicht(t => ({c: [x, y, z], f1: [r, g, b], e: Stärke}))` meldet eigene große Blitze an |
| `skyline.js` | 2 | Hochhäuser, Glasturm Ost ab z = 7, Skyline Tower mit eigener Feuerwerksschau |
| `platz.js` | 3 | ruft `stadt()` aus `altstadt.js` auf, baut den Platz, das Erdgeschoss des Glasturms und den Boden (`_boden` in `buehne.js`) |
| `s1_rakete.js` | 4 | Kasten mit Raketen, Start, Flug, große Zerlegung, fünf Funken; dazu die Rückkehr am Schluss |
| `s2_batterie.js` | 5 | drei Batterien |
| `s3_kreisel.js` | 6 | Kreiselschachtel mit NEM; `s3_packung.js` exportiert `packung()` → Gruppe (auch für Station 6) |
| `s4_airbag.js` | 7 | Lenkrad mit P1, Airbag |
| `s5_karton.js` | 8 | Versandkarton mit Raute |
| `s6_vulkan.js` | 9 | Vulkan, acht Bodenmarken, Packung mit NEM auf der Holzkiste |

Ändern darf jeder nur seine Dateien. `buehne.js` und `altstadt.js` gehören dem Platz, `rakete.js` gehört Station 1. `feuer.js`, `video.js`, `strecke.js`, `orte.js`, `ov.js`, `leiste.js` ändert niemand; wer dort etwas braucht, nennt es im Ergebnis.

## Vertrag eines Moduls

```js
import * as THREE from 'three'; import {ORTE, V, cl, sm, mix, kurve, richtung} from './orte.js'; import {B, E, im, L} from './zeit.js';
export async function bauen(D) {   // D = {w: Bühne, S: Szene, M: Module, V, himmelslicht}
  const g = new THREE.Group();
  return {g,
    sicht: [[10.5, 27.5]],         // nur in diesen Zeiten sichtbar und gerechnet (großzügig, auch Fernblicke bedenken)
    stelle(t, k) {},               // Lagen, Teilchen; k = {p, z, az, el, hfov, scharf, …} der Kamera
    licht(t, k) {return [          // Lampenvorrat, es wird nie eine eigene Lampe angelegt:
      // {art: 'key', I, p, z, farbe, winkel, weich}  Strahler mit Schatten (einer im ganzen Bild; ohne Meldung setzt ihn die Tabelle L1 … L6)
      // {art: 'feuer', I, p, farbe, decay}           Punktlicht mit Schatten (eins im ganzen Bild), für das Feuer der Station
      // {art: 'punkt', I, p, farbe, decay}           bis zu drei Punktlichter ohne Schatten
      // {art: 'strahler', I, p, z, winkel, farbe}    ein Strahler ohne Schatten
    ];},
    zittern(t) {return [0, 0, 0];},        // kleines Wackeln des Kameraziels als Anteil der Schärfentfernung, nur bei Knall und Zündung, abklingend, höchstens .02
    ereignisse: [{t, bis, art: 'Batterieschuss 1', x: -.2, staerke: 1}]};}   // alles Hörbare; x = Seite −1 … 1, staerke 0 … 1,5
```

Lichter nach Station: Wer in `VORRANG` (`strecke.js`) dran ist, bekommt die Lampen zuerst. Materialien, die das Licht der Laternen und Bomben mitbekommen sollen, durch `stoff(material, {korn, schnee, fein, extra, key})` aus `buehne.js` schicken. Glühendes: `MeshBasicMaterial` mit Farben über 1 plus `schein(n)` aus `feuer.js`. Bauhelfer: `zeichen3/src/bau.js` (`gruppe, mit, kiste, zyl, kugel, rohr, zug …`). Beispiele: `src/rakete.js`, `src/altstadt.js`, `src/himmel_film.js`, `stiltests/feuerwerk_1_nachtflug.js`.

## Ansehen

- `node feuerwerk/film.mjs <aus.jpg> "11.7,13,15.3" 24 360 6 "&nur=5"` (Bildbogen über den laufenden Bilddienst; `&ohne` ohne Text, `&cam=x,y,z,az,el,hfov,scharf,blende` freie Kamera, `&nur=1,2,3,5` mit Stadt). Für Entwürfe `n` 6–12 und wenig Bilder, für das Urteil 48 bei Breite 540.
- `node feuerwerk/clip.mjs <aus.mp4> 14.5 17 8 25 360 "&nur=1,3,5"` für Bewegung, danach mit ffmpeg einen Bogen daraus ziehen.
- **Kein eigener Browser, kein eigener Server.** Alle teilen sich den Bilddienst (drei Aufträge gleichzeitig, der Rest wartet). Der allererste Aufbau mit neuen Shadern dauert bis zu 100 s; bricht er deshalb ab, einmal wiederholen. Ausgaben in den eigenen Ordner im Notizbereich.
- Prüfen: jede eigene Bewegung alle 0,1 s auf Sprünge, das Zeichen in voller Größe, Übergabe zu den Nachbarn.

## Ablauf mit Zeiten (Sekunden)

**1 · Rakete (0 – 11)** Hook, der stärkste Teil. Bild 0: Im Getränkekasten stehen drei Raketen; die hintere F2-Rakete (`f2a`) zündet genau jetzt und faucht aus dem Bild (Funkenstrahl, Licht auf Schnee, Rauch), vorn groß und scharf das Etikett mit **F3**. Ihre Zündschnur steckt unter der Schutzkappe und bleibt aus, ein Funke landet darauf und verglüht. 3,04 „F drei“: das Kästchen F3 bekommt einen Lichtwisch. 3,3: die Schnur der F2-Rakete rechts brennt, die Kamera schiebt hinüber, 4,12 „F zwei“: Kästchen F2 groß. 4,26 (`T_START`) Zündung, die Kamera hängt sich an die Rakete (`flug(t)`, Etikettmitte `ETIKETT` über dem Fuß), durch die Gasse, an der Glasfassade des Glasturms Ost entlang nach oben (Spiegelbild), Platz und Lichter unten. 7,76 „Fünf“ (`T_PLATZ`) die große goldene Zerlegung mitten im Bild über der Skyline, der Turm antwortet. Fünf Funken lösen sich und fallen auf die fünf Stationen, jeder leuchtet beim Aufsetzen einen Lichtkreis in den Platz (9,2 – 10,6). Die Kamera stürzt dem ersten hinterher bis vor die Batterie. Am Schluss (55,9 – 58,9) kommt die Kamera zurück; hinten glimmt schon die Schnur von `f2a`, die bei L zündet.

**2 · Batterien (11 – 26,3)** Drei Batterien nebeneinander auf dem Platz, im Hintergrund die Skyline. 11,3 der Funke setzt auf und zündet die Schnur. 11,7 – 15,1 ruhig lesbar **0589-F2-1234** und CE auf Batterie 1. Bei „Null, fünf, acht, neun“ (15,26 · 15,67 · 16,10 · 16,46) leuchtet je eine Ziffer auf, und genau dann fliegt ein Schuss mit Druckwelle im Schnee; die Kamera zuckt leicht. 17,3 – 18,8 die Nummer steht wieder ruhig. 19,34 Fahrt zu Batterie 2 **2806-F2-1234**, 20,54 „EU“ drei Schüsse als Fächer. 22,14 „Fehlt“: Batterie 3 mit leerem, gestricheltem Feld, bei 22,50 und 23,86 erlischt je ein Platzhalter (Nummer, CE); 25,46 „Finger davon“: rot-weißes Absperrband schnellt von beiden Seiten herum und zieht sich fest. Ihre Schnur brennt nie.

**3 · Kreisel (26,3 – 32,2)** Schachtel mit großem **NEM: 2,4 g**. 26,9 rast ein Bodenkreisel mit grün-goldenem Funkenrad um die Schachtel, Spiegelung im nassen Granit, bei „N-E-M“ (27,96) ist er dahinter und beleuchtet sie. 29,4 – 30,7 zieht er weite Kreise, 30,79 „schreib“ springt er hoch und über die Kamera, die ihm nachschwingt und zum Lenkrad weiterfliegt. Ab 31,6 sitzt rechts die Folgen-Blase (x 798 – 1004, y 850 – 942), dort nichts Wichtiges.

**4 · Airbag (32,2 – 39,7)** Lenkrad auf einem Prüfstand vor der offenen, beleuchteten Halle. 32,75 – 34,8 ruhig **P1** auf dem Gasgenerator an der Rückseite der Nabe (nie die ganze Nummer). 34,23 „böllern“: hinten auf dem Platz blitzt eine Kette Knaller. 35,4 „Pyrotechnik“: das gelbe Zündkabel rastet ein, die Kamera schwingt nach vorn. 36,2 – 37,9 drei Prüflampen rot, gelb, grün. 38,03 „Airbags“: Abdeckung reißt auf, der Airbag entfaltet sich in Zeitlupe (Stoff mit Falten und Nähten, weißer Staub) auf die Kamera zu und **füllt von 39,12 bis 39,5 das ganze Bild weiß**. In dieser Zeit fährt die Kamera durch ihn hindurch; 39,5 – 39,9 gleitet der Stoff wie ein Tuch nach unten aus dem Bild und gibt den Karton frei (an die Kamera gehängte Stofffläche).

**5 · Karton (39,3 – 47,7)** Versandkarton auf der Rollenbahn der Lieferrampe: rollt 39,6 – 40,5 heran und stößt an den Anschlag. Orange Raute mit **1.4 / G / 1**, daneben „UN 0336 Feuerwerkskörper“. 40,6 – 44,4 ruhig lesbar, ein Lichtwisch bei 42,02. 44,70 „hoch“: innen geht es los, Licht durch alle Fugen, der Karton hüpft, beult sich, Rauch aus den Nähten, Zeitlupe bis 46,5, aber er bleibt ganz. 46,66 „Paket“ setzt er sich, 47,06 „beschränkt“ kommt noch ein Rauchkringel aus dem Griffloch. 47,2 Kamera fliegt zurück in die Gasse.

**6 · Vulkan (47,7 – 55,9)** Vulkan (Kegel, rund 30 cm) mit „Schutzabstand mindestens 8 m“ und KAT. F2. 48,75 „Zünden“: Schnur brennt. 50,43 – 51,1 das Feld ruhig und groß. 51,15 „acht“: Ausbruch, Fontäne 6 – 7 m, der Druck wirft die Kamera acht Meter zurück; dabei leuchten am Boden acht Marken 1 m … 8 m nacheinander auf. 52,4 steht die Kamera an der Acht: Fontäne in der Gasse, Skyline und Skyline Tower mit seiner großen Schau dahinter (stärkstes Bild neben dem Einstieg). 53,45 schiebt sich die Packung mit **NEM: 2,4 g** ins Bild (54,54 „N-E-M“ ruhig und groß), die Fontäne leuchtet dahinter und geht bis 56 aus. Ab 55,9 Rückweg zur F3-Rakete.

**Skyline Tower:** eigene Schau bei 7,8 – 10,5 und 51,3 – 56 (Feuerwerk aus den Terrassen, laufendes Licht über die Fassade), sonst ruhiges Leuchten.
