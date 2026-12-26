# Regie „32 Fahnen“, Fassung 2: mit Militär, starker Kamera, viel mehr Handlung

Anlass (Nutzer, 26.12.2026, zur ersten Fassung `nato_fahnen/`): „überarbeite es, passiert zu wenig, Musik ist langweilig, Kamerabewegungen sind schwach. Mehr mit Militär machen/zeigen, und irgendwann verschwindet die Deutschland-Fahne aus irgendeinem Grund.“

Daraus folgt:

1. **In jedem Satz passiert etwas Großes**, das man ohne Ton versteht, dazu eine zweite Bewegung im Hintergrund. Kein Bild steht länger als 0,8 s nur da.
2. **Militär trägt die Geschichte:** Kampfjets in Formation, Panzer, Transportflugzeug, Hubschrauber, Soldatinnen und Soldaten. Jedes Gerät hat eine Aufgabe in der Erzählung, nichts ist nur Deko.
3. **Kamera wie im Kino:** Verfolgung dicht am Objekt, tiefe Flüge knapp über nassem Stein, Kranfahrten, Umkreisungen, Neigung in der Kurve, Wechsel von Weitwinkel (nah dran) zu Tele (weit weg). Schwung am Satzwechsel, danach 0,8 bis 1,5 s, in denen man das Bild lesen kann. Keine Zooms ohne Grund, kein Wackeln, nichts wird so schnell, dass man es nicht mehr erkennt.
4. **Die deutsche Flagge verschwindet nie unerklärt.** Sie hängt vom ersten Bild an sichtbar am Mast (0,0), wird bei „Dann fiele Artikel 5 weg“ vor der Kamera von zwei Soldaten eingeholt, bei „Bleiben würde das Beistandsversprechen der EU“ neben der Europaflagge außerhalb des Rings wieder gehisst, und im Rücklauf am Schluss kehrt sie an ihren alten Platz zurück.

Text, Stimme, Zeiten, Fakten und Verbote bleiben: `../nato/src/zeit.js` (S = Sätze, L = 63,2727 s), `../nato/voice/worte.json`, `../nato/src/ov.js`, `../nato/fakten.md` (Abschnitt „Nicht sagen“ gilt auch für Bilder).

## Verbote

- Keine Schüsse, Explosionen, Trümmer, Verletzten. Keine Bedrohung durch ein erkennbares Land, keine Karte mit Pfeilen aus dem Osten.
- **Kein Militär am oder über dem Reichstag** (sähe nach Putsch aus). Der Reichstag gehört allein dem Schreiben und dem Licht.
- Kein Eisernes Kreuz, keine echten Typenbezeichnungen, keine NATO-Windrose, keine erfundenen Abzeichen. Kennzeichnung nur durch Landesflaggen (kleine Flagge am Leitwerk, am Turm, am Ärmel).
- Figuren gesichtslos (glatte Gesichtsfläche), erwachsen, normal gebaut, moderne Kampfuniform mit Helm. Niemand ähnelt einer echten Person.
- Nicht kindisch: echte Maße, echte Materialien, Gewicht in der Bewegung (Federn, Nachwippen, Gischt, Staub).
- Nichts durchdringt sich, nichts springt, nichts taucht auf, während man hinsieht. „Dafür“ und „Dagegen“ sind gleich lang, gleich hell, gleich aufwendig.

## Welt

x nach rechts, y vom Betrachter weg, z nach oben, Meter. Mast Deutschland (0,0), Ring der 32 Masten als Parabel y = 0,27·x² nach hinten offen (`platz.js`, PO), Masthöhe 6,90.

| Ort | Lage | wofür |
|---|---|---|
| Ring | Masten, i = −16 … 15 | Appell, Bündnis |
| Appellplatz | (0, 25), frei bis Radius 8,5 | Zifferblatt mit Panzer in der Mitte |
| Außenring | je 9 bis 12 m außerhalb der Masten i = ±5, ±9, ±13 | sechs Kettenfahrzeuge verschiedener Länder |
| Schranke | (0, −16), Fahrbahn entlang −y, Balken quer (x) | Raus und Zurück |
| Europaplatz | (−13, −9) | zwei gleich hohe Masten: Europa und Deutschland |
| Reichstag | wie bisher (`reichstag.js`, `RZ`) | nur das Schreiben |
| Flugplatz | um (150, 120), Landebahn mit Randlichtern, Halle, Vorfeld | US-Stützpunkt |
| Himmel | z 120 bis 500, Wolkenmeer bei z ≈ 90 bis 130 | Formation, freier Flug |
| Münzen | `M0` wie bisher | 10 und 1.700 Euro |

