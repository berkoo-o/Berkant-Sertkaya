# „32 Fahnen“, Fassung 2: Bauanleitung

63,27 s = 3164 Bilder bei 50 Bildern/s, nahtlose Schleife, 1080 × 1920, Three.js 0.170. Was zu sehen sein soll, steht in `REGIE.md`, hier steht, wie man es baut. Welt: x nach rechts, y vom Betrachter weg, z nach oben, Meter.

## Befehle

- Server: `node kit/server.mjs` (läuft meist schon), Seite `http://localhost:8780/nato_fahnen2/video.html`
- Schalter: `?t=<s>`, `?n=<Teilbilder>`, `?k=<Maßstab>`, `?ohne` (ohne Text), `?spiel` (abspielen, dazu etwa `&n=3&k=0.3`), `?nur=a` (nur Teil A laden, die anderen durch eine leere Kamera ersetzen: startet schneller, und Fehler in fremden Teilen stören nicht)
- Bilder: `node nato_fahnen2/film.mjs <aus.jpg> "0,5,9" 24 360 8 '&nur=a'` (Zeiten oder `von:bis:schritt`, Teilbilder, Breite je Bild, Spalten, Zusatz). Breite `einzeln` legt volle Bilder in den Ordner `<aus>`
- Etwas ausprobieren, ohne den Film anzufassen: `node nato_fahnen2/blick.mjs <aus.jpg> "0.5,5" 32 <skript.js> 500`. Das Skript bekommt `M` (alle Module des Gerüsts), `V, mi, weich, cl`, holt Modelle mit `const {jet} = await lade('jet')` und endet mit `return {kam: t => Lage, ereignisse: t => {}, bewegt: tt => {}}`
- Kamera und Naht nachrechnen: `node nato_fahnen2/naht.mjs <ordner> [nurkamera]` nennt die schnellsten Stellen, die größten Rucke und den Bildabstand an der Naht
- Zeiten ohne Browser lesen (Ton): `node -e "import('./nato_fahnen2/src/zeit.js').then(m => console.log(JSON.stringify(m.T)))"`
- Stoff neu rechnen: `node nato_fahnen2/stoff.mjs 5.7 nurEH` (Einholen und Hissen, 25 s) oder ohne `nurEH` alles. Nötig nur nach Änderungen an `src/tuch.js`; die Uhrzeiten in `zeit.js` darf man frei verschieben
- Rendern erst nach dem „Go“: `node render-pc.mjs nato_fahnen2`, Einstellungen in `render.json` (n = 96; wird ein Bild langsamer als 1,3 s, auf 80 oder 64 gehen)

Der erste Aufbau dauert 12 bis 20 s (Grafikkarte übersetzt), das erste Bild mit einem neuen Modell noch einmal einige Sekunden. Die 404-Meldung (Favicon) ist harmlos.

## Ein Teil (`teil_a.js`, `teil_b.js`, `teil_c.js`)

```js
import {V, mi, weich, cl, leih, zeige, blende} from './kern.js';
import {fahrt, folge, umkreise, mische} from './kamera.js';
import {panzer} from './panzer.js';
import {T} from './zeit_b.js'; export {T};          // Zeiten stehen in zeit_*.js: nur Zahlen, sprechende Namen, der Ton liest sie

const pz = leih(panzer({land: 'Deutschland'}));      // einmal oben bauen, mit leih() anmelden

export const kam = t => ({pos: [3, -9, 1.6], ziel: [0, 0, 3], br: 1200});
export function ereignisse(t) {                      // einmal je Bild: wer ist da, Licht, Zähler, Texturen
  zeige(pz, t > 40 && t < 45);
}
export function bewegt(tt) {                         // je Teilbild (96-mal je Bild): Lage von allem, was sich bewegt
  if (tt > 40 && tt < 45) pz.g.position.set(mi(-8, 0, weich(40.2, 41.9, tt)), -4, 0);
}
export function weg() {}                             // läuft, solange der Teil nicht zu sehen ist
```

