# Ton – „Warum scheitern so viele Abschiebungen?“ (19.12.2026)

Gemischt wird mit `python3 audio_abschiebung.py` im Ordner `abschiebung/` (Stimme Take 1, Musik für die Vorschau „Displaced“). Hörproben mit anderer Musik: `python3 audio_abschiebung.py coast`, `… journalists`, `… aero` oder `… fragment` (schreibt `mix_abschiebung_<name>_*.flac`). Ergebnis `mix_abschiebung_music.flac` und `mix_abschiebung_fx.flac`, beide −14 LUFS, 92,8 s. Die Dateien selbst liegen nicht im Repository (`*/sfx/` ist ausgeschlossen).

Neue Epidemic-Dateien ließen sich am 19.12.2026 nicht laden (DownloadSoundEffect und DownloadRecording: FORBIDDEN). Deshalb stammen Musik und Geräusche aus den schon vorhandenen Epidemic-Dateien und den vom Nutzer gelieferten Übergängen; nur der Stempel kommt als Ausweichquelle von Soundza. Nichts ist KI-erzeugt.

| Datei | Quelle | ID | Einsatz (Videozeit) |
|---|---|---|---|
| Musik | Epidemic Sound, „Displaced“ (Robert Ruth, 110 BPM) | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | durchgehend, leise unter der Stimme (`wirecard/sfx/epidemic/music_displaced.48k.wav`) |
| Tafel-Klappern | gebaut aus den Klicks von `clicks.mp3` (vom Nutzer geliefert): ein kurzer, heller Klick für jede zweite Klappe der Tafel, Zeitpunkte aus `flaps.json` (`window.FLAPS` der Seite) | – | Einstieg 0,4–2,6 s (deutlich), Zahlenwechsel „58.795“ und „34.848“ (leiser) |
| whoosh | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | Kranfahrt Tafel → Spielsteine (≈ 15,6 s), Kamera hebt sich über dem Schreibtisch (≈ 50,4 s), Match-Cut Fenster → Vorfeld (≈ 69 s); Dach der Kabine (≈ 78,7 s); Outro; alle leise |
| clicks | vom Nutzer geliefert (`paket-test/sfx_epidemic/clicks.mp3`) | – | gestrichelter Umriss (21.341), „+ Folgen“ |
| pop | Epidemic Sound, „User Interface, Alert, Pops, Wobble, Bloop, Pops“ | ae397789-f558-4e6f-975b-d9aed7258bee | Etiketten (Gründe, Papiere, medizinisch, Fluggesellschaft, Duldung, Pass fehlt, −18 %, 33 Abgeschobene, 75 Bundespolizisten), Säulen 2025 und 1. Hj. 2026, Folgen-Platz, Outro |
| Stempel | Soundza, „Traditional Rubber Stamp“ (echte Aufnahme, nicht KI), https://soundza.com/sound/traditional-rubber-stamp, frei nutzbar ohne Namensnennung | cmx5g971ltoy19fj3co7f20kf | Stempel trifft die Duldung (45,85 s), Datei `abschiebung/sfx/stamp.48k.wav` (nicht im Repository) |
| glock | Epidemic Sound, „Musical, Percussion Tuned, Mallet Percussion, Glockenspiel, Single Tone“ | 700be676-3afc-49be-a16c-1fe3638df445 | Outro (roter Punkt) |

## Musikauswahl (19.12.2026, Hörproben ohne Stimme)

| Nr. | Stück | Quelle | Datei |
|---|---|---|---|
| 1 | Displaced (Vorschau) | Epidemic 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | `wirecard/sfx/epidemic/music_displaced.48k.wav` |
| 2 | Coast Phase | Epidemic 1337115c-b897-35e2-a294-3022d82fdc20 | `wirecard/sfx/epidemic/music_coast_phase.48k.wav` |
| 3 | Journalist's Dream | Epidemic (siehe `israel/SOUNDS.md`) | `israel/sfx/epidemic/music_journalists_dream.48k.wav` |
| 4 | Aero | Epidemic 54b010cc-a4be-484d-888d-27d89315a296 | `israel/sfx/epidemic/music_aero.48k.wav` |
| 5 | Fragment | Epidemic 23a7aedb-ca72-4784-9176-f0b69b18397d | `israel/sfx/epidemic/music_fragment.48k.wav` |

Weniger ist mehr: Die Spielsteine laufen ohne Ton, wiederkehrende Bewegungen (Säulen, Koffer-Welle) bekommen höchstens einen Effekt, und jeder Effekt liegt klar unter der Stimme (Klappern im Einstieg etwa −9 bis −12 dB, alles andere −13 dB und leiser).
