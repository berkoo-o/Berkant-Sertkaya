# Musik „Was wäre, wenn Deutschland aus der NATO austritt?“ (zwei Filme)

Stand: 26.12.2026. Beide Stücke kommen aus dem Epidemic-Abo des Nutzers, sind dort als „ohne Gesang“ geführt und liegen in `nato/sfx/` (nicht im Repository). Neu laden mit `node kit/epidemic.mjs music <ID> nato/sfx`. Ausgewählt wurde nach Messwerten, Spektrogrammen und den Stimmungsangaben von Epidemic, angehört hat sie noch niemand.

Schleife: 63,2727 s = 3.037.091 Samples bei 48 kHz. Takte sind ab 0 gezählt, die Taktnummern meinen die Aufnahme. Alle Stücke stehen auf Kammerton 440 Hz (höchstens 3 Cent daneben), keines wird in der Tonhöhe verschoben.

## Auswahl

| | Film 1 „32 Fahnen im Morgenlicht“ | Film 2 „Aus dem Orbit“ |
|---|---|---|
| Titel | **Giza** | **Soaring** |
| Künstler | Ebb & Flod | Brendon Moeller |
| ID | 5cc54773-3693-3044-b8ad-d18d876d21f0 | 45e8caa4-585b-3c62-ab98-fae1df9cd207 |
| Datei in `nato/sfx/` | `ES_Giza - Ebb & Flod.wav` | `ES_Soaring - Brendon Moeller.wav` |
| Tempo der Aufnahme | 106,000 BPM, erste Eins bei 0,000 s | 122,000 BPM, erste Eins bei 0,000 s |
| Im Film | 28 Takte, 106,207 BPM (+0,20 %) | 32 Takte, 121,379 BPM (−0,51 %) |
| Ein Takt im Film | 2,2597 s | 1,9773 s |
| Taktfolge | 16 bis 35, dann 28 bis 35 | 48 bis 79 am Stück |
| Beginn in der Aufnahme | 36,226 s | 94,426 s |
| Schnitte | 35 auf 28 bei 45,19 s, Naht 35 auf 16 | nur die Naht 79 auf 48 |
| Tonart | C-Dur, lydisch gefärbt (F, Am, C, G, mit Fis) | As-Dur (As, Es, Des) |
| Pegel über 250 Hz | **−22,5 dB** unter der Stimme | **−20,5 dB** unter der Stimme |
| Fertige Schleife | `schleife_fahnen.48k.wav` | `schleife_orbit.48k.wav` |

| Ersatz | Film 1 | Film 2 |
|---|---|---|
| Titel | King of Forest Green | Life Underseas |
| Künstler | Isobel O'Connor | Ecobel |
| ID | 34c504ec-c161-3220-bc96-692d09588005 | 8c4fb57a-925f-3be9-b174-1c9ec9d618ad |
| Datei in `nato/sfx/` | `ES_King of Forest Green - Isobel O'Connor.wav` | `ES_Life Underseas - Ecobel.wav` |
| Tempo der Aufnahme | 106,000 BPM, erste Eins bei 0,020 s | 107,000 BPM, erste Eins bei 0,000 s |
| Im Film | 28 Takte, 106,207 BPM (+0,20 %) | 28 Takte, 106,207 BPM (−0,74 %) |
| Taktfolge | 28 bis 39, 32 bis 39, 32 bis 39 | 16 bis 43 am Stück |
| Beginn in der Aufnahme | 63,416 s | 35,888 s |
| Tonart | Des-Dur | B-Dur-Fläche mit C und F (F-Dur-Vorzeichen) |
| Pegel über 250 Hz | −21,5 dB | −21,5 dB |
| Fertige Schleife | `schleife_fahnen_ersatz.48k.wav` | `schleife_orbit_ersatz.48k.wav` |

## Einbau

**Am einfachsten die fertige Schleife nehmen.** Die vier Dateien `schleife_*.48k.wav` sind schon gestreckt, geschnitten und in sich nahtlos, Stereo, 48 kHz, genau 3.037.091 Samples lang. Sie werden ab t = 0 unverändert auf den Ring gelegt und brauchen keine Taktfolge und keine weitere Überblendung.

Wer lieber aus der Aufnahme schneidet, nimmt diese Zeilen für die Tabelle `MUSIK` (Aufbau wie in `maenner45/audio_maenner45.py`, dort `L` und die Pfade anpassen):

```python
'giza':    dict(datei='ES_Giza - Ebb & Flod', bpm=106., null=0., takte=28, halb=0, laut=-22.5, folge=[*range(16, 36), *range(28, 36)]),
'soaring': dict(datei='ES_Soaring - Brendon Moeller', bpm=122., null=0., takte=32, halb=0, laut=-20.5, folge=[*range(48, 80)]),
'king':    dict(datei="ES_King of Forest Green - Isobel O'Connor", bpm=106., null=.02, takte=28, halb=0, laut=-21.5, folge=[*range(28, 40), *range(32, 40), *range(32, 40)]),
'life':    dict(datei='ES_Life Underseas - Ecobel', bpm=107., null=0., takte=28, halb=0, laut=-21.5, folge=[*range(16, 44)]),
```