- **Zeit:** Jeder Teil sieht seine eigene, durchlaufende Zeit. A bekommt −1,2 bis 23,6, B 21,2 bis 44,4, C 42,0 bis 64,47. Nach der Naht (63,27) läuft C weiter, vor 0 läuft A schon; niemand muss umrechnen.
- **Übergabe:** Bei 22,4 und 43,2 s und an der Naht mischt `kamera.js` in 0,9 s weich von einer Kamera zur anderen (Ort, Blick, Neigung, Brennweite, Schärfe, Licht). Beide `kam` müssen dort also schon oder noch Sinnvolles liefern und dürfen nicht auf verschiedenen Seiten eines Gegenstands stehen, sonst fährt die Mischung hindurch. In den letzten 0,45 s vor der Naht soll C dieselbe Lage liefern wie A bei `t - L` (die Vorlage in `teil_c.js` holt sich dafür `kam` aus Teil A).
- **Grundzustand:** Vor jedem Bild ist alles aus: nichts Verliehenes sichtbar, keine Bänder, kein Licht am Mast, keine Gischt, keine Lampen, Zähler und Zifferblatt weg, Reichstag weg. Ein Teil schaltet in jedem Bild wieder ein, was er braucht. Es bleibt also nie etwas stehen, und nichts muss ausgeschaltet werden.
- **`leih(ding)`** gehört an jedes Modell, das nicht immer da ist. Ohne `leih` steht es auch in den anderen Teilen herum, weil deren Bilder die eigene Funktion nie aufrufen. Ding = Object3D oder Baukasten mit `.g` oder `.gruppe`; hat er `aus()`, wird das mit aufgerufen.
- **Gemeinsame Modelle:** `const pz = gemeinsam('panzerDE', () => panzer({…}))` baut nur einmal, egal welcher Teil zuerst fragt (gleicher Name, gleiche Einstellungen). An den Übergaben sind zwei Teile zugleich aktiv: Der Teil, in dessen Abschnitt `t` liegt, läuft zuletzt und gewinnt. Deshalb die Lage **nur setzen, wenn man das Ding selbst zeigt**. Wollen beide es im selben Fenster an verschiedenen Orten zeigen, braucht jeder ein eigenes Stück.
- **`blende(ding, u)`** blendet weich ein und aus, ohne Durchsicht: Das Ding fehlt in einem Teil der Teilbilder. **`ohneSpiegel(ding)`** lässt es in der Spiegelung weg.
- Ein Fehler in einem Teil legt nur diesen lahm (Meldung in der Konsole, `film.mjs` gibt sie aus). Fehler nach dem Laden werden je Teil nur einmal gemeldet.

## Kamera (`kamera.js`)

Lage = `{pos, ziel}` oder `{pos, gier, pit}`, alles andere wahlweise:

| Name | Bedeutung | Grundwert |
|---|---|---|
| `roll` | Querneigung in Grad, + = Kamera kippt nach rechts wie ein Flugzeug in der Rechtskurve | 0 |
| `br` | Brennweite in Pixeln: 900 bis 1300 Weitwinkel, 1883 normal, 3000 Tele | 1883 |
| `bei: [px, py]` | Bildstelle, an der `ziel` erscheint | 540, 960 |
| `yh` | Bildzeile des Horizonts bei `pit` 0 (Shift, Masten bleiben senkrecht) | 960 |
| `D` | Schärfeebene in Metern | Abstand zum Ziel |
| `un` | Unschärfe des fernen Hintergrunds in Pixeln | 6 |
| `hell` | Belichtung | 1 |
| `weit`, `c` | halbe Breite und Mitte des Schattenbereichs | aus `D`, Zielpunkt |
| `nebel` | Dunst je Meter: Platz 0,0045 bis 0,0065, Flugplatz 0,003 bis 0,004, über den Wolken 0,00085 | 0,0055 |
| `az`, `el`, `glut` | Sonne: Grad links von +y, Höhe, Schein um die Sonne | `SAZ0` 39, `SEL0` 15,4, 1 |
| `kappe` | hellster Wert eines Teilbilds; bei Makro mit blankem Metall 2 bis 3, sonst flimmern Glanzpunkte in der Unschärfe | 9 |
| `spiegel: false` | kein Spiegelbild rechnen (spart fast die Hälfte, wenn kein nasser Boden im Bild ist; über 70 m Höhe von selbst) | an |

