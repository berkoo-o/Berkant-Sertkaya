# Musik 2 „32 Fahnen“, zweite Fassung: drei treibende Stücke zur Auswahl

Stand: 26.12.2026. Anlass: „Giza“ (ruhig, ohne Schlagzeug) war dem Nutzer zu langweilig. Alle drei Stücke kommen aus dem Epidemic-Abo des Nutzers, sind dort als „ohne Gesang“ geführt und liegen in `nato/sfx/` (nicht im Repository). Ausgewählt wurde nach Messwerten, Spektrogrammen, Einzelspuren und den Stimmungsangaben von Epidemic. **Angehört hat sie noch niemand.**

Die Suche brachte 1.524 Treffer zwischen 100 und 131 BPM, 676 davon wurden an der Hörfassung gemessen (Tempo, Gleichmäßigkeit, Kraft der Schläge, Anteil im Sprachband, Verlauf je Takt), 35 als Spektrogramm angesehen und sechs mit Einzelspuren geladen.

## Auswahl

| | A | B (Favorit) | C |
|---|---|---|---|
| Titel | **This Is Not It** | **Flammable Compound** | **Cache** |
| Künstler | Philip Ayers | Jon Sumner | Craft Case |
| ID | 3450fe9a-c47f-36d1-b3d6-18c42a0c8517 | 285fe3d3-1b9b-3156-92fd-43dc925f25ea | 98a7c06b-9814-3ae0-9389-68eaa8d9a8f5 |
| Art (aus Spektrogramm und Einzelspuren gelesen) | Trailer: tiefes Ostinato, große Trommeln, Melodiebögen | fast nur Schlagwerk: schwere Trommeln, Bassfigur, raue Klänge | moderne Elektronik: harte Schläge, Klatscher, Basslinie |
| Angaben von Epidemic | episch, rennend, dunkel, ernst, gespannt | rennend, kraftvoll, stark, entschlossen, bedrohlich, wütend | entschlossen, dunkel, nervös, gespannt |
| Tempo der Aufnahme | 110,0 BPM, erste Eins bei 0,000 s | 103,0 BPM, erste Eins bei 0,171 s | 110,0 BPM, erste Eins bei 0,273 s |
| Im Film | 116 Schläge (29 Takte), 110,0 BPM, keine Streckung | 108 Schläge (27 Takte), 102,4 BPM (−0,57 %) | 116 Schläge (29 Takte), 110,0 BPM, keine Streckung |
| Grundton | d-Moll (d, F, C, G, A) | As, bleibt durchgehend liegen | G (mit B und A) |
| Datei in `nato/sfx/` | `schleife2_a.48k.wav` | `schleife2_b.48k.wav` | `schleife2_c.48k.wav` |

Geräusche mit Tonhöhe (die Glastöne der ersten Fassung stehen auf G und C) müssen neu gestimmt werden: zu A passen d und a, zu B as und es, zu C g und d.

## Wechsel in Sekunden

| Im Bild | A | B | C |
|---|---|---|---|
| Einsatz | 0,00 | 0,00 | 0,00 |
| „austritt“ (2,35) | 2,18 | **2,34** | 2,18 |
| Bundestag, etwas ruhiger | ab 4,36 | 7,03 bis 9,37 | ab 8,73 |
| Steigerung | ab 8,73, stärker ab 13,09 | ab 9,37, stärker ab 11,72 und 14,06 | stärker ab 13,09 |
| Bruch (17,6) | 17,45 Schlussschlag mit Nachhall, Einzelschläge 19,64 und 20,46, Anlauf ab 21,0 | 17,58 Schlussschlag mit Nachhall, leiser Puls ab 19,33, Anlauf ab 20,5 | 17,45 Schlag mit ausklingendem Bass, Wirbel ab 19,64 |
| Voller Einsatz („auf alle“) | 21,82 | 21,68 | 21,82 |
| Münzen, zurückgenommen | ab 34,91 | ab 35,74 | ab 34,91, dünn ab 37,1 |
| Wirbel in der Sprechpause | 39,27 | 39,25 | 39,27 |
| Panzer und 1.700 | 40,36 | 40,42 | 40,36 |
| Spannung vor „Ja“ | ab 46,91 (Schläge 46,91 und 47,73) | ab 47,45 | ab 46,91 |
| Einsatz nach „Ja“ | 49,09 | 49,21 | 49,09 |
| Offen und weit | 49,09 bis 60,00 | 49,21 bis 58,59 | 49,09 bis 57,82 |
| Anlauf in die Naht | ab 60,00, dicht ab 61,09 | ab 58,59, dicht ab 60,93 | ab 57,82, Wirbel ab 62,2 |

## Einbau

Die fertigen Schleifen sind Stereo, 48 kHz, genau 3.037.091 Samples lang und in sich nahtlos. Sie kommen ab t = 0 unverändert auf den Ring. In `audio_nato_fahnen.py` genügt ein Eintrag in `MUSIK`:

```python
'flammable': dict(schleife='schleife2_b', laut=-18., takte=27, folge=[], heben={}),
'notit':     dict(schleife='schleife2_a', laut=-18., takte=29, folge=[], heben={}),
'cache':     dict(schleife='schleife2_c', laut=-18., takte=29, folge=[], heben={}),
```

