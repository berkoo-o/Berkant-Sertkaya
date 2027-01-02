# Stiltests „Kennst du alle 6 Zahlen auf deinem Führerschein?“ (02.01.2027)

Wunsch des Nutzers: „Was bedeuten die Zahlen auf deinem Führerschein? (Quiz), entweder so ein realistisch wie möglichen Führerschein darstellen 3d oder 2d, aber es sollte wie ein echter aussehen.“ Vorbild für Tempo und Action ist das virale Zeichen-Quiz (`zeichen/`, `zeichen3/`): durchgehende Fahrt, an jeder Station bewegt sich etwas, trotzdem kommt man mit.

## Gemeinsam für alle drei Stile

- Die Karte ist immer dieselbe: `fuehrerschein/karte/karte.js` (Zeichnung in beliebiger Auflösung, Felder in `FELD`) und `fuehrerschein/karte/karte3d.js` (three.js-Körper mit Relief und Hologramm). Beispiel `karte/test3d.html`. Diese beiden Dateien nicht verändern, Wünsche daran im Bericht nennen.
- „MUSTER“ bleibt auf jeder Karte sichtbar bzw. lesbar, sobald die ganze Karte im Bild ist. Keine echten Personendaten.
- Gezeigt wird in jedem Test dieselbe Stelle, die erste Frage: die letzte Stelle der Nummer in Feld 5 (`B072RRE2I55`, die hintere 5). Sie ist im wichtigsten Bild groß, scharf und gut beleuchtet, man erkennt sofort: Das ist ein Führerschein, und um diese Ziffer geht es.
- Seite `stiltests/fuehrerschein_<n>_<name>.html` mit `window.ready = true` und `window.setT(t)`, 1080 × 1920, jedes Bild nur von t abhängig. Clip 4 Sekunden (0 bis 4), das wichtigste Bild bei t = 2,6.
- Text mit der Textebene `schrift/` (Anleitung `schrift/ANLEITUNG.md`, Beispiele `zeichen3/src/ov.js`, `feuerwerk/src/ov.js`): Quizleiste mit 6 Feldern (erstes aktiv), Titel „Was verrät|diese Ziffer?“, Untertitel „Diese eine Ziffer verrät etwas über dich.“, Quelle „Quelle: Fahrerlaubnis-Verordnung, Anlage 8 · Muster, Angaben erfunden“. Hinter dem Text ruhig halten, nichts Wichtiges unter Text oder in die Knopfspalte (x über 895 ab y 953).
- Erwachsen und hochwertig, nicht kindisch, kein billiger Look: echte Materialien, weiches Licht, geringe Tiefenschärfe, sanfte Kamerafahrt (ein- und ausgeblendetes Tempo). Nichts steckt ineinander, nichts springt.
- Bilder nur mit `node fuehrerschein/test.mjs …` machen (wartet selbst auf die Grafikkarte, nie zwei Browser zugleich). Der Server auf Port 8780 läuft schon.

## Stil 1 „Nachtfahrt über die Karte“ (`fuehrerschein_1_nachtfahrt`, three.js)

Der Führerschein ist eine riesige Landschaft bei Nacht. Die Kamera fliegt tief über den Aufdruck, kleine realistische Autos mit Scheinwerfern fahren zwischen den erhabenen Buchstaben hindurch wie durch Straßen, das Hologramm schimmert, wenn das Licht darüberstreicht. Ein Lichtkegel von oben findet die letzte 5. Die Buchstaben dürfen hier wirklich erhaben sein (Geometrie, schwarz glänzend). Fahrzeugmodelle: `zeichen3/src/wagen_modell.js`, `zeichen3/src/laster_modell.js` und deren Einsatz in `zeichen3/src/`.

## Stil 2 „Verkehrskontrolle“ (`fuehrerschein_2_kontrolle`, three.js, fotorealistisch)

Nacht, leichter Regen. Der Führerschein liegt auf der nassen dunklen Motorhaube, im Hintergrund unscharf Blaulicht und Straßenlichter. Eine Taschenlampe wandert über die Karte und bleibt auf der letzten 5 stehen. Auf der Karte stehen feine Wassertropfen, die das Licht brechen; ein Tropfen rutscht weg. Makroaufnahme mit sehr geringer Tiefenschärfe, Spiegelung von Blaulicht im Lack und im Klarlack der Karte. Belichtung durch viele Teilbilder wie in `steuern_popup/src/szene.js` oder `zeichen/src/werk.js`.

## Stil 3 „2D-Motion“ (`fuehrerschein_3_motion`, HTML/SVG/Canvas ohne 3D-Kamera)