Hilfen, alle geben `t ⇒ …` oder eine Lage zurück:

- `fahrt([[17.4, {pos: […], ziel: […], br: 1200}], [19.3, {…}]], 0.3)` ist der Normalfall: ganze Lagen als Stützpunkte, jede Größe läuft weich und ohne Überschwingen nur durch die Punkte, in denen sie steht. Die zweite Zahl rundet Tempo und Beschleunigung über ± 0,3 s.
- `bahn([[t, x, y, z], …], 0.25)` → Vector3, `glatt(f, b)` rundet eine Zahl über ± b Sekunden, `kurve([[t, wert], …])` aus `kern.js`. Vor dem ersten und nach dem letzten Punkt stehen alle still, also 1 s früher anfangen und später enden lassen.
- `folge(objekt, [x, y, z], {ziel: [x, y, z], ruhig: 0.3, rollen: 0.35, br: 1200, un: 5})`: Begleitkamera. `objekt` = t ⇒ `{pos | p, dreh | q}` (etwa `t => fluglage(kurve, t)` aus `jet.js`), Versatz und Ziel in den Achsen des Objekts; beide dürfen auch Funktionen von t sein. `ruhig` mittelt das Zittern weg, `rollen` = Anteil der Querneigung.
- `umkreise(mitte, radius, hoehe, winkel, {…})`: winkel 0 = von vorn (Blick nach +y), 90 = von rechts; `mische(A, B, u)`; `auf({z, px, py, D, g, p, br})` setzt Punkt z an eine Bildstelle; `still({z, px, fuss, D, h, g, br})` hält Masten senkrecht; `bildort(lage, punkt)` rechnet nach, wo ein Punkt im Bild liegt.
- Weitwinkel dicht am Boden: `un` 1,5 bis 3 nehmen und `D` nah wählen, sonst verschwimmt der Boden vor der Kamera zu Sand.

## Gerüst: was fertig da ist

**Flaggen (`fahnen.js`, Zeiten in `G` in `zeit.js`)** laufen von selbst: deutsche Flagge am Ringmast oben bis 17,55, in 6 Zügen eingeholt bis 19,30, danach liegt der Stoff als Bündel im Arm, ab 19,75 fort, 61,05 bis 62,55 als Rücklauf wieder hoch. Europaplatz: Bündel ab 21,9, gehisst 23,1 bis 24,6, ab 29,2 fort (dann muss die Kamera weg sein). Beitritte 10,4 bis 12,8, umgeschaltet auf 1949 bei 8,6 s; dann darf der Ring nicht im Bild sein. Dasselbe gilt für das Bündel, das ab 60,8 s wieder am Ringmast liegt.
- `ARM` in `tuch.js` = Mitte des Bündels vom Mast aus: 0,66 m rechts, 0,05 m davor, 1,20 m hoch, Bündel rund 0,5 m breit. Dort gehören die Arme des zweiten Soldaten hin (er steht rechts neben dem Sockel, Sockel 1,02 × 1,02 × 0,24 m).
- `griff(u)` in `tuch.js` → `{nr, r}`: welcher der 6 Züge läuft und wie weit, u = Anteil von `flaggeEin` oder `euroHoch`; `hoeheDE(t)` = Höhe der oberen Ecke. Die Leine läuft bei x + 0,1 am Mast.
- `windstoss(t0, stärke, richtung, {front: [x, y, m/s], dauer, nur: f => …})` einmal oben im Teil aufrufen: Alle Flaggen schlagen um und schwingen nach. Richtung in Grad, in die geweht wird (0 = +x, −90 = zur Kamera). `front` lässt die Böe als Welle von einem Punkt aus über den Ring laufen.
- `steuere(fahne('Polen'), t => ({da: true, z: 6.72, e: 1, ort: [x, y, z]}) | null)` übernimmt eine Flagge ganz.
- Zwischen 60,4 und 62,6 s wehen alle Flaggen rückwärts (`G.rueck`), danach geht die Runde wieder auf.

