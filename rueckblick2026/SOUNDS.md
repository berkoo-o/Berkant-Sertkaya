# Geräusche im Jahresrückblick 2026 (Stand: 01.01.2027)

Gemischt wird mit `python3 ton.py <ausgabe.flac> [--timmy=<Aufnahme>] [--musik=aero|displaced] [--nur-effekte] [--liste] [--spuren]`; alle Zeiten liest das Skript aus `blender/filmplan.py` und `blender/zeiten.py`. `--liste` zeigt jedes Geräusch mit Sekunde und Pegel. Die Dateien liegen in `sfx/` und nicht im Repository, vier weitere kommen aus `krieg/sfx/`, `konto/sfx/` und `wirecard/sfx/`. Lizenz aller Geräusche von Soundza: frei für kommerzielle Nutzung, keine Nennung nötig (https://soundza.com/license). Im ganzen Film ist kein Geräusch laut Soundza mit KI erzeugt.

## Direkte Übergänge (seit 01.01.2027, ersetzen alle Geräusche der Hochhauswand)

Im Einstieg (0 bis 6,5 s) und im Schlussflug (81,5 bis 85,1 s) bekommt jeder Monat auf der Öffnung ein kurzes echtes Geräusch aus der Tabelle darunter (Schiffshorn, Wasser, Funk, Wellen, Eisriss, Jubel, Propeller, Umschlag, Tor, Nebelhorn, Menge) und einen Luftzug. Die Zeiten der Wand in der Tabelle (Fenster, Flüge vor der Fassade, Schluss) gelten nicht mehr.

| Datei | Quelle | Einsatz (Sekunde) |
|---|---|---|
| weichzug | [Soft Whoosh Transition](https://soundza.com/sound/soft-whoosh-transition) | Luftzug auf den Öffnungen; 16,37; 28,36; 38,78; 42,55; 74,92; 78,07 |
| tief | Cinematic Deep Whoosh (Soundza) | jede zweite Öffnung; 51,02 (kaum hörbar, Kerzen); 58,02; 65,30 |
| feuerzug | [Clean Fire Whoosh](https://soundza.com/sound/clean-fire-whoosh) | Kerze wird zur Sonne 16,37 |
| platsch | Large Water Splash (Soundza) | Wasser schließt sich 22,18 und gibt den Wal frei 22,52; März im Einstieg |
| unterwasser | [Underwater Bubbling](https://soundza.com/sound/underwater-bubbling) | unter Wasser 22,24 bis 22,86 |
| planet | Planetary Flyby Whoosh (Soundza) | Sturz auf die Erde 33,38 bis 34,5 |
| eisriss | [Ice Cracking](https://soundza.com/sound/ice-cracking) | der Meeresboden reißt auf, sechs Risse 38,20 bis 38,84; Juni im Einstieg |
| rolltor | (siehe unten) | Rollladen fährt hoch 74,60 bis 75,28 |
| krieg_schalter, relais | (siehe unten) | Suchscheinwerfer des Hubschraubers 5,60 |

## Ganzer Film (`ton.py`)

| Datei | Quelle | Einsatz (Sekunde) |
|---|---|---|
| schalter_schwer | [Heavy Light Switch On](https://soundza.com/sound/heavy-light-switch-on) | erstes Fenster 0,09; Ausfall des Oktobers 4,81 (tief gestimmt); der Oktober geht an 66,55 |
| krieg/sfx/schalter | [Theater Switch Clunks](https://soundza.com/sound/theater-switch-clunks) | Körper unter jedem Fenster 0,10 bis 1,00; Oktober 66,55 |
| klack | [Breaker Switch Clunk](https://soundza.com/sound/breaker-switch-clunk) | je Fenster ein Klack 0,10 bis 1,00; einzelne Häuser in Berlin; Fenster gehen aus 83,92 bis 84,66 |
| schaltkasten | [Electrical Cutout Box Switch](https://soundza.com/sound/electrical-cutout-box-switch) | sieben verschiedene Schläge im Einstieg; Oktober 66,55; Kapitol; Schluss |
| flackern | [Malfunctioning Light Flicker](https://soundza.com/sound/malfunctioning-light-flicker) | Oktober flackert 4,43 bis 5,05 |
| luftzug | [Long Wind Gust](https://soundza.com/sound/long-wind-gust) | Wind vor der Fassade 81,3 bis 6,2 (über die Naht); alle Flüge; tiefer Zug beim Übergang ins Original (8,75, 26,5, 31,0, 54,5, 62,7) |
| windstoss | [Short Wind](https://soundza.com/sound/short-wind) | Flüge, dazu ein Hauch bei den Kerzen 47,0 bis 50,4 |
| hubschrauber | [Deep Helicopter Flyby](https://soundza.com/sound/deep-helicopter-flyby) | Januar 5,85 bis 10,2, zieht sich unter dem Foto zurück |
| relais | [Relay Switch Click](https://soundza.com/sound/relay-switch-click) | Berlin: 15 Häuser fallen aus, 13,76 bis 15,70, immer leiser und dumpfer; Kapitol 75,33 bis 77,05 |
| bucht_boot | [Waves and Distant Small Boat, Perast](https://soundza.com/sound/waves-and-distant-small-boat-perast-montenegro) | Tanker 16,1 bis 19,8; Bucht im Mai 33,6 bis 38,3; Hafen im Dezember 77,7 bis 81,2 |
| schiffshorn | [Ship Horn](https://soundza.com/sound/ship-horn) | Tanker, fern 17,15 |
| regen | [Rain at Night, Light Shower 2](https://soundza.com/sound/rain-at-night-light-shower-2) | Nieselregen an der Tankstelle 19,5 bis 22,2; Vorfeld im August 50,7 bis 54,95 |
| zaehler | [Tally Counter Clicks](https://soundza.com/sound/tally-counter-clicks) | Zählwerk der Zapfsäule: 15 Klicks im Lauf des Preises, 20,13 bis 21,13, langsamer werdend |
| strand | [Calm Beach Waves and Birdsong](https://soundza.com/sound/calm-beach-waves-and-birdsong) | flaches Wasser im März 22,3 bis 28,4 |
| moewen | [Distant Seagulls Calling](https://soundza.com/sound/distant-seagulls-calling) | zweimal fern, 22,75 und 25,55 |
| giessen | [Pouring Liquid](https://soundza.com/sound/pouring-liquid) | Wasser aus dem Eimer über den Wal 23,41 |
| funkrauschen | [Radio Static with Lightning](https://soundza.com/sound/radio-static-with-lightning) | April, zwei kurze Stöße 28,62 und 30,02 |
| ankerkette | [Ship Chain Raising](https://soundza.com/sound/ship-chain-raising) | Mai, einmal fern 34,35 |
| grillen | [Night Field Cricket Ambience](https://soundza.com/sound/night-field-cricket-ambience) | Juni 38,2 bis 42,6, sehr leise |
| stadion | [Stadium Crowd Goal Reaction](https://soundza.com/sound/stadium-crowd-goal-reaction) | Juli 41,55 bis 46,75, der Jubel bricht bei 43,15 los |
| konfetti_knall | [Party Popper Pop With Air Rush](https://soundza.com/sound/party-popper-pop-with-air-rush) | Konfettikanone 43,21 |
| propeller | [Small Propeller Plane Flyby](https://soundza.com/sound/small-propeller-plane-flyby) | Ersatz für ein Drohnensummen: höher gestimmt und auslaufend, 50,85 bis 52,75 |
| staunen | [Medium Crowd Gasping Surprise](https://soundza.com/sound/medium-crowd-gasping-surprise) | Finsternis, weit weg 54,75 |
| umschlag | [Sliding Envelope Into Drawer](https://soundza.com/sound/sliding-envelope-into-drawer) | drei Stimmzettel gleiten in den Schlitz (58,57, 60,17, 61,77) und fallen auf den Stapel (je 0,8 s später) |
| menge | [Fringe Festival Crowds Cheering, Edinburgh](https://soundza.com/sound/fringe-festival-crowds-cheering-edinburgh-scotland) | Oktober 66,55 bis 72,2; drei Stellen übereinander, über 1,5 kHz gedämpft und verhallt, damit keine Worte zu verstehen sind |
| rolltor | [Metal Gate Sliding](https://soundza.com/sound/metal-gate-sliding) | Rollladen rauscht herunter 73,53 bis 73,95 |
| konto/sfx/gate.48k | [Heavy Gate Slam with Courtyard Echo](https://soundza.com/sound/heavy-gate-slam-with-courtyard-echo) | Aufsetzen des Rollladens 73,95 |
| krieg/sfx/klank | [Industrial Clank Crash](https://soundza.com/sound/industrial-clank-crash) | Metall im selben Schlag 73,95 |
| nebelhorn | [Ship Fog Horn](https://soundza.com/sound/ship-fog-horn) | Dezember, fern über dem Hafen 78,35 |

**Es bleibt bei „Aero“ (Klarstellung vom 01.01.2026, 00:46 Uhr):** Mit „bei mir gefällt dieser Stil nicht, den Rest kannst du beibehalten“ meinte der Nutzer nicht die Musik, sondern die animierte Hochhauswand mit den zwölf Fenstern („dieser Kalender am Anfang“). Die drei Fassungen unten sind deshalb nur Reserve. Daraufhin hat er drei fertige Fassungen ohne Orchester zur Wahl bekommen, alle mit denselben lauteren und leiseren Stellen (`STELLEN` in `ton.py`):

| Nr. | Aufruf | Stück | Takte der Aufnahme |
|---|---|---|---|
| 1 | `--musik=bone` | „Bone Shaker“ (Max Anson, 117 BPM, treibende Elektronik, ID a93ef252-8d36-3a8b-bfb4-e30ac4479447) | 50–55, 24–31, 9–17, 2–10, 40–49 |
| 2 | `--musik=fragment` | „Fragment“ (Lennon Hutton, 105 BPM, ruhiger moderner Puls, ID 23a7aedb-ca72-4784-9176-f0b69b18397d) | 29–35, 44–46, 60–62, 47–53, 36–37, 14–28 |
| 3 | `--musik=displaced2` | „Displaced“ (Robert Ruth, 110 BPM) mit den lauteren Stellen und kräftigerem Schluss | 16–54 |

Alle Schnitte liegen auf der Eins, die Aufnahmen laufen bei 1 und 2 über die Naht einfach weiter. Gemessen, nicht angehört. Nach der Prüfrunde nachgebessert: Direkt nach dem AfD-Satz, vor dem CSD-Satz und bei „Und im Dezember“ steigt die Musik nicht mehr an, der WM-Pokal ist überall die lauteste dieser Stellen.

Gültige Fassung: **Musik seit dem 31.12.2026 abends (Wunsch „finde eine passende Hintergrundmusik und mach sie etwas lauter an ein paar Stellen“): „Aero“** (Trevor Kowalski, Epidemic Sound, zeitgenössisches Orchester, entschlossen, 107 BPM, ID 54b010cc-a4be-484d-888d-27d89315a296, Datei `israel/sfx/epidemic/music_aero.48k.wav`), 38 Takte der Aufnahme auf 85,10 s, um 0,15 % gekürzt:

| Zeit im Film (ohne Pause) | Takte der Aufnahme | Klang | Inhalt |
|---|---|---|---|
| 0,00 bis 13,43 | 64 bis 69 | volles Orchester, der Schlussakkord klingt über den Schnitt aus | Einstieg, Januar |
| 13,43 bis 29,11 | 41 bis 47 | voll mit Bass, ab 22,4 s fast nur noch leise Flächen | Stromausfall in Berlin, Februar, dann der Wal |
| 29,11 bis 47,03 | 28 bis 35 | ruhiger Aufbau, voller Einsatz bei 42,55 s | April bis Juni, dann der WM-Pokal |
| 47,03 bis 85,10 | 47 bis 63 | leise, dann langsam steigend, Finale ab 64,95 s | CSD, August, September; Finale mit „Und der Oktober?“; läuft über die Naht in Takt 64 |

Die Schnitte liegen auf der Eins (60 ms übergeblendet). Ab Takt 45 schlägt die Aufnahme rund 62 ms früher, das gleicht `VERSATZ` aus. Lauter wird die Musik im Einstieg, auf den Flügen zwischen den Fenstern, beim WM-Pokal und am Schluss (1,5 bis 5 dB, Listen beim Stück in `ton.py`). Solange Tom spricht, treten zusätzlich ihre Mitten zwischen 700 und 4200 Hz zurück.

**Regeln aus der Prüfrunde:** Das Finale lag zuerst auf dem AfD-Wahlsieg im September und war dort lauter als beim WM-Pokal; das hätte wie Jubel gewirkt und ist deshalb auf den Oktober gewandert. Nach „stirbt … eine Frau“ (Kerzen) und nach „bombardieren die USA Kuba“ steigt die Musik erst mit der Kamerabewegung wieder an, nicht schon in der Sprechpause. Gemessen, nicht angehört: Toms Stimme liegt zwischen 500 und 4000 Hz im Mittel 18 dB über der Musik.

Frühere Musik (`--musik=displaced`): „Displaced“ (Robert Ruth, Epidemic Sound, 110 BPM), 39 Takte ab Takt 17 der Aufnahme, 0,01 % gedehnt auf 85,10 s, in den letzten 50 ms auf den Anlauf vor Takt 17 übergeblendet. Der volle Beat setzt bei 17,45 s ein. Beim Satz zum CSD (46,9 bis 50,5 s) liegt die Musik 5,5 dB tiefer, im April 2,5 dB.

## Stiltests (`ton_test.py`)

| Datei | Quelle | Einsatz |
|---|---|---|
| schalter_schwer.wav, klack.wav, flackern.wav | siehe oben | Einstieg und Oktober |
| tief_ki.wav | [Deep Cinematic Whoosh 4](https://soundza.com/sound/deep-cinematic-whoosh-4), **mit KI erzeugt** | nur in den Stiltests (Flug ins Fach, Übergang Modell zu Original), im Film durch echten Wind ersetzt |

## Fassung mit Timmy-Zeile (Wunsch vom 31.12.2026)

- `python3 ton.py <ausgabe.flac> --timmy=<Aufnahme>`: nach „Ostsee.“ eine Pause von einem Takt (2,18 s, 109 Bilder), darin die gesungene Zeile „Er hat sich das nicht ausgesucht“ aus dem KI-Song von Valkyra-Solara (Bildschirmaufnahme des Nutzers von TikTok). Die Musik schweigt so lange und setzt auf der Eins wieder ein (bei „Aero“ liegt ihr Schnitt deshalb auf dem Taktanfang 24,61 s statt auf 24,755 s). Länge damit 87,28 s.
- Die Rechte am Song liegen bei der Urheberin, eine Erlaubnis liegt nicht vor. Die Aufnahme liegt nicht im Repository. Ausweichfassung ohne Song: `renders/Rueckblick_2026_mit_Musik.mp4` (85,1 s).