## Ablauf (Zeiten sind die Sätze; ±0,2 s erlaubt, der Schlag sitzt auf dem fett gesetzten Wort)

**Teil A, 0 bis 22,4 s**

1. **0,0–3,5 „Was wäre, wenn Deutschland aus der NATO austritt?“** Hook, der stärkste Teil. Bild 0: tiefer Blick auf die wehende deutsche Flagge und die Mastreihe, dahinter kommen vier Jets in enger Formation genau auf die Kamera zu, schon groß. Bis 1,1 s donnern sie direkt über Masten und Kamera hinweg, die Kamera reißt nach oben mit und dreht sich ihnen nach; alle Flaggen schlagen im Sog um, Gischt fegt über den nassen Stein. Auf **„austritt“** (2,35 bis 2,96) kippt der Jet mit schwarz-rot-goldenem Leitwerk zur Seite und zieht mit Kondensstreifen an den Flügelspitzen steil aus der Formation; die Lücke bleibt sichtbar offen.
2. **3,8–6,7 „… ein einziges Schreiben nach Washington genügen.“** Eine Hand im Uniformärmel lässt am deutschen Mast das Schreiben los, der Sog reißt es mit. Verfolgung dicht dahinter, Weitwinkel, in Schräglage zwischen den Masten hindurch über Berlin und Brüssel (Messing im Boden), bis eine zweite Hand mit US-Flagge am Ärmel es auf **„genügen“** aus der Luft greift.
3. **7,3–9,6 „Der Bundestag müsste wohl nicht einmal darüber abstimmen.“** Die Kamera umrundet in einem Bogen die Kuppel des Reichstags, Licht wandert durch die Fenster; auf **„abstimmen“** erlöschen im Plenarsaal unter dem Glas die Lichter bzw. bleiben die Türen zu. Kein Militär.
4. **10,3–14,1 „Trotzdem ist in über 75 Jahren noch nie ein Land ausgetreten.“** Zeitraffer als Kranfahrt rückwärts und nach oben durch den Ring: Jahreszähler im Boden, je Beitritt schießt eine Flagge hoch und eine Figur in Uniform tritt an ihren Mast, die Zahl der Soldaten wächst mit. Auf **„ausgetreten“** salutieren alle 32 gleichzeitig, die Fahrzeuge im Außenring schalten ihre Lichter ein.
5. **15,1–16,8 „Ein Jahr lang bliebe Deutschland noch Mitglied.“** Von oben, langsam kreisend: Auf dem Appellplatz steht der deutsche Panzer mitten auf einem Zifferblatt mit zwölf Monaten. Der Turm dreht sich einmal ganz herum, das Rohr ist der Zeiger, hinter ihm füllt sich der Ring mit Licht. Auf **„Mitglied“** rastet er auf der 12 ein.
6. **17,6–19,3 „Dann fiele Artikel 5 weg:“** Nah am deutschen Mast: Zwei Soldaten holen die Flagge Hand über Hand ein (17,55 bis 19,30), unten nehmen sie den Stoff in die Arme. Das goldene Band am Boden, das alle Masten verbindet, reißt bei Deutschland auf und schließt sich an ihm vorbei.
7. **19,5–22,0 „Ein Angriff auf einen gilt als Angriff auf alle.“** Auf **„einen“** (≈ 20,05) glüht ein Mast rot auf (Ortsname nicht lesbar, ein Rundumlicht, keine Explosion). Tiefer Flug am Außenring entlang: Reihum richten sich alle Türme und Startbehälter in dieselbe Richtung, Scheinwerfer flammen auf, auf **„alle“** steigen zwei Jets im Alarmstart über den Platz. Der deutsche Mast steht leer außerhalb des Lichts.

**Teil B, 22,4 bis 43,2 s**