Heller, klarer Look wie die virale Kalender-App (`urlaub2027/`, `stiltests/urlaub_5_app.*`), aber eigenständig. Der Führerschein liegt flach und gestochen scharf mit weichem Schatten im Bild. Er schiebt sich heran, alles außer Feld 5 wird ruhig zurückgenommen, die Nummer hebt sich wie ausgestanzt heraus und wird groß, ihre vier Teile (Behörde, laufende Nummer, Prüfziffer, Ausfertigung) fächern sich auf, die letzte 5 bleibt allein groß stehen. Daneben oder darunter entstehen fünf Karten hintereinander als Andeutung. Ruhiges Tempo: nur eine Hauptbewegung zugleich, Umbauten 0,7 bis 1,15 s.

# Runde 2: Vorschau der ganzen ersten Frage (02.01.2027, der Nutzer möchte von allen drei Stilen eine Vorschau)

Länge 8,6 s, 25 Bilder/s, Takt ist Toms Aufnahme `fuehrerschein/voice/probe_take2.mp3` (Wortzeiten in `voice/probe_worte.json`):

| Zeit | Tom | Bild |
|---|---|---|
| 0 bis 0,9 | Diese eine | Bild 0 ist sofort stark: Man erkennt die ganze Karte als Führerschein (Kopf „FÜHRERSCHEIN“, Europafeld, MUSTER), die letzte 5 ist schon beleuchtet oder markiert, und es bewegt sich bereits etwas |
| 0,96 bis 1,9 | Ziffer verrät, | die Bewegung zur Ziffer, ruhig und weich |
| 1,9 bis 4,2 | wie oft dein Führerschein schon neu gemacht wurde. | die 5 groß, scharf und gut lesbar; drumherum lebt die Szene des jeweiligen Stils |
| 4,2 bis 5,0 | (Pause) | ruhig, kurzer Spannungsmoment |
| 5,0 bis 6,16 | Steht hier eine Fünf, | die 5 leuchtet bei „Fünf“ (5,6) auf |
| 6,2 bis 8,1 | ist das schon deine fünfte Karte. | Auflösung mit Action: Die früheren Karten kommen nacheinander ins Bild (etwa 6,2 / 6,5 / 6,8 / 7,1, die fünfte sitzt auf „fünfte“ 7,04 bis 7,4) und liegen versetzt, sodass man die Endziffern 1, 2, 3, 4, 5 als Treppe oder Fächer lesen kann |
| 8,1 bis 8,6 | | Endbild steht ruhig |

- Frühere Karten über `daten: {nr: 'B072RRE2I51', a4: …}` bis `…I54`, mit älteren Ausstellungsdaten (zum Beispiel 14.06.99, 03.05.06, 11.09.13, 08.03.19; Karten vor dem 19.01.2013 haben kein Ablaufdatum, dort `b4: ''`).
- Text: Quizleiste mit den Ziffern 1 bis 6, erstes Feld aktiv. Titel „Was verrät|diese Ziffer?“ bis 5,2, ab etwa 7,0 „Deine fünfte|Karte!“. Untertitel genau nach Tom in drei Teilen: „Diese eine Ziffer verrät, wie oft dein Führerschein“, „schon neu gemacht wurde.“, „Steht hier eine Fünf, ist das schon deine fünfte Karte.“ Quelle wie bisher.
- Die Karte wurde verfeinert (`karte.js`: schlankere Schrift mit offener Null aus Anonymous Pro 400, feinere Linien in drei Lagen, dünnere Unterschrift, kleineres Lenkrad im Hologramm, die 95 ist weg). Eigene Ersatzlösungen dafür (Linienraster im Shader, ausgelassene Unterschrift, Umrisse aus der alten fetten Schrift) entsprechend zurückbauen oder anpassen.
- Geräusche: `stiltests/fuehrerschein_<n>_ereignisse.json` = `[[Sekunde, Name, dB unter der Stimme], …]`, nur auf sichtbare Bewegungen, höchstens zehn. Namen: `schub` (Karte schiebt sich lang, 1 s), `leg`, `schnell` (kurz), `hand`, `setz` (Karte landet), `klick` (Taschenlampe an), `funk` (Polizeifunk, 1 s), dazu als Grundgeräusch `regen` und `auto` (Auto auf nasser Straße). Übliche Pegel: Aktionen -8 bis -11, Grundgeräusch -16 bis -20.
- Blaulicht höchstens einmal je Sekunde und weich, kein Blitzen.
