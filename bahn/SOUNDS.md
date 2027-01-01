# Sounds – Warum ist die Bahn so oft zu spät?

Gemischt wird mit `python3 audio_bahn.py` im Ordner `bahn/` (Musik „Displaced“, Stimme Take 1). Die Dateien liegen in `israel/sfx/epidemic/` und `wirecard/sfx/epidemic/` und sind nicht im Repository. Alle Geräusche stammen aus der Epidemic-Sound-Bibliothek oder vom Nutzer, nichts ist KI-erzeugt.

Hinweis vom 17.12.2026: Der Epidemic-Connector hat beim Herunterladen neuer Geräusche „keine Berechtigung“ gemeldet, auch bei früher genutzten Dateien. Deshalb nutzt dieses Video nur Geräusche, die schon von früheren Videos vorliegen. Gefundene, aber nicht geladene Kandidaten für später: Straßenbahn bremst (e1543ceb-bffe-47a0-92fd-851c28c8a487), Hebel metallisch (5ebae9c2-cc97-4a34-bfc8-3b14fa2412cb), Papier umdrehen (6d7b63ae-bdf6-43f4-a358-4383064d34bf), Bahnhofsgong zwei Töne (34527e35-bc64-42e5-911e-e52283d53b68).

| Name | Quelle | ID | Einsatz (Stimm-Zeit) |
|---|---|---|---|
| Musik | Epidemic Sound, „Displaced“ (Robert Ruth, 110 BPM), vom Nutzer am 17.12.2026 gewählt (vorher „Fragment“, 23a7aedb-ca72-4784-9176-f0b69b18397d) | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | durchgehend ab Anfang des Stücks, leise unter der Stimme |
| whoosh | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | ICE fährt ein (0,3 s), Karte „55 %“ fällt (12,8 s), vier Kamerafahrten (19,1 s, 29,6 s, 37,2 s, 39,8 s), Outro |
| clicks | vom Nutzer geliefert (`paket-test/sfx_epidemic/clicks.mp3`) | – | „+5“ (1,0 s), Tafel „fällt aus“ (10,1 s), „Störung“ (21,8 s), Weichenlampe grün (27,1 s), „+5“, „+12“, „+19“ (45,2 s, 45,8 s, 46,5 s), „+ ?“ (51,7 s) |
| pop | Epidemic Sound, „User Interface, Alert, Pops, Wobble, Bloop, Pops“ | ae397789-f558-4e6f-975b-d9aed7258bee | „pünktlich ✓“ (4,0 s), Baustellenschilder (38,1 s), Outro |
| stamp | Epidemic Sound, „Office Supplies, Rubber Stamp, Document 01“ | d530c5b9-3047-42fe-a06a-7c479d637b60 | sehr leise als Einrasten des Stellwerkshebels (35,2 s) |
| creak | Epidemic Sound, „Wood, Friction, Creak, Old Wooden Furniture, Short, Dry 03“ | 04ec1b7a-ddcc-48b8-8e51-a02cc5c25247 | Signalarm geht hoch (35,1 s) |
| glock | Epidemic Sound, „Musical, Percussion Tuned, Mallet Percussion, Glockenspiel, Single Tone“ | 700be676-3afc-49be-a16c-1fe3638df445 | Sonne „2029“ (49,6 s), Outro (roter Punkt) |

Bewusst ohne Ton: das Hüpfen der drei Züge bei „Fernzüge, Regionalzüge und Güterzüge“, die wiegenden Wolken, Vögel und grasenden Schafe (weniger ist mehr).

## Musikauswahl (17.12.2026, Wunsch „mehr Auswahl und ohne Stimme“)

Dem Nutzer als Hörproben ohne Stimme geschickt (je 16 s, gleich laut). Neue Epidemic-Musik ließ sich nicht laden (DownloadRecording: FORBIDDEN), deshalb nur die schon vorhandenen Epidemic-Stücke und kostenlose KI-Musik von Soundza. Mischen: `python3 audio_bahn.py <name>`; für eine Soundza-Wahl zuerst die Datei mit `download_sound` holen und in `MUSIC` eintragen.

| Nr. | Stück | Quelle / ID | Datei |
|---|---|---|---|
| 1 | Fragment (jetzige Musik) | Epidemic | `israel/sfx/epidemic/music_fragment.48k.wav` |
| 2 | Radar Focus | Epidemic 6f90c76d-de15-4a4d-9d51-cbea2cbbe75f | `israel/sfx/epidemic/music_radar_focus.48k.wav` |
| 3 | Aero | Epidemic 54b010cc-a4be-484d-888d-27d89315a296 | `israel/sfx/epidemic/music_aero.48k.wav` |
| 4 | Coast Phase (ab 20 s) | Epidemic 1337115c-b897-35e2-a294-3022d82fdc20 | `wirecard/sfx/epidemic/music_coast_phase.48k.wav` |
| 5 | Displaced (**gewählt**) | Epidemic 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | `wirecard/sfx/epidemic/music_displaced.48k.wav` |
| 6 | Bone Shaker | Epidemic a93ef252-8d36-3a8b-bfb4-e30ac4479447 | `wirecard/sfx/epidemic/music_bone_shaker.48k.wav` |
| 7 | Electronic Twitch (ab 20 s) | Epidemic 26b8c720-23b3-36d7-b598-1ecb60a361f9 | `wirecard/sfx/epidemic/music_electronic_twitch.48k.wav` |
| 8 | Bulletin World | Epidemic a82223bd-9e60-3af6-bca9-2d25036077e8 | `israel/sfx/epidemic/music_bulletin_world.48k.wav` |
| 9 | Daily Coverage | Epidemic c6a7a18b-c82f-3d6b-8483-7f755c36db3e | `israel/sfx/epidemic/music_daily_coverage.48k.wav` |
| 10 | A Journalist's Dream | Epidemic 62301134-af59-323e-9c84-7e2160135a16 | `israel/sfx/epidemic/music_journalists_dream.48k.wav` |
| 11 | Light Tutorial Marimba Background 2 | Soundza cz0aq0c84iihba5b0lykhnth (KI) | noch nicht geladen |
| 12 | Marimba Explainer Bed 1 | Soundza j46wu3lfqwq68jqpi4ravzos (KI) | noch nicht geladen |
| 13 | Upbeat Strummed Acoustic Explainer | Soundza d2m0lyra2yy0a8owyz930b1x (KI) | noch nicht geladen |
| 14 | Optimistic Indie Explainer 2 | Soundza zzfuu3gxgreg2ji0l9nmcs5x (KI) | noch nicht geladen |
| 15 | Soft Pluck Tutorial Bed 3 | Soundza lfg24cjvgudqqidrnraxsd3w (KI) | noch nicht geladen |
| 16 | Playful Romantic Comedy 2 | Soundza mz8p35pr8h6csb68rln57o7c (KI) | noch nicht geladen |
| 17 | Upbeat Tech Startup Background 1 | Soundza hf82izfzwmca76u4vjaa1eag (KI) | noch nicht geladen |