**Platz (`platz.js`, `boden.js`)**: `ort(i)` = Mast i (−16 … 15, 0 = Deutschland), `land('USA')`, `PO` alle 32, `EP` die zwei Masten am Europaplatz (−15 | −11, −9), `APPELL` Mitte und Radius des Appellplatzes. Der Stein reicht x ± 48, y −32 bis 72, danach kommt Wiese, ab 82 m Wald mit Lücken für Flugplatz und Reichstag (`FREI`).
- `mastlicht((mast, nr) => [r, g, b] | null, (mast) => … Europaplatz)`: Licht am Mastfuß
- `natoBand({zu, riss, um, hell, welle, kraft})`: goldenes Band durch alle Masten, reißt mit `riss` am deutschen Mast auf und schließt sich mit `um` daran vorbei; `euBand(u)`: blauer Bogen vor den zwei Europamasten, `EUBOGEN(u)` = Punkt darauf
- `zeigeJahr(t, da)` Zähler zu den Beitritten, `uhrPhase(da, u)` Zifferblatt mit 12 Monaten um (0, 25), 12 liegt hinten, `zeigerWinkel(u)` = Drehung um z für ein Rohr, das bei 0 nach +y zeigt
- `weg.zeig(1)` Messingweg Berlin, Brüssel, Washington (`ORT`, y = −1,5); `einlage({x, y, z, w, h, px, mal})` eigene Schrift im Boden, auf der Landebahn mit z knapp darüber; danach `.zeig(da)` oder `.setze(da, [von, bis, weich, stärke])` für laufendes Licht
- `pfuetze(x, y, r, k)`, `bodenboe(nr 0 … 2, x, y, r, stärke)`: Wind peitscht das Wasser auf (Jet, Rotor)

**Schreiben (`brief.js`)**: `zeige(brief, …)` und `stelleBrief(ort, [rx, ry, rz] | Quaternion, {biege, wehe, t})`. 62 × 42 cm, Vorderseite +z, Schrift nach +y.

**Reichstag (`reichstag.js`)**: `zeige(reichstag, …)`, Kuppel bei `KUPPEL` (Radius `KUPPELR` 6,7 m, Höhe `KUPPELH` 8 m), `saalLicht(u)` Plenarsaal unter dem Glas, `fensterLicht(winkel, breite, kraft, überall)` Lichtstreif wandert ums Gebäude (0 = Front).

**Münzen (`muenzen.js`)**: `muenzsatz(n, {fein, mass})` → `{gruppe, setze(i, ort, q), setzeM(i, matrix), weg(i), fertig()}`. `fein` für die zehn in Nahaufnahme, sonst 208 Dreiecke je Münze für den Haufen. Mit `leih()` anmelden. Ein Euro = 23,25 × 2,33 mm mal `mass`; beide Sätze mit demselben `mass`.

**Zehnerstapel und Münzberg (`haufen.js`)**: `zeige(haufen, …)` in `ereignisse`, `haufenSetzen(tt)` in `bewegt`; beides gilt für jede Zeit ab 34,5 s, ab 44,0 s liegt alles still. `STAPEL`, `BERG` = Orte. Neu rechnen mit `node nato_fahnen2/muenzphysik.mjs 7` (1,5 min, schreibt `modelle/muenzfall.bin`; Ort von Stapel, Berg und Panzer, Zeitfaktor und Form des Bergs stehen oben im Skript). Das Ergebnis reagiert empfindlich auf jede Änderung, danach also immer ein Bild bei 43,0 s ansehen. Große Landesflaggen auf Hubschrauber und Transportflugzeug legt `aufkleben()` in `teil_b.js` an.

**Himmel, Wolken (`kern.js`, `wolken.js`)**: Der Himmel wird je Bild einmal aus Raumwolken gemalt, zieht langsam auf einer geschlossenen Runde und im Zeitraffer (10,2 bis 13,6) schneller. Das Wolkenmeer (z 88 bis 130) kommt ab 40 m Kamerahöhe von selbst; `meer(u)` legt es fest, `bank(nr 0 … 3, [x, y, z], [rx, ry, rz], dichte)` setzt einzelne Bänke zum Durchfliegen (Halbachsen etwa 70, 45, 15 m), `drift(x, y)` verschiebt die Form. Aufruf in `ereignisse` oder `bewegt`.

