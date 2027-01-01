# Ton – „Kann die AfD verboten werden?“ (Bundesrat, 18.12.2026)

Gemischt wird mit `python3 audio_afd.py` im Ordner `afdverbot/` (Stimme Take 2, Musik „Displaced“, zuletzt vom Nutzer gewählt). Hörproben mit anderer Musik: `python3 audio_afd.py fragment` oder `… radar` (schreibt `mix_afd_<name>_*.flac`). Ergebnis `mix_afd_music.flac` und `mix_afd_fx.flac`, beide −14 LUFS, Spitze −1,5 dBFS, 83,1 s. Die Dateien selbst liegen nicht im Repository (`*/sfx/` ist ausgeschlossen).

| Datei | Quelle | ID | Einsatz (Videozeit) |
|---|---|---|---|
| Musik | Epidemic Sound, „Displaced“ (Robert Ruth, 110 BPM) | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | durchgehend ab Anfang des Stücks, leise unter der Stimme (`wirecard/sfx/epidemic/music_displaced.48k.wav`) |
| whoosh | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | Rückfahrt vom Rednerpult (1,2 s), Fahrt zur Akte (23,4 s), zurück zur Totale (34,5 s), Fahrt nach Deutschland (51,5 s), roter Faden nach Karlsruhe (≈ 56 s), Fahrt zum Zeitstrahl (62,3 s), zurück zur Totale (74,6 s); alle leise |
| clicks | vom Nutzer geliefert (`paket-test/sfx_epidemic/clicks.mp3`) | – | Mehrheit erreicht (35. Stimme), „fünfzig“, erste drei Kalenderblätter, „+ Folgen“, „sechs von acht“ |
| pop | Epidemic Sound, „User Interface, Alert, Pops, Wobble, Bloop, Pops“ | ae397789-f558-4e6f-975b-d9aed7258bee | Akte landet (24,7 s), Lupe, Paragraf, Kalender, Rednerkarten, Folgen-Platz (46,9 s), Bundestag, Bundesregierung, Bundesrat, Gericht, fünf Tafeln des Zeitstrahls, Outro |
| stamp | aus `israel/sfx/epidemic/stamp.48k.wav` (siehe `israel/SOUNDS.md`) | – | Stempel auf der Akte bei „Verbotsantrag“ (32,1 s) |
| glock | Epidemic Sound, „Musical, Percussion Tuned, Mallet Percussion, Glockenspiel, Single Tone“ | 700be676-3afc-49be-a16c-1fe3638df445 | Outro (roter Punkt) |

Weniger ist mehr: Wiederkehrende Bewegungen (Kalenderblätter, Richter, Stimmen der Länder) bekommen nur einen oder wenige Effekte, und jeder Effekt liegt klar unter der Stimme.
