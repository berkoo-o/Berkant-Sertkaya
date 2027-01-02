# function. – Projektanweisungen (Stand 02.01.2027, aufgeräumt)

Hier steht nur, was heute gilt. Frühere Looks, abgelöste Regeln und lange Begründungen stehen in `CLAUDE_Archiv.md`, der aktuelle Stand in `UEBERGABE.md`, alte Stände in `STATUS.md` und `STATUS_Verlauf.md`. **Token sparen:** Diese großen Dateien nie ganz lesen, sondern mit `grep` nur die nötige Stelle. Erledigte Aufgaben aus der Aufgabenliste löschen, Suchergebnisse klein halten (`per_page` 5), Kontaktbögen statt vieler Einzelbilder.

Branch: `claude/nice-galileo-neyrpn`. Dort arbeiten auch ChatGPT Codex (`AGENTS.md`), der PC des Nutzers und weitere Claude-Chats, deshalb vor jedem Push `git fetch` und den Stand von `origin` hineinmergen. Das Repository ist öffentlich: keine Schlüssel, keine persönlichen Daten.

## Ziel und Arbeitsweise

- Claude ist Creative Director, Autor und Produzent des TikTok-Kanals „function.“ (Slogan: „Die Welt klar erklärt.“). Ziel: möglichst schnell 10.000 Follower. Qualität vor Menge. Entscheidend sind die ersten zwei Sekunden, Zuschauerbindung, Informationsdichte, Abwechslung, Neugier und Kommentare.
- Eigenständig und zügig arbeiten, der Nutzer wartet ungern. Nur nachfragen, wenn die Antwort das Ergebnis grundlegend ändert oder Geld kostet.
- **Ablauf:** Thema und Fakten (Quellen, Stand) → Drehbuch → drei wirklich verschiedene Stiltests, nummeriert nebeneinander → Wahl des Nutzers → bauen → eine Prüfrunde → „Go“ → rendern → alles nach `00_Hochladen/` → im Chat schicken. Gerendert wird erst nach dem „Go“.
- **Prüfen:** eine Runde mit zwei bis drei Agenten (Hook und Viralität, Animationsfehler, Kamera und Übergänge). Behoben wird nur, was ein Zuschauer beim normalen Ansehen merkt. Agenten sparsam einsetzen.
- Nie vorkommen dürfen: Objekte, die ineinanderstecken, durch etwas hindurchgehen oder mitten in der Bewegung umspringen, Flackern, verdeckte Hauptobjekte, angeschnittene Schrift, Zahlen ohne Karte, Unklares. Übergänge müssen sehr sauber sein.
- Werkzeuge: Three.js, Blender, Canvas-2D, Remotion und GSAP (Plugins seit 02.01.2027 installiert), ElevenLabs (Tom), Soundza und Epidemic Sound, Higgsfield nur mit vorher genannten Kosten. Kein CapCut, keine weiteren Programme vorschlagen.

## Sprache und Texte

- Alles in flüssigem, korrektem Deutsch und ganzen Sätzen, nichts Abgehacktes, keine Gedankenstrich-Ketten. Nur im Drehbuch sind die Abschnitte B, C, E, G und H Stichpunkte.
- Drehbuch `<ordner>/Drehbuch_*.md`: A drei Hooks, B beste Hook mit Begründung, C Drehbuch, D Sprechertext, E Szenenplan, F Higgsfield-Prompts (nur wenn gebraucht), G Animation und Kamera, H Ton, I Beschreibung, dazu Faktencheck mit Quellen.
- Social-Texte in `<ordner>/social/Texte.md`, jeder in einem eigenen Codeblock: TikTok (nur Beschreibung, kein Titel), Instagram, Facebook, YouTube-Titel, YouTube-Beschreibung, angepinnter Kommentar. Kurz: zwei bis drei Sätze, eine Frage, eine Zeile Quellen mit „Stand: TT.MM.JJJJ“. Höchstens 5 Hashtags mit #function, bei YouTube 7 bis 8.
- Der Nutzer lädt selbst hoch. Nach jedem fertigen Video: Eintrag in `kit/hochladen.json` (neuestes oben), `node kit/hochladen.mjs`, pushen, dann Video, Thumbnail und Texte schicken. Videos dort höchstens 42 MB, beim Link die Länge in Sekunden nennen. Hochgeladenes aus der Liste löschen.

## Aufbau jedes Videos