8. **22,6–25,4 „Bleiben würde das Beistandsversprechen der EU,“** Schwenk zum Europaplatz: Europaflagge und deutsche Flagge werden nebeneinander gehisst (die zwei Soldaten von eben), Soldaten aus Frankreich, Polen, Italien, Spanien, den Niederlanden und Österreich treten in einer Reihe dazu und haken das blaue Band zu.
9. **25,4–26,7 „aber ohne die USA.“** Daneben steht der US-Soldat, macht eine Kehrtwende und geht weg, hinter ihm hebt ein Hubschrauber ab; die Kamera zieht mit dem Hubschrauber hoch und in die Richtung des Flugplatzes (Überleitung in Bewegung).
10. **27,6–28,9 „Und die US-Stützpunkte?“** Hinter dem Hubschrauber her im Tiefflug über die Landebahn: ein großes graues Transportflugzeug rollt mit Landelichtern auf die Kamera zu.
11. **29,4–30,9 „Die wären nicht automatisch weg.“** Es hält mit einem Nicken der Federung, Bremsklötze rutschen vor die Räder, die Heckrampe bleibt zu, US-Soldaten bleiben auf Posten. Kamera taucht unter der Tragfläche durch.
12. **31,3–34,7 „Für sie gilt ein eigener Vertrag mit zwei Jahren Kündigungsfrist.“** Die Randlichter der Landebahn sind die Zeitleiste: Links läuft „NATO: 1 Jahr“ und stoppt nach der halben Strecke, rechts läuft „Stützpunkte: 2 Jahre“ bis zum Ende. Tiefer Flug den Lichtern hinterher, die Beschriftung liegt als große Markierung auf der Bahn. Platz für die Folgen-Blase (31,70 bis 34,30: Spitze x 953, y 942, Blase ab x 798, y 850 bis 935 frei halten).
13. **35,3–39,7 „In die gemeinsamen Kassen der NATO zahlt Deutschland knapp 10 Euro pro Kopf und Jahr.“** Makro: Zehn Euro-Münzen (9-fache Größe, `MASS` in `uebergabe.js`, damit der Haufen später neben dem Panzer bestehen kann) schlagen bei M0 auf den nassen Stein, jede mit Gewicht, Spritzwasser und Nachdrehen; die Kamera kreist dabei dicht um den Stapel. Nichts daneben, was den Maßstab verrät; im Hintergrund unscharf der Ring, zwei Soldaten auf Streife und Fahrzeuglichter, damit hinten immer etwas los ist. Die zehnte sitzt auf **„Euro“**.
14. **40,3–42,8 „Die Bundeswehr kostet rund 1.700.“** Alles bebt, Münzen hüpfen: Der deutsche Panzer rollt ins Bild und bremst, gleichzeitig stürzen 1.690 Münzen herab und häufen sich links neben ihm (Haufen bei M0, etwa 2,5 m breit und 0,9 m hoch, einzelne Münzen rollen bis an die Kette) (vorab mit Rapier gerechnet, Lagen je Bild gespeichert). Die Kamera fliegt rückwärts heraus und zeigt den Zehnerstapel winzig vor Münzberg, Panzer und zwei Jets. Maßstab der Münzen zueinander stimmt: 10 zu 1.700.

**Teil C, 43,2 bis 63,27 s**

15. **43,5–45,4 „Hinaus genügt also ein Schreiben.“** Schranke an der Zufahrt: Der Posten nimmt das Schreiben, der Balken schwingt hoch, der deutsche Panzer rollt knapp an der Kamera vorbei hinaus. Alles leicht und schnell.
16. **45,9–49,3 „Zurück ginge es nur, wenn alle 31 Mitglieder Ja sagen.“** Der Balken fällt mit einem Schlag, der Panzer hat gewendet und bremst davor, Schnauze nickt. Dahinter stehen 31 Soldaten in zwei Reihen; reihum hebt jeder die Hand und an der Schranke geht eine grüne Lampe an, 30 als Welle bis 48,1, dann Pause, dann der letzte auf **„Ja“** (48,77): Der Balken geht auf. Zähler „n von 31“.
17. **50,1–53,0 „Befürworter sagen: Deutschland könnte freier entscheiden.“** Über den Wolken, Morgensonne: Der deutsche Jet allein, Kamera als Begleitflugzeug dicht neben der Kanzel; er rollt einmal um die Längsachse und zieht eine weite freie Kurve, der Kondensstreifen zeichnet sie nach.
18. **53,6–56,5 „Kritiker halten dagegen: Deutschland würde Schutz verlieren.“** Gleiche Kamera, gleiche Sonne: Links und rechts fliegen noch drei Begleiter; sie drehen nacheinander ab, der Himmel um den Jet wird leer.
19. **57,4–60,0 „Drinbleiben oder rausgehen, was wäre dir lieber?“** Der Jet von hinten in der Mitte: links die Formation mit der offenen Lücke („Drinbleiben“), rechts der freie Himmel („Rausgehen“). Er neigt sich erst zur einen, dann gleich weit zur anderen Seite. Beide Wörter gleich groß im Bild.
20. **60,4–63,27 „Und bevor du antwortest, überleg dir:“** Rücklauf: Alles läuft in hohem Tempo rückwärts, der Jet zurück in die Lücke, das Schreiben zurück in die Hand, die Flagge an ihrem Mast wieder hoch; die Kamera stürzt durch die Wolken zurück zum Platz. Ab 62,6 s normales Tempo, die vier Jets kommen wieder auf die Kamera zu, Bild 3163 schließt nahtlos an Bild 0 an (Lage und Tempo von Kamera, Jets, Flaggen, Gischt).

## Look

