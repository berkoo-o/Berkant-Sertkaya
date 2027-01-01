# Geräusche „Was wäre, wenn nur Männer ab 45 gewählt hätten?“ (nur YouTube)

Stand: 26.12.2026. Mischung mit `python maenner45/audio_maenner45.py` (mit `-v` samt Prüfwerten und Ablaufplan, rund 30 Sekunden Rechenzeit). Ausgabe `mix_maenner45_music.flac` (mit Musik) und `mix_maenner45_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 2.932.364 Samples (61,091 s = 28 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel höchstens −1,5 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife. Die Stiltests mischt weiter `ton_test.py`.

**Zeiten:** Das Skript liest beim Start alle Zeitpunkte aus `src/zeit.js` (`T`, `L`). Wird dort etwas verschoben, genügt ein neuer Lauf; nur die Taktfolgen der Musik (Tabelle `MUSIK`) stehen fest. Schläge sitzen auf dem Bild selbst: Die Schalter im Hook liegen genau dort, wo die laufende Lichtkante eine Reihe der Frauen oder eine Spalte der Jüngeren verlässt, der Regler rastet 0,03 s vor dem Ende seiner Fahrt (dort blitzt er auf), ein Balken landet, wenn er 95 Prozent seines Weges geschafft hat, und ein Luftzug ist dort am lautesten, wo die Bewegung am schnellsten ist.

**Alle Parteien klingen gleich:** dieselben Aufnahmen und dieselbe Lage der Klänge, nur die Höhe des Balkens stimmt den Landeton etwas tiefer oder höher. Die Punkte bei 45 bis 59 haben denselben Ton, weil sie fast gleich hoch liegen, und die 41 und die 14 landen mit demselben Schlag. Die vier Lichttöne der Felder (G, B, D, G) steigen nur in der Reihenfolge des Aufleuchtens.

**Schere:** Ein gestrichener Saitenton (darüber leise ein gestrichenes Wasserinstrument) beginnt auf G und teilt sich mit den Linien im Bild: Der eine Ton steigt eine Quarte zum C, der andere sinkt eine Quinte zum C darunter. Beide wandern mit den Linien von links nach rechts.

**Stimme:** Tom Magic (ElevenLabs, eleven_v4), `voice/stimme.flac` ab t = 0 unverändert, nur Pegel und Mischkette.

**Musik (seit 26.12.2026):** „Star Voyage“ (Out To The World, Epidemic Sound, 126 BPM, 32 Takte je Schleife, ID 5d07b7a6-273f-48ea-b370-c32ad6edcb22, Datei `sfx/ES_Star Voyage - Out To The World.wav`, laden mit `node kit/epidemic.mjs music <ID> maenner45/sfx`). Ein ruhiger, gezupft klingender Synthesizer-Puls ohne Gesang, ohne Aufbau und ohne scharfe Höhen. Das Tempo ist um 0,23 Prozent auf 125,71 BPM gezogen, damit 32 Takte genau in die Schleife passen. Dazu liegt das Stück einen Halbton höher (`rubberband`, Tempo und Tonhöhe unabhängig): In B-Dur sind die Lichttöne G, B, D und der Saitenton von G nach C leitereigen, in der Originallage lägen sie im Halbton neben der Musik.

Ausschnitt (Takte ab 0 gezählt, ein Takt dauert 1,909 s, verwendet werden die Takte 4 bis 33, also 0:07 bis 1:05 der Aufnahme): 6 bis 11 ohne Schlag unter Hook und Stimmzettel, 20 bis 23 mit weichem Schlag ab 11,45 s (der Balken der Union landet), 8 und 9 ohne Schlag ab 19,09 s („Und wer lag bei Männern unter 45 vorn?“), 26 bis 33 ab 22,91 s, 10 und 11 ohne Schlag ab 38,18 s (drei Felder gehen aus), 20 bis 27 ab 42,00 s („45 bis 59“ rastet ein) durch die Schere, 4 und 5 ohne Schlag ab 57,27 s. Die Aufnahme ist in Phrasen von acht Takten gebaut, und jeder Schnitt springt auf dieselbe Stelle der Phrase; Takt 5 führt in der Aufnahme direkt in Takt 6, die Naht des Videos ist also kein Schnitt. Über 250 Hz liegt die Musik 22 dB unter der Stimme, der Sub-Bass ist um 8 dB abgesenkt, dazu sanftes Ausweichen um bis zu 5 dB.

**Andere Musik als Hörprobe:** `python maenner45/audio_maenner45.py --musik=<name>` schreibt `mix_maenner45_music_<name>.flac`, die fertige Mischung bleibt dabei unberührt.

| Name | Stück | ID | Im Film |
|---|---|---|---|
| `star` (Vorgabe) | Star Voyage, Out To The World, 126 BPM | 5d07b7a6-273f-48ea-b370-c32ad6edcb22 | 32 Takte, −0,23 %, einen Halbton höher |
| `hyper` (zweite Wahl) | Hyperthymesia, Frank Jonsson, 95 BPM | a93646f6-149c-3e70-bfe5-ca7341f3c6b7 | Takte 20 bis 43 am Stück (ab 0:51), −0,75 %, einen Halbton tiefer |
| `signal` | Signal Containment, Out To The World, 126 BPM | 31aa51c4-5fcd-4560-9ea6-39145cdc0e13 | Takte 8 bis 31 und 40 bis 47, −0,23 %, zwei Halbtöne höher |
| `displaced` (bis 26.12.2026) | Displaced, Robert Ruth, 110 BPM, Datei `ohnesteuern/sfx/musik.48k.wav` | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | 28 Takte: 19 bis 27, 22, 23, 28 bis 34, 39 bis 46, 17, 18 |

Geladen und nach der Messung verworfen: „Computer Wiz“ (Marten Moses, ID 838ded4c-3187-3285-ba74-da2a36329eee, zu dunkel) und „Singularity“ (Lagua Vesa, ID 5c6c8e7f-5f91-32e2-b7a1-6c0092b393d8, baut sich ständig auf).

**Lautstärken:** Im Einstieg (bis 2,46 s) liegen die Geräusche höchstens 7 dB unter Tom, danach je Wort mindestens 11 dB. Im Sprachband (500 bis 4000 Hz) weichen sie Wort für Wort aus und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, deshalb bleibt der Einstieg kräftig. Fast alle schweren Schläge liegen in Wortpausen oder auf dem gesprochenen Wort, zu dem sie gehören.

**Alle Geräusche stammen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Gestaltete Klänge der Bibliothek sind nur `tief2` und `tief3`, der Rest sind Aufnahmen echter Gegenstände, Instrumente und Bewegungen. Die Dateien liegen nur lokal (`<ordner>/sfx/<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `hebel1` | Mechanical, Lever, Big, Switch, Rattle | e748e2d0-d679-44a2-bef8-d26b0cd758ab | `maenner45` | Hook: Hebel fällt, schweres Einrasten |
| `halle1` | Mechanical, Switch, Light Switch, On, Large, Empty Warehouse, Reverberant 01 | 202b9eb7-1024-4ea6-9e66-da367dfac414 | `maenner45` | Hook: Reihen und Spalten erlöschen; drei Felder gehen aus |
| `halle2` | Mechanical, Switch, Light Switch, On, Large, Empty Warehouse, Reverberant 02 | 62532484-3046-4882-967f-adad3dd119b8 | `maenner45` | Hook: Reihen erlöschen, schweres Einrasten |
| `kipp1` | Mechanical, Switch, Toggle, Big | 2c724d76-8861-42d8-bef4-50284877c552 | `maenner45` | Körper der Schalter, jedes Einrasten der Regler, 41 und 14 |
| `schaltaus1` | Mechanical, Switch, Light Switch, Off, Single | 8fad2b2d-8bb5-48a2-a13d-93d83e15745c | `maenner45` | Jüngere erlöschen, vier Felder, 5-Prozent-Linie |
| `schalt6` | Mechanical, Switch, Light Switch, Flick, Slight Distance x4 | 7da6e97a-bde4-43f3-beb3-648a29b65b07 | `zeichen` | Jüngere erlöschen |
| `raste2` | Mechanical, Click, Metalic Selector, Safe | 0a410370-6326-4052-a0ca-14eea5b515a8 | `neuwahl` | Regler rasten |
| `fader1` | Mechanical, Switch, Vintage Fader Slider | e95c6505-5c34-4e47-94ad-c51148a7efc7 | `maenner45` | Regler gleiten |
| `zupf2` | Stretched, Tight, Long, Pull, Release, Twang 02 | 3286266d-0c20-443a-a04a-915f05af30b2 | `neuwahl` | kurzer tiefer Körper unter Schaltern, Reglern und Punkten |
| `schlag1` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Deep Thud, Sanken 02 | 0e98f18f-de53-4029-b188-163575817bc7 | `zeichen` | Hook: tiefer Schlag je Reihe |
| `tief2` | Designed, Boom, Big, Deep Impact, Sub 02 | 1bf0eb02-aba3-413c-8442-3b6e306db0cb | `neuwahl` | Tiefe unter Hebel, 41 und 14 |
| `tief3` | Designed, Boom, Big, Deep Impact, Sub 01 | 93651508-d567-4cbc-b9e1-6a68550965ba | `neuwahl` | Tiefe unter den Reihen und dem schweren Einrasten |
| `bogenpapier2` | Paper, Handle, Sheet, Fold 01 | 96c562d5-a77f-4882-bc60-6458da96d21a | `maenner45` | Stimmzettel wächst |
| `papierluft` | Swooshes, Swish, Whoosh, Multiple, Paper | 7e438faa-017d-4790-b173-4e12848c5154 | `steuern_popup` | Stimmzettel wächst und fällt |
| `kuli1` | Objects, Writing, Pen, Ballpoint Pen, Write On Paper, Very Short | c9c740fd-2596-4c3d-9e4f-85f28d7c038f | `maenner45` | zwei Kreuze, vier Striche |
| `marker1` | Objects, Writing, Text, Highlight Drag, Marker Highlighter | f26907ce-119c-4de5-b8c1-4c8171f800e2 | `maenner45` | rote Markierung |
| `filzstift1` | Objects, Writing, Marker Pen, Long Strokes On Cardboard Sheet | c47f0472-23ae-46b4-be16-06571a0136e2 | `ohnesteuern` | rote Markierung, zweite Lage |
| `zieh3` | Paper, Friction, Envelope, Slide | a5da9fbb-5b96-4968-8ac5-f7c76c9dfc0a | `zugewandert` | Zettel gleitet in den Schlitz |
| `einwurf1` | Paper, Impact, Letters, Fall On Floor From Letterbox, Internal | 2a950470-4645-4aa1-b7b1-3b1f8dff7dd0 | `maenner45` | Zettel fällt in die Urne |
| `karton2` | Objects, Packaging, Cardboard Sheet, Drop Down On Cardboard Box 01 | 9d27560f-aaad-44e3-88eb-426a085d8bed | `steuern_popup` | Balken landen und fallen, Urne, 41 und 14 |
| `platte2` | Rocks, Impact, Concrete Slab, Drop On Rubble Pile 02 | b63266f0-3a34-42ff-ad47-6433722e18f5 | `ohnesteuern` | leiser Kontakt der Balken, Punkte |
| `dumpf1` | Cloth, Impact, Cotton T Shirt, Touch, Hit, Body, Chest, Deep, Tap | 592c2c17-b7b9-4352-9a26-e3cc3e89e9e7 | `maenner45` | gepolsterte Tiefe der Balken |
| `steinauf1` | Rocks, Impact, Concrete Block, Set Down On Ground 01 | 3aa6f1e7-4fec-4b6a-9f0d-5114ee65d28e | `neuwahl` | 41 und 14 |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | `zeichen` | 5-Prozent-Linie leuchtet auf |
| `glas2` | Glasses, Wine, Crystal, Hit Together 05 | 478019f4-5fa1-4256-9400-ae4d165438d7 | `zeichen` | vier Lichttöne der Felder, zwei Punkte |
| `geige1` | Musical, Stringed, Violin, Rising Low Note | 43e0ee90-b7d9-4ee1-b5c5-14333baba668 | `maenner45` | die Schere geht auf |
| `glasig1` | Musical, Stringed, Waterphone, Bowed Water, Very Glassy | 6a3ae983-5bde-4e2e-a034-0c2d48c5f716 | `maenner45` | die Schere geht auf, zweite Lage |
| `swisch1` | Swooshes, Swish, Fast, Clothy | 0b66a972-0aa7-4886-a1ae-f06cf284d626 | `urlaub2027` | Lichtwelle, Figuren und Balken in Bewegung (leise) |
| `swisch3` | Swooshes, Swish, Swoosh, Short, Fast, Multiple 02 | 1254e51e-8c20-4c63-bc8e-16ecc9c3bd65 | `urlaub2027` | Lichtwelle im Hook |
| `wisch1` | Swooshes, Swish, Cane, Whoosh Through Air, Whip, Fast | 3f1dd139-e30d-4d23-b7af-446f763a33f4 | `urlaub2027` | Figuren gleiten in eine neue Aufstellung |