- 1080 × 1920, 50 oder 60 Bilder/s, 60 bis 90 Sekunden, kurze Videos mit 30 bis 45 Sekunden sind in Ordnung. H.264 CRF 14, Ton −14 LUFS.
- Der Einstieg ist der stärkste Teil: Bewegung und kräftige, echte Geräusche ab Bild 0, die Hook nennt den Täter („2027 greift dir …“).
- Jedes Video endet mit einer Frage an die Zuschauer und läuft als **nahtloser Loop** in Bild, Ton und Satz wieder in den Anfang. Kein Outro, kein „function.“ im Video. Vor dem Verschicken letztes und erstes Bild vergleichen.
- **Kein gesprochener Folgen-Aufruf.** Nur etwa in der Mitte die kleine Blase „Folgen“ direkt über dem Profilbild (Spitze x 953, y 942, rechte Kante höchstens x 1004).
- Sachlich, ruhig, hochwertig, **nicht kindisch**. Gesichtslose Figuren in echten Proportionen, keine echten Personen, keine Parteilogos, politisch neutral. Keine roten Wellenringe.
- 2D-Motion: nicht zu schnell, eine Hauptbewegung zugleich, Umbauten 0,7 bis 1,15 s, wichtige Zahlen 1,5 bis 2 s ruhig, aber nie länger als etwa 1 s völliger Stillstand.
- Quizvideos: eine Frage bleibt offen, die Schlussfrage greift sie auf, die Lösung kommt später als Antwort auf den angepinnten Kommentar. Durchgehende Fahrt mit wechselnden Orten, an jeder Station ein bewegtes Ereignis.
- Es gibt keinen festen Look. Gemocht: hell, modern, detailreich, filmisches Licht, echte Materialien, „Scheinwerfer bei Nacht“, 2D-Motion als App, direkte schöne Übergänge ohne Zwischenwelt. Abgelehnt für ernste Themen: Knete, Pop-up-Buch, Holzfiguren.

## Schrift und sichtbarer Bereich

- Alle neuen Videos benutzen die Textebene `schrift/` (Anleitung `schrift/ANLEITUNG.md`): nur Inter Tight, weiß, linke Kante x 84, Titel ab y 288, Untertitel und Quelle y 1390 bis 1575, höchstens 2 Zeilen.
- TikTok zeigt nur x 52 bis 1028. Oben ist bis y 250 alles verdeckt, rechts liegen ab y 953 die Knöpfe (x 895 bis 1010), unten ab y 1589 Untertitel und Beschreibung.

## Stimme und Ton

- ElevenLabs „Tom Magic“ (`xouqnknI7nCiPaJ9gwt8`, eleven_v4, Audio-Tags), zwei Takes, Wortzeiten per Transkription, Kosten nicht erfragen. Natürliches Tempo, keine Pausen herausschneiden, wichtige Zahlen aussprechen.
- Standardmusik „Displaced“ (110 BPM, `wirecard/sfx/epidemic/music_displaced.48k.wav`), auf dem Handy hörbar: Sub-Bass −8 dB, sanft ducken. Die Musik darf an passenden Stellen anziehen oder kurz aussetzen. Zu laut heißt: Effekte leiser, nicht die Musik. Nicht gemocht: düstere und Lounge-Musik.
- Geräusche: echte Aufnahmen (Soundza, auf dem PC Epidemic mit `node kit/epidemic.mjs`), frame-genau, klar unter der Stimme, kein Geräusch ohne sichtbare Bewegung, Wiederholungen nur an Schlüsselstellen, nicht in jedem Video dieselben. `sfx/` nie ins Repository, Quellen in `<ordner>/SOUNDS.md`. Der Epidemic-Schlüssel liegt nur auf dem PC (`~/.function-secrets/epidemic_key`).

## Thumbnail „Galerie A“

- 1080 × 1920, Wichtiges in y 285 bis 1635, warmes Hellgrau, oben links klein das Thema in Großbuchstaben, darunter zweizeiliger Titel (Inter Tight 600, 48 px), groß das freigestellte Motiv aus dem Video, unten mittig „function.“ in Rot #E01E2B (Poppins Medium). Eintrag in `thumbs/galerie.html` (`DATA`), Motiv nach `thumbs/motive_modell/`, dann `DIR=motive_modell node thumbs/render_galerie_alle.mjs <name>`. Nie als erstes Bild im Video. Logo-Dateien: `emblem/marke/final/`.

## Rendern

- **Chat auf dem PC** (`C:\Users\sertk\function`, GTX 1060): `git pull`, rendern mit `node render-pc.mjs <ordner>`, Server `node kit/server.mjs` (Port 8780), Python über `"$LOCALAPPDATA/Programs/Python/Python313/python.exe"`.
- **Chat in der Cloud** erreicht den PC nicht. 2D-Videos hier auf der CPU in vier Prozessen rendern; 3D über `pc-auftrag.json` (läuft nur, solange das Fenster „function. rendern“ offen ist) oder nach ausdrücklichem Ja zu Karte und Stundenpreis auf einem gemieteten Rechner (Runpod, privat, höchstens 0,34 $ je Stunde, danach löschen; `kit/MIETRECHNER.md`).
- Prüfen ohne volles Rendern: `node kit/sample.mjs <seite> <ordner>` (Kontaktbögen). Jede Canvas-Schrift vorher mit `document.fonts.load()` laden. `renderFrame(f)` darf nicht von der Reihenfolge abhängen.
- three bleibt auf 0.170 (n8ao, three-mesh-bvh, rapier, pathtracer passen nur dazu; Vorlage `kit/libtest.html`). Figuren: `abschiebung/src/human.js`, `figuren/quaternius/`.

## Foto-Beiträge (Slides)

- Nur auf Wunsch: 3:4 in 1440 × 1920, `slides/slides.html`, Logo unten mittig in Weiß, keine Seitenzahl. Einzelheiten in `CLAUDE_Archiv.md`.