Weiter die 32 Fahnen im Morgenlicht auf nassem Stein, aber kräftiger als in Fassung 1: tief stehende goldene Sonne, dramatische Wolken mit hellen Kanten, dunklere Schatten, weniger grauer Dunst, Glanz und Spiegelungen im Wasser, Gischt und Staub im Gegenlicht, warme Scheinwerfer. Titel bleibt lesbar (weiß, y 270 bis 560). Wichtige Handlung zwischen y 480 und 1370, x 60 bis 1020.

## Technik

Ein Bild ist das Mittel aus n Teilbildern (`video.js`, `bild`), dazu die ebene Spiegelung. Alles hängt nur von t ab (`setT`, `renderFrame`), kein Zustand von Bild zu Bild, kein `Math.random`, keine Uhr. Was sich schnell bewegt, wird je Teilbild mit der Zeit `tt` gestellt (Bewegungsunschärfe).

| Datei | gehört | Inhalt |
|---|---|---|
| `src/kern.js`, `platz.js`, `fahnen.js`, `boden.js`, `flaggen.js`, `tuch.js`, `stoff.mjs` | Gerüst | wie Fassung 1, erweitert |
| `src/kamera.js`, `src/video.js`, `src/zeit.js` | Gerüst | setzt die Teile zusammen |
| `src/jet.js` | Modellbau | Kampfjet, Nachbrenner, Randwirbel, Kondensstreifen |
| `src/panzer.js` | Modellbau | Panzer mit Turm und Rohr, Startfahrzeug, Schranke |
| `src/flieger.js` | Modellbau | Transportflugzeug, Hubschrauber, Halle, Landebahn |
| `src/soldat.js` | Modellbau | Soldaten: nah und als Truppe |
| `src/teil_a.js`, `teil_b.js`, `teil_c.js` | je ein Szenenbauer | Zeiten, Kamera und Ereignisse seines Abschnitts |

**Schnittstelle eines Teils** (`teil_a.js` usw.):

```js
export const T = {...};                 // alle sichtbaren Bewegungen des Teils mit sprechenden Namen, daraus liest der Ton
export const kam = t => Lage;           // Kamera, auch 1,2 s vor und nach dem eigenen Abschnitt sinnvoll definiert (Übergabe wird zentral gemischt)
export const ereignisse = t => {};      // einmal je Bild: Sichtbarkeit, Licht, Zähler, Texturen
export const bewegt = tt => {};         // je Teilbild: Lage von allem, was sich schnell bewegt
```

Lage der Kamera: `{pos, ziel}` oder `{pos, gier, pit}`, dazu `roll` (Grad), `br` (Brennweite in Pixeln, 1883 = bisher, Weitwinkel ab etwa 900), `yh` (Shift), `D` (Schärfe), `un` (Unschärfe), `hell`, `weit` und `c` (Schattenbereich), `nebel`.

**Rechenbudget:** höchstens 1,3 s je Bild bei n = 96 und 1080 × 1920 auf der GTX 1060, sichtbar höchstens rund 1,5 Millionen Dreiecke. Jet ≤ 45.000, Panzer ≤ 70.000, Transportflugzeug ≤ 60.000, Hubschrauber ≤ 40.000, Soldat nah ≤ 14.000 und in der Truppe ≤ 3.500 Dreiecke. Was außer Sicht ist, `visible = false`.


## Übergänge (nachgetragen)

- Die Lagen und Orte an den Grenzen A|B (22,4 s) und B|C (43,2 s) stehen fest in `src/uebergabe.js`.
- **Wischer statt Rasen:** Wo die Kamera weit springen muss (Washington → Reichstag, Reichstag → Ring, Europaplatz → Flugplatz, Flugplatz → Münzen, Schranke hinaus → zurück, Boden → Himmel und zurück), füllt für 3 bis 6 Bilder ein bewegtes Ding aus der Szene das ganze Bild (das Schreiben direkt vor der Linse, eine schlagende Flagge, Rumpf oder Tragfläche, die Panzerseite dicht vor der Kamera, eine Wolkenbank). Genau dahinter wird umgeschaltet, das Ding gleitet auf der anderen Seite in gleicher Richtung und gleichem Tempo weiter. Kein sichtbares Hetzen über leere Wiese, kein Schwarz, keine Überblendung.
- Reihenfolge an der Schranke: 43,5 fliegt die Kamera rückwärts über den geschlossenen Balken hinaus und sinkt tief, der Balken schwingt auf, der Panzer rollt hindurch und so dicht an der Linse vorbei, dass seine Seite das Bild füllt (Wischer um 45,5). Danach blickt die Kamera von außen über den gewendeten, bremsenden Panzer auf den fallenden Balken und die 31 Soldaten dahinter.