**Gischt, Staub, Lampen (`gischt.js`)**: 
```js
const spritz = gischt({n: 1400, art: 'gischt', breite: [7, 3, .1]});     // auch 'staub', 'qualm', 'laub'; weitere Werte: groesse, dauer, hoch, dichte, tempo über v
spritz.setze(tt, sog(jetlage));                                          // in bewegt; Quelle = Funktion der Zeit, weil die Teilchen ihre Herkunft kennen müssen
rotor.setze(tt, abwind(helilage));                                       // rotor = gischt({n: 1500, radial: 9, breite: [4, 4, .2]})
kette.setze(tt, s => ({p: [x(s), y, .1], v: [-1.6, 0, .5], k: 1}));      // Staub hinter der Kette
const li = lampen(12); li.setze(i, ort, richtung, kraft, {laenge: 14, winkel: 9}); li.fertig();
schweb(1);                                                               // in ereignisse: leuchtender Staub in der Luft
```

## Modelle der anderen

Kopf der Dateien `jet.js`, `panzer.js`, `flieger.js`, `soldat.js` lesen. Schon geprüft: `jet()` hat die Nase nach −y, rechts ist −x, `fluglage(kurve, t)` liefert `{p, q}` für `stelle()` und für `folge()` (hinter dem Jet ist also +y). `panzer()` zeigt bei Drehung 0 nach +y. Der Flugplatz steht mit der Bahn entlang y bei x = 150.

## Einstieg (Teil A, 0 bis 3,8 s)

`hook.js` spielt am Platz (0 bis `schnittHimmel` und ab `wischJet`), `hook_himmel.js` dazwischen über den Wolken. Beides gibt es nur mit dem Schalter `himmel = true` in `hookZeigen` / `hookSetzen`; Teil C ruft ohne ihn auf und bleibt am Platz. Der deutsche Jet hat Schwarz-Rot-Gold auf den Außenflügeln und am ganzen Seitenleitwerk (`jet.js`, `jFl`), direktes Sonnenlicht wird auf dem Lack gestaucht, damit Farben nicht ausbleichen. Nach dem Wischer fliegt er kameragebunden weiter (`deLage`) und wirft keinen Schatten.

## Stolperfallen

- Nur t zählt: kein Zustand von Bild zu Bild, kein `Math.random`, keine Uhr. Bilder werden in beliebiger Reihenfolge gerechnet.
- In `bewegt` keine Texturen neu malen und nichts anlegen, es läuft 96-mal je Bild.
- Keine neuen Lichter (Punkt-, Spotlicht): Sie verteuern jedes Material und lösen neues Übersetzen aus. Licht = leuchtendes Material, `lampen()`, `mastlicht()`.
- Eigene Materialien mit Rauschen: `RAUSCHT` mit `uniforms.tN = RTEX` nehmen (Textur), nicht `RAUSCH`, das übersetzt unter Windows sehr langsam.
- Sehr schnelle Dinge: Die Verschlusszeit ist 0,012 s (gut 180 Grad). Bei mehr als etwa 60 Pixeln Weg je Bild werden einzelne Teilbilder sichtbar, dann langsamer oder weiter weg.
- Titel weiß bei y 270 bis 560: Dort dunkle Wolken oder Himmel, nichts Helles. Sonne nicht in diesen Bereich stellen.
- Die Sonne steht hinten links (39 Grad links von +y). Blick dorthin = Gegenlicht, Gischt und Staub leuchten; Blick nach rechts hinten = klare Farben.
- `T` flach enthält alle Namen aller Teile; bei gleichen Namen warnt die Konsole, dann `T.a`, `T.b`, `T.c` benutzen.
- Rechenzeit prüfen: `film.mjs` nennt die Millisekunden je Bild. Bei n = 80 sind es ohne Modelle 0,5 bis 0,7 s, mit vier Jets samt Spiegelung 0,7 s, mit vier Jets über dem Wolkenmeer 0,85 s (n = 96: ein Fünftel mehr); solange andere mitrechnen, bis zum Doppelten. Teuer sind Dreiecke (jedes Teilbild zeichnet sie bis zu viermal), deshalb alles außer Sicht mit `zeige(…, false)` weglassen.