- Pegel: Anteil über 250 Hz **18 dB** unter der Stimme (bisher 22,5), Ausweichen wie bisher bis 5 dB, Tiefe unter 120 Hz um 8 dB abgesenkt. Die Felder `folge` und `heben` bleiben leer, weil diese Schleifen nicht aus einer einzelnen Aufnahme geschnitten sind.
- Die Musik hat jetzt eigene Schläge. Geräusche an denselben Stellen (0,0 s, 2,3 s, 21,7 s, 40,4 s) auf den Schlag der Musik legen, sonst klappert es doppelt.
- Im Wirbel bei 39,27 s und ab 61 s ist die Musik am lautesten. Wird dort etwas unverständlich, zuerst diese Stelle um 2 dB senken.

## Messwerte

| | A | B | C |
|---|---|---|---|
| Puls über 250 Hz (Spitze gegen Grund je Schlag) | 7,4 dB | 9,6 dB | 14,3 dB |
| Abstand zur Stimme im Sprachband (500 bis 4000 Hz) bei −18 dB | 21,6 dB | 19,3 dB | 21,7 dB |
| Tiefe unter 120 Hz gegen alles über 250 Hz nach der Absenkung | −0,3 dB | −3,8 dB | −1,8 dB |
| Sprung an der Naht (üblich im Umkreis von 0,1 s) | 0,008 (0,043) | 0,017 (0,061) | 0,015 (0,062) |

An der Naht ragt weder der Sprung zwischen zwei Samples noch der Glanz über 6 kHz über andere Stellen desselben Stücks hinaus. Die Streckung von B verschiebt höchstens 0,5 ms. Zum Vergleich: „Giza“ lag bei −22,5 dB mit 23,4 dB Abstand im Sprachband.

## Neu bauen

Gebaut wird aus den Einzelspuren (Trommeln, Bass, Instrumente, Melodie), damit Trommeln vorn und Mitten hinten liegen und die Atempausen wirklich leer sind: `node kit/epidemic.mjs music <ID> nato/sfx/stems2 FULL` und ebenso mit `DRUMS`, `BASS`, `INSTRUMENTS`, `MELODY` (B hat keine Melodiespur). Danach `python nato/sfx/bau2/schleife2.py <arbeitsordner> a b c`. Das Skript liegt nur auf dem PC. Die Taktfolgen für den Fall, dass es verloren geht (Filmschläge → Takt der Aufnahme, „.5“ = halber Takt):

- **A, alles außer Trommeln:** 0–32 → 56, 32–40 → 38, 40–56 → 64, 56–64 → 60, 64–72 → 62, 72–74 → 71.5, 74–86 → 56, 86–90 → 39, 90–110 → 48, 110–116 → 70.5. **Trommeln** (+6,5 dB, Höhen +5 dB, Melodie −6 dB): 0–8 → 68, 8–16 → 64, 16–24 → 66, 24–32 → 68, 32–40 → 38, 40–48 → 68, 48–56 → 66, 56–64 → 64, 64–72 → 62, 72–74 → 71.5, 74–82 → 68, 82–86 → 67, 86–90 → 39, 90–110 → 48, 110–116 → 70.5. Schlag 32 zusätzlich Takt 72 mit Nachhall, Schläge 0, 40, 74 und 90 zusätzlich die Trommeln aus Takt 56.
- **B, Trommeln und Instrumente:** 0–8 → 36, 8–12 → 28, 12–16 → 13 (Instrumente 21), 16–20 → 22, 20–24 → 30, 24–28 → 40, 28–30 → 43.5, 30–37 nur Bass und leise Instrumente ab Takt 10.25 und 11.25, Anlauf 35–37 → 19.5, 37–53 → 36, 53–61 → 32, 61–67 → 14 (Instrumente 22), 67–69 → 43.5, 69–77 → 40, 77–81 → 38, 81–84 Anlauf aus 19.25, 84–100 → Trommeln 12, Instrumente und Bass 28, 100–104 → 30, 104–108 → 43. Schläge 0, 30, 37, 69, 81 und 84 zusätzlich der Schlussschlag aus Takt 44.
- **C:** 0–16 → 36, 16–24 → 32, 24–32 → 42, 32–36 Schlussklang aus 44, 36–40 → 27, 40–56 → 40, 56–64 → 28, 64–72 → 24, 72–74 → 43.5, 74–86 → 36, 86–90 → 21, 90–106 → 28 (Trommeln 16), 106–110 → 40, 110–116 → 42.5. Schläge 0, 40, 74 und 90 zusätzlich die Trommeln aus Takt 20.

## Begründung

- **B ist der Favorit.** Das Schlagwerk trägt fast allein, es treibt vom ersten Schlag an, und seine Schläge fallen am genauesten auf das Bild: „austritt“ bei 2,34 s, Bruch bei 17,58 s, „auf alle“ bei 21,68 s, Panzer bei 40,42 s. Schwäche: Der Grundton wechselt nie, und Epidemic nennt es auch „bedrohlich“ und „wütend“.
- **A** erzählt am meisten, weil sich die Harmonien bewegen und der Einsatz bei 21,82 s im Original genauso gebaut ist (Atempause, Anlauf, Trommeln). Es ist aber dichter und hat auf kleinen Lautsprechern weniger Schlag.
- **C** ist am modernsten und lässt der Stimme am meisten Platz, klingt nach den Messwerten aber eher nach Beat als nach Kino.
- Geladen und verworfen: „Time Is Running Fast“ (Jon Björk, ungenaues Raster), „Rise to the Occasion“ (Wendel Scherer, Puls ohne echte Trommeln), „Against the Clock“ (Dian Shuai, sehr dicht).
