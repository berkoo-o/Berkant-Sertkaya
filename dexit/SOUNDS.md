# Sounds – Was wäre, wenn Deutschland aus der EU austritt?

Gemischt wird mit `python3 audio_dexit.py` im Ordner `dexit/` (Standard `fragment`, zum Vergleich `radar` oder `aero`). Die Dateien liegen in `israel/sfx/epidemic/` (nicht im Repository). Gewählt am 12.12.2026: **„Fragment“** mit Stimme Take 1. Alle Effekte liegen deutlich unter der Stimme und sitzen nur auf sichtbaren Bewegungen.

| Name | Quelle | ID | Einsatz |
|---|---|---|---|
| Musik (zur Auswahl) | Epidemic Sound, „Radar Focus“ (Blue Saga, 100 BPM, Kanal-Standard) | 6f90c76d-de15-4a4d-9d51-cbea2cbbe75f | durchgehend, leise unter der Stimme |
| Musik (zur Auswahl) | Epidemic Sound, „Fragment“ (Lennon Hutton, 105 BPM, minimalistisch, nachdenklich) | 23a7aedb-ca72-4784-9176-f0b69b18397d | durchgehend |
| Musik (zur Auswahl) | Epidemic Sound, „Aero“ (Trevor Kowalski, 107 BPM, zeitgenössisch klassisch, entschlossen) | 54b010cc-a4be-484d-888d-27d89315a296 | durchgehend |
| whoosh, clicks | vom Nutzer geliefert (`paket-test/sfx_epidemic/`) | – | Deutschland hebt sich heraus (1,95 s), Bogen Berlin–Brüssel, Deutschland setzt sich wieder, Schranken, Schnitt auf Europa, Exportbögen; Klicks bei Balken und Karten |
| coin_drop | Epidemic Sound, „Objects, Coin, Money, Drop Coins“ | 52bea5d4-3c9a-4ed3-bb64-6e79660f9454 | erste Münze landet in Brüssel (66,9 s), erste Münze zurück (71,3 s) |
| coins_stack | Epidemic Sound, „Objects, Coin, Money, Coins, Stack, Fast“ | c302cf34-ba93-402e-9f44-8e675bffa3e8 | leise unter den weiteren Münzen (68,4 s) |
| stamp | Epidemic Sound, „Office Supplies, Rubber Stamp, Document 01“ | d530c5b9-3047-42fe-a06a-7c479d637b60 | Stempel „in Prüfung“ (44,8 s) |
| pop | Epidemic Sound, „User Interface, Alert, Pops, Wobble, Bloop, Pops“ | ae397789-f558-4e6f-975b-d9aed7258bee | Karten (Zweidrittelmehrheit, Roaming, Antrag, Frage), „gut 10-mal so viel“, Outro |
| glock | Epidemic Sound, „Musical, Percussion Tuned, Mallet Percussion, Glockenspiel, Single Tone“ | 700be676-3afc-49be-a16c-1fe3638df445 | Outro (roter Punkt) |

## Fassung 4 (eigene Szenen, 15.12.2026)

Gemischt mit `python3 audio_dexit4.py` im Ordner `dexit/` (Musik „Fragment“, Stimme Take 1 der Fassung 2). Dieselben Dateien wie oben, die Zeiten hängen an den Schnitten und Wörtern aus `src/video4.js`. Whooshes liegen nur auf fünf wichtigen Schnitten oder Bewegungen.

| Stelle (Stimm-Zeit) | Geräusch |
|---|---|
| 0,75 s: Deutschlands Teil fährt aus der Scheibe | whoosh |
| Waage: Gold liegt (ca. 6,4 s), Waage kippt zum Schaden (ca. 9,1 s) | clicks |
| 11,2 s: der Vertrag klappt hoch | whoosh |
| 14,2 s: zwei Scheiben; 16,4 s und 16,7 s: je zwei Drittel werden gold | pop, clicks |
| 18,0 s: Schnitt zur Grenze; Schranke unten; Preisschild | whoosh, click, pop |
| 25,4 s: „0 €“ wird zur Lücke | click |
| 28,2 s: Antrag; 29,5 s: Stempel „in Prüfung“ | pop, stamp |
| ca. 33,6 s: fünf Container fahren zur EU | whoosh (leise) |
| 40,8 s: die Würfel werden rot | click |
| 43,2 s: Schnitt, der rote Stapel wächst; steht bei 690; Figuren werden rot | whoosh, click, pop |
| ca. 51,3 s: erste Münze landet bei der EU; 53,8 s: 13 Barren fallen | coin_drop, coins_stack |
| 57,7 s: Figur mit „157 €“ | pop |
| 60,8 s: Goldstapel wächst auf 65; ca. 64,2 s: roter Stapel wächst auf 690 | coins_stack, whoosh, pop |
| 66,8 s: Schnitt zur Scheibe, Frage-Karte, Kacheln | whoosh, pop, clicks |
| Outro | pop, glock |

## Fassung 3 (alles an einem Modell, fertig gerendert am 16.12.2026)

Gemischt mit `python3 audio_dexit3.py` im Ordner `dexit/` (Musik „Fragment“, Stimme Take 1 der Fassung 2). Dieselben Dateien wie oben, die Zeiten hängen an den Wörtern und an den Kameraflügen aus `src/video3.js`. Das Video hat keinen Schnitt mehr, die Whooshes liegen deshalb in der Mitte der Flüge.

| Stelle (Stimm-Zeit) | Geräusch |
|---|---|
| 0,75 s: Deutschlands Teil fährt aus der Scheibe | whoosh |
| ca. 6,1 s: 13 Goldbarren liegen; ca. 9,1 s: 138 fehlende Barren stehen | clicks |
| ca. 10,9 s: Flug zum Vertrag; 11,7 s: Vertrag; 14,0 s: zwei Scheiben | whoosh (leise), pops |
| 16,4 s und 16,7 s: je zwei Drittel werden gold | clicks |
| ca. 18,5 s: Flug zum Alltag; Schranke unten; Preisschild | whoosh, click, pop |
| 25,4 s: „0 €“ wird zur Lücke | click |
| 26,7 s: Antrag; 29,5 s: Stempel „in Prüfung“ | pop, stamp |
| ca. 31,0 s: Flug zur Wirtschaft; ca. 33,6 s: fünf Container fahren zur Scheibe | whoosh, whoosh (leise) |
| 40,8 s: die Würfel werden rot | click |
| ca. 43,1 s: Flug zum Schaden; ca. 46,0 s: der Stapel steht bei 690; 47,4 s: die Figuren werden rot | whoosh (leise), click, pop |
| ca. 49,7 s: Flug in die Totale; ca. 53,2 s: erste Münze landet in der Mitte | whoosh, coin_drop |
| 57,8 s: Figur mit „157 €“ | pop |
| 60,8 s: Goldstapel wächst auf 65; 65,0 s: „gut 10-mal“ | coins_stack, pop |
| ca. 67,4 s: Flug zurück aufs ganze Modell; Frage-Karte; Kacheln | whoosh, pop, clicks |
| Outro | pop, glock |