In der fertigen Schleife von „Giza“ sind die Takte 16 bis 21 um 2 dB und Takt 22 um 2,5 dB angehoben, damit der Anfang nicht leiser ist als der Rest. Diese Korrektur fehlt in der Tabellenzeile. Danach folgt für beide Wege die übliche Kette: Sub-Bass 8 dB absenken, sanft ausweichen (bis 5 dB), Pegel nach dem Anteil über 250 Hz.

## Wo die Musik wechselt

- **Giza:** Bis 18,08 s wechseln F und Am, ab 13,56 s steht D, und ab etwa 14,7 s setzt das Zupfmuster kurz aus. Bei 18,08 s setzt es wieder ein, genau zu „Dann fiele Artikel fünf weg“. Danach läuft alle 9,04 s dieselbe Folge F, Am, C, G, und zwar ab 18,08 s, 27,12 s („Und die US-Stützpunkte?“), 36,16 s, 45,19 s („Zurück ginge es nur …“) und 54,23 s. Es gibt kein Schlagzeug und keinen Tiefbass.
- **Giza ganz ohne Atempause:** Taktfolge 24 bis 35, 28 bis 35, 28 bis 35 (Beginn in der Aufnahme 54,340 s).
- **Soaring:** As ab 0 s, Es ab 3,95 s, Des ab etwa 10,8 s, As ab 15,8 s, Es ab 19,8 s, Des ab 27,7 s, As ab 31,6 s, Es ab 35,6 s, Des ab 43,5 s, As ab 47,5 s, Es ab 51,4 s, Des ab 59,3 s. Der Schluss auf Des führt an der Naht zurück nach As.

## Messwerte der fertigen Schleifen

| | Giza | Soaring | King of Forest Green | Life Underseas |
|---|---|---|---|---|
| Streuung je Takt über 250 Hz | 0,83 dB | 0,34 dB | 0,67 dB | 1,53 dB |
| Größter Schritt zwischen zwei Takten | 2,7 dB | 1,2 dB | 2,0 dB | 4,2 dB |
| Höhen über 5 kHz gegen alles über 250 Hz | −33 dB | −33 dB | −26 dB | −36 dB |
| Tiefe 30 bis 120 Hz gegen alles über 250 Hz | −13 dB | +8 dB | −13 dB | +2 dB |
| Abstand zur Stimme im Sprachband (500 bis 4000 Hz) beim empfohlenen Pegel | 23,4 dB | 27,1 dB | 24,5 dB | 23,8 dB |
| Lautheit gegen die Stimme beim empfohlenen Pegel | −20,1 LU | −19,0 LU | −21,0 LU | −21,1 LU |

Zum Vergleich: „Displaced“ liegt bei seinem üblichen Pegel (−21,5 dB) bei 23,8 dB Abstand und −18,4 LU, „Star Voyage“ (−22 dB) bei 23,7 dB und −21,5 LU.

Naht und Schnitte: Weder der Glanz über 4 kHz noch der Sprung zwischen zwei Samples ragt an einer Schnittstelle über die übrigen Stellen des jeweiligen Stücks hinaus. Bei „Giza“ sind die vier Takte hinter dem Schnitt fast identisch mit denen, die in der Aufnahme folgen würden (Ähnlichkeit 0,97 von 1). Bei „Soaring“ beträgt dieser Wert an der Naht 0,93. Die Streckung verschiebt nichts (Versatz unter 0,3 ms).

## Begründung

- **Giza für die Fahnen:** Warme, gezupft klingende Töne über einer ruhigen Fläche geben dem Film etwas Menschliches. Die Harmonien sind hell und offen, ohne Trommeln und ohne Steigerung, das wirkt würdevoll, aber nicht pathetisch. Epidemic beschreibt es als friedlich, ruhig, hoffnungsvoll, nachdenklich und warm.
- **Soaring für den Orbit:** Lange, weite Akkorde ziehen langsam vorbei, darüber läuft ein feiner, gleichmäßiger Puls in Sechzehnteln. Unter den 655 gemessenen Stücken mit passendem Tempo gehört es zu den gleichmäßigsten, und es läuft ohne einen einzigen Schnitt durch den ganzen Film. Epidemic beschreibt es als friedlich, sanft, kühl, verträumt und nachdenklich.
- **King of Forest Green** ist das Ersatzstück mit etwas helleren Höhen und einem ruhig wiederholten Muster über einem liegenden Des.
- **Life Underseas** schwebt fast auf einem einzigen Akkord, hat aber einen weichen tiefen Puls und schwankt mehr im Pegel.

Hinweis zu „Soaring“: Ein großer Teil der Energie liegt unter 600 Hz, auf dem Handy bleibt vor allem der feine Puls hörbar. Deshalb ist der Pegel hier 2 dB höher angesetzt als bei „Giza“. Vereinzelt sind leise, hallige Klangtupfer dabei (0,0 s, 1,0 s, 1,9 s, 5,7 s, 11,5 s, 36,8 s, 38,0 s und 42,3 s).

Geladen und verworfen: „Another Mellow Morning“ (Spirits Of Our Dreams, ID ea8f7f02-af0d-31b9-b0a8-ad2993d223ca), weil es kein festes Raster hat und sehr dumpf klingt.