Geladen, aber im Film nicht verwendet: `bogenpapier1` 5745009f-aa15-422c-900a-98b13cba7088, `fader2` cf58b34f-250d-482b-8aca-e6c025849416, `gestrichen1` 08901f37-b41d-44cf-a11c-4d180918150e, `gestrichen2` 07797d56-66a8-4004-aa63-f181b54114c4, `kipp2` 98c11767-3bec-46ec-a4b6-3efc77d41884, `klopf1` 34c7cff9-a38f-433e-9df1-011fdf7ca2cd, `stift1` 839c9b27-b431-4ee3-aa2a-7d4abb310d4b.

## Ablaufplan (schreibt `audio_maenner45.py -v`)

Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, bevor die Geräusche der Stimme ausweichen. Nicht aufgeführt ist der sehr leise Luftzug beim Wachsen der Balken (`swisch1`, −20 dB).

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,02 | Hook: schwerer Hebel fällt, die Lichtkante läuft los | `hebel1` `kipp1` `tief2` | +1.5 |
| 0,02 | Lichtwelle über die Reihen der Frauen | `swisch1` `swisch3` | -2.0 |
| 0,24 | Reihe 1 der Frauen erlischt | `halle2` `kipp1` `schlag1` `tief3` | +1.5 |
| 0,39 | Reihe 2 der Frauen erlischt | `halle1` `kipp1` `schlag1` `tief3` | +2.0 |
| 0,63 | Reihe 3 der Frauen erlischt | `halle2` `kipp1` `schlag1` `tief3` | +2.5 |
| 1,09 | Regler rastet: nur noch Männer | `hebel1` `raste2` `zupf2` | -0.5 |
| 1,42 | Lichtkante läuft nach rechts über die Jüngeren | `swisch1` `wisch1` | -3.5 |
| 1,56 | Spalte 1 der Jüngeren erlischt | `schalt6` `zupf2` `halle1` | -0.5 |
| 1,65 | Spalte 2 der Jüngeren erlischt | `schaltaus1` `zupf2` `halle1` | -0.3 |
| 1,71 | Spalte 3 der Jüngeren erlischt | `schalt6` `zupf2` `halle1` | -0.1 |
| 1,79 | Spalte 4 der Jüngeren erlischt | `kipp1` `zupf2` `halle1` | +0.1 |
| 1,91 | Spalte 5 der Jüngeren erlischt | `schalt6` `zupf2` `halle1` | +0.3 |
| 2,18 | Spalte 6 der Jüngeren erlischt | `kipp1` `zupf2` `halle1` | +0.5 |
| 2,33 | Schweres Einrasten: Männer ab 45 | `hebel1` `raste2` `halle2` `schlag1` `tief3` | +3.0 |
| 3,42 | Ein Stimmzettel wächst aus einer Figur | `bogenpapier2` `papierluft` | -10.0 |
| 4,82 | Kreuz 1: zwei Striche mit dem Stift | `kuli1` | -10.5 |
| 5,42 | Kreuz 2: zwei Striche mit dem Stift | `kuli1` | -10.5 |
| 6,34 | Roter Marker über der Altersgruppe | `marker1` `filzstift1` | -12.0 |
| 7,50 | Roter Marker unter dem Datum | `marker1` `filzstift1` | -13.0 |
| 9,22 | Der Zettel fällt in den Schlitz der Urne | `papierluft` `zieh3` `einwurf1` `karton2` | -10.0 |
| 11,41 | Balken Union landet | `karton2` `platte2` `dumpf1` | -11.5 |
| 13,55 | Balken AfD landet | `karton2` `platte2` `dumpf1` | -11.5 |
| 15,63 | Balken SPD landet | `karton2` `platte2` `dumpf1` | -11.5 |
| 16,47 | Balken Grüne landet | `karton2` `platte2` `dumpf1` | -13.0 |
| 16,68 | Balken Linke landet unter der Linie | `karton2` `platte2` `dumpf1` | -14.0 |
| 17,26 | Balken FDP landet unter der Linie | `karton2` `platte2` `dumpf1` | -14.0 |
| 17,90 | Balken BSW landet unter der Linie | `karton2` `platte2` `dumpf1` | -14.0 |
| 18,66 | Die 5-Prozent-Linie leuchtet auf | `schaltaus1` `glas1` | -18.0 |
| 20,22 | Die Balken fallen | `swisch1` `karton2` `dumpf1` | -11.5 |
| 21,62 | Regler Alter: unter 45 (gleitet) | `fader1` `swisch1` | -15.0 |
| 22,53 | Regler Alter: unter 45 (rastet) | `kipp1` `raste2` `zupf2` | -10.5 |
| 24,93 | Neue Balken landen: Männer unter 45 | `karton2` `platte2` `dumpf1` | -11.5 |
| 27,22 | Die Balken fallen | `swisch1` `karton2` `dumpf1` | -15.0 |
| 27,22 | Regler Geschlecht: Frauen (gleitet) | `fader1` `swisch1` | -15.0 |
| 28,09 | Regler Geschlecht: Frauen (rastet) | `kipp1` `raste2` `zupf2` | -10.5 |
| 29,33 | Neue Balken landen: Frauen unter 45 | `karton2` `platte2` `dumpf1` | -11.5 |
| 32,02 | Die Balken fallen | `swisch1` `karton2` `dumpf1` | -15.0 |
| 32,02 | Regler Alter: ab 45 (gleitet) | `fader1` `swisch1` | -15.0 |
| 32,87 | Regler Alter: ab 45 (rastet) | `kipp1` `raste2` `zupf2` | -10.5 |
| 33,73 | Neue Balken landen: Frauen ab 45 | `karton2` `platte2` `dumpf1` | -11.5 |
| 35,06 | Die Balken fallen | `swisch1` `karton2` `dumpf1` | -15.0 |
| 35,06 | Vier Felder schieben sich auf | `wisch1` `swisch1` | -13.0 |
| 36,08 | Feld 1 leuchtet auf | `glas2` `schaltaus1` `zupf2` | -10.5 |
| 36,34 | Feld 2 leuchtet auf | `glas2` `schaltaus1` `zupf2` | -10.5 |
| 36,60 | Feld 3 leuchtet auf | `glas2` `schaltaus1` `zupf2` | -10.5 |
| 36,86 | Feld 4 leuchtet auf | `glas2` `schaltaus1` `zupf2` | -10.5 |
| 38,42 | Drei Felder gehen aus | `halle1` `schaltaus1` | -12.0 |
| 39,26 | Die Männer ab 45 rücken zusammen | `wisch1` `swisch1` | -14.0 |
| 41,42 | Auswahl: 45 bis 59 (gleitet) | `fader1` `swisch1` | -15.5 |
| 42,09 | Auswahl: 45 bis 59 (rastet) | `kipp1` `raste2` `zupf2` | -11.0 |
| 43,20 | Säule AfD landet bei 30 | `karton2` `platte2` `dumpf1` | -11.0 |
| 43,92 | Säule Union landet bei 30 | `karton2` `platte2` `dumpf1` | -11.0 |
| 46,46 | Fragezeichen in der Spalte „ab 70“ | `glas2` `zupf2` | -15.0 |
| 47,22 | Auswahl: ab 70 (gleitet) | `fader1` `swisch1` | -15.5 |
| 47,42 | Die Schere geht auf: ein Saitenton teilt sich, einer steigt, einer sinkt | `geige1` `glasig1` | -13.0 |
| 47,99 | Auswahl: ab 70 (rastet) | `kipp1` `raste2` `zupf2` | -11.0 |
| 49,44 | „41“ landet | `karton2` `kipp1` `steinauf1` `tief2` | -10.2 |
| 49,94 | „14“ landet | `karton2` `kipp1` `steinauf1` `tief2` | -10.2 |
| 51,84 | Zurück zu hundert Figuren | `wisch1` `swisch1` | -13.0 |
| 52,04 | 66 von 100 leuchten (gleitet) | `fader1` `swisch1` | -15.5 |
| 52,85 | 66 von 100 leuchten (rastet) | `kipp1` `raste2` `zupf2` | -11.0 |
| 53,28 | Eine Welle läuft durch die 66 Figuren | `swisch1` | -17.0 |
| 55,40 | Wieder die vier Felder | `wisch1` `swisch1` | -12.0 |
| 56,32 | Schlussfrage: Feld 1 leuchtet auf | `glas2` `schaltaus1` `zupf2` | -14.0 |
| 56,42 | Schlussfrage: Feld 2 leuchtet auf | `glas2` `schaltaus1` `zupf2` | -14.0 |
| 56,52 | Schlussfrage: Feld 3 leuchtet auf | `glas2` `schaltaus1` `zupf2` | -14.0 |
| 56,62 | Schlussfrage: Feld 4 leuchtet auf | `glas2` `schaltaus1` `zupf2` | -14.0 |
| 58,56 | Zurück ins erste Bild | `wisch1` `swisch1` | -13.0 |
<!-- Plan Ende -->
