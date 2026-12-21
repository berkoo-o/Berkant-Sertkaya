# Ton – „Was wäre, wenn die AfD regiert?“ (Stand 21.12.2026)

Gemischt wird mit `python3 audio_afdreg.py` im Ordner `afdregierung/` (Stimme Take 1 ohne den Folgen-Satz, Musik „Displaced“). Die Ereigniszeiten liest das Skript direkt aus `EVENTS` in `src/land.js` und aus `TL.cta` in `src/video.js`, damit Bild und Ton nicht auseinanderlaufen. Ergebnis sind `mix_afdreg_music.flac` und `mix_afdreg_fx.flac`, beide mit −14 LUFS und 91,2 s Länge. Die Geräuschdateien selbst liegen nicht im Repository (`*/sfx/` ist ausgeschlossen).

| Datei | Quelle | ID | Einsatz (Videozeit) |
|---|---|---|---|
| Musik | Epidemic Sound, „Displaced“ (Robert Ruth, 110 BPM) | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | durchgehend, leise unter der Stimme (`wirecard/sfx/epidemic/music_displaced.48k.wav`) |
| whoosh | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | Überblendung vom Mosaik ins Modellland (≈ 7,0 s), Fahrt vom Plenarsaal ins Land (≈ 25,4 s), Fahrt vom EU-Ring zum Grundgesetz (≈ 50,9 s), Totale am Schluss (≈ 85,1 s); alle leise |
| clicks | vom Nutzer geliefert (`paket-test/sfx_epidemic/clicks.mp3`) | – | 200 Sitze (13,2 s), Schnur bei 316 (17,4 s), Plakette „Stopp“ (42,8 s), EU-Stifte erlöschen (48,5 s), Antippen der „Folgen“-Blase (55,9 s), Stifte von Sachsen-Anhalt im Bundesrat (60,6 s), Landesplatte hebt sich (69,8 s), Schnur bei 42 (75,2 s), Sitze des BSW (82,4 s) |
| pop | Epidemic Sound, „User Interface, Alert, Pops, Wobble, Bloop, Pops“ | ae397789-f558-4e6f-975b-d9aed7258bee | Schilder Asyl (26,1 s), EU (33,2 s) und Waffenlieferungen (38,3 s), Haken am Werkstor (43,0 s), Schild „Nein“ (47,3 s), „Folgen“-Blase (54,6 s), Siegel NIE (57,4 s), zwei Siegel LÄNDER (64,5 s und 64,9 s), Stelle für Remigration (77,2 s) mit Haken (79,0 s), Outro |
| stamp | aus `israel/sfx/epidemic/stamp.48k.wav` (siehe `israel/SOUNDS.md`) | – | Siegel 2/3 am Grundgesetz (54,2 s) und Siegel RÜCKBAU am Kraftwerk (67,7 s) |
| glock | Epidemic Sound, „Musical, Percussion Tuned, Mallet Percussion, Glockenspiel, Single Tone“ | 700be676-3afc-49be-a16c-1fe3638df445 | Outro (roter Punkt) |

Weniger ist mehr: Von den Programmschildern bekommen nur Asyl und EU ein leises Pop, von den fünf Siegeln nur das erste und das letzte einen Stempel, und jeder Effekt liegt klar unter der Stimme. Kein Sound ohne sichtbare Bewegung.
