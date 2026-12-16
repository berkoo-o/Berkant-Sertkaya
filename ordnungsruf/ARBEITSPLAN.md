# Ordnungsruf – Arbeitsplan für die Nacht (11./12.12.2026)

Wunsch des Nutzers (11.12.2026, nachts): „Render das Video mach es fertig ich melde mich morgen früh“.
Also: Video komplett bauen, prüfen, **in der Cloud fertig rendern** (ausdrücklicher Wunsch), Thumbnail und Texte, alles per SendUserFile schicken.

Look: Reichstag als Architekturmodell Variante 2 „Sand und Navy“ (`src/rt_model.js`), Hintergrund wie Stiltest 1 (warmes Hellgrau, Texte dunkel).
Stimme: `voice/voice.mp3` (Take 2, 92,32 s), Wortzeiten `voice/words.json`, Piep über „Arschloch“ 84,72–85,48.

## Schritte
1. [ ] Animation `video.html` + `src/video.js` (Kamerafahrt, Stationen, Texte, Untertitel, Outro), Statistik-Sockel rechts neben dem Reichstag
2. [ ] Ton: Epidemic-Effekte (SOUNDS.md), Mix mit Musik „Radar Focus“ und nur Effekte, −14 LUFS, Piep
3. [ ] Prüfung: Kollisionsprüfung `window.CHECK`, Kontaktbögen alle 0,3 s (`node kit/sample.mjs`)
4. [ ] Cloud-Render 45 fps in Abschnitten, Ton dazu, Länge/Lautheit prüfen, Kontaktbogen vom fertigen Video
5. [ ] Thumbnail Galerie A (Knete-Motiv `MOTIFS.ordnungsruf`), Drehbuch Abschnitt E/G/H anpassen, Social-Texte Stand aktualisieren
6. [ ] Commit, Push, Video + Thumbnail + Texte per SendUserFile, geplante Kontrolle löschen

## Ablauf im Video (Stimm-Zeit v)
- 0–7,6 Hook: ganzes Modell, Nadel fällt in den Platz bei den Linken, „2.000 €“, Zwischenruf-Blasen; „Wie kann das sein?“
- 7,8–20,9 Präsidium: Glocke läutet bei „Ordnungsruf“, Protokollblatt steigt auf, drei Zähler am Rednerpult, „verliert das Wort“
- 21–31,6 Geld: Scheinstapel neben dem markierten Platz wächst, 2.000 € → 4.000 €
- 31,7–36,5 Ausschluss bis 30 Sitzungstage (2D-Leiste mit 30 Feldern)
- 36,6–54,8 Statistik-Sockel: drei Säulen aus Protokollblättern (knapp 50, 135, Rekord 156)
- 54,8–68,6 Saal: AfD hervorgehoben (39 von 63), dann AfD und Linke
- 68,8–74,7 Wehner-Stapel (58)
- 74,8–85,5 Präsidium, Zitat-Karte Fischer 1984 mit Zensurbalken
- 85,8–92,3 offene Frage, Kamera zeigt alles; danach 2D-Outro
