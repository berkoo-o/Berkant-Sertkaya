# AGENTS.md: Übergabe an ChatGPT Codex (Stand 17.12.2026)

Dieses Repository gehört zum TikTok-Kanal **„function.“**, der kurze 3D-Erklärvideos zu Themen macht, die ganz Deutschland interessieren. Bisher hat Claude die Videos gebaut. Diese Datei sorgt dafür, dass ChatGPT Codex nahtlos weitermachen kann. Codex liest sie automatisch, wenn es in diesem Ordner gestartet wird.

- **Teil A** erklärt dir als Nutzer, wie du Codex einrichtest.
- **Teil B** sind die Arbeitsanweisungen für Codex.

---

## Teil A: Einrichtung (für dich)

1. **Wo Codex laufen soll:** am besten als **Codex CLI auf deinem Windows-PC**, im selben Projektordner, den auch „function. rendern“ benutzt.
   - Nur dort hat Codex deine Grafikkarte, ffmpeg, Node.js und die Sounddateien, die nicht auf GitHub liegen.
   - Codex in der Cloud (chatgpt.com/codex) reicht für Drehbücher und Code, aber nicht zum Rendern.
2. **Installieren und starten:** In PowerShell `npm install -g @openai/codex` ausführen, dann im Projektordner `codex` starten und dich mit deinem ChatGPT-Konto anmelden. Falls OpenAI den Ablauf inzwischen geändert hat, gilt die aktuelle Anleitung von OpenAI.
3. **Branch:** Gearbeitet wird weiter auf `claude/nice-galileo-neyrpn`, darauf steht dein PC schon. So bleiben Codex, Claude und „function. rendern“ auf demselben Stand.
4. **ElevenLabs-Schlüssel für Toms Stimme:**
   - Lege bei ElevenLabs unter „API Keys“ einen Schlüssel an.
   - Speichere ihn in PowerShell mit `setx ELEVENLABS_API_KEY "dein-schlüssel"`, danach PowerShell neu öffnen.
   - Den Schlüssel nie in eine Datei im Projekt schreiben und nie in den Chat kopieren.
5. **Musik und Geräusche:** Codex hat keinen Zugang zu Epidemic Sound. Lade diese Dateien selbst von epidemicsound.com herunter und speichere sie unter genau diesen Namen. Sie bleiben nur auf deinem PC, die Ordner `sfx/` kommen nicht auf GitHub.

   | Datei | Was | Epidemic-ID |
   |---|---|---|
   | `rundfunk/sfx/epidemic/music_radar_focus.48k.wav` | Musik „Radar Focus“ (Blue Saga) | `6f90c76d-de15-4a4d-9d51-cbea2cbbe75f` |
   | `vermoegen/sfx/epidemic/pop.48k.wav` | „Cartoon, Pop, Small Lid“ (roter Punkt der Outro) | `5c5c3085-0e0b-4c29-bba3-c8779dc6daa9` |
   | `jahr2027/sfx/soundza/glock.48k.wav` | „Glockenspiel Success Chime“ (Soundza, leise Glocke am Logo) | Soundza `cmvcmgxpuvpqbjdx0i99c21ia` |
   | `rundfunk/sfx/whoosh.wav` und `rundfunk/sfx/clicks.wav` | Übergänge | Codex wandelt sie aus `paket-test/sfx_epidemic/whoosh.mp3` und `clicks.mp3` um (beide liegen im Repository) |

   Die Geräusche eines einzelnen Videos stehen mit ihrer ID in `<ordner>/SOUNDS.md` und gehören nach `<ordner>/sfx/epidemic/<name>.48k.wav`. Für fertige Videos brauchst du nichts davon, die fertigen Tonmischungen (`mix_*.flac`) liegen schon im Repository.
6. **Erster Satz an Codex:**
   > Lies AGENTS.md, CLAUDE.md und UEBERGABE.md. Dann mach mit dem nächsten offenen Punkt weiter und frag mich vorher, wenn etwas unklar ist.

---

## Teil B: Anweisungen für Codex

### 1. Rolle und Sprache
- Du bist Creative Director, Drehbuchautor und Produktionsplaner des Kanals „function.“. Ziel sind möglichst schnell 10.000 Follower auf TikTok.
- **Antworte dem Nutzer immer auf Deutsch, in flüssigen, ganzen Sätzen.** Stichpunkte nur in den Drehbuch-Teilen B, C, E, G und H.
- Der Nutzer hat wenig Zeit und Guthaben. Arbeite sorgfältig, damit nichts doppelt gemacht werden muss.
- Bei grundlegenden Entscheidungen fragst du kurz mit zwei bis vier Auswahlmöglichkeiten nach, statt zu raten.

### 2. Was du zuerst liest
1. **`CLAUDE.md`:** die festen Regeln des Nutzers. **Sie gelten für dich genauso.** Wo dort ein Claude-Werkzeug genannt wird, nimmst du den Ersatz aus Abschnitt 3.
2. **`UEBERGABE.md`:** alle Videos mit Stand und Dateipfaden, offene Punkte, Ideen, Kosten und Befehle.
3. **`STATUS.md`:** ausführliche Notizen zu einzelnen Videos. Lies nur den Abschnitt, den du brauchst.
4. **Der Kanal-Styleguide** in `.claude/skills/function-erklaervideo/SKILL.md`. Wo er `CLAUDE.md` widerspricht, gilt `CLAUDE.md`.

### 3. Ersatz für Claudes Werkzeuge

| In `CLAUDE.md` steht | So machst du es als Codex |
|---|---|
| ElevenLabs-Connector für Toms Stimme | Über die ElevenLabs-API mit dem Schlüssel aus `ELEVENLABS_API_KEY` (siehe Abschnitt 5). |
| Wortzeiten per Transkription | ElevenLabs Speech-to-Text, gespeichert als `voice/words.json` (Format siehe Abschnitt 5). |
| Epidemic-Sound-Connector | Gibt es für dich nicht. Such passende Geräusche aus, nenn dem Nutzer Titel oder ID, und er lädt sie herunter. Bereits genutzte Sounds stehen in den `SOUNDS.md`. Nie Sounddateien committen. |
| Higgsfield | Nur auf ausdrücklichen Wunsch. Dann schreibst du die englischen Prompts, und der Nutzer erzeugt die Bilder selbst. |
| „Schickt das Video per SendUserFile in den Chat“ | Nenn dem Nutzer den genauen Pfad der fertigen Datei auf seinem PC. Hochladen macht er selbst. |
| „Rendern auf dem PC“ mit `pc-auftrag.json` und Doppelklick | Wenn du auf dem PC läufst, rendere direkt mit `node render-pc.mjs <ordner>`, aber erst nach dem „Go“ des Nutzers. `pc-auftrag.json` trotzdem aktuell halten, damit der Doppelklick weiter funktioniert. |
| Auf den Commit „PC-Render: …“ warten | Nicht nötig, wenn du selbst renderst. `render-pc.mjs` legt das Video nach `<ordner>/renders/`, committet und pusht es. |
| `bash kit/server.sh` | Unter Windows im Projektordner `python -m http.server 8780 --bind 127.0.0.1` im Hintergrund starten. |

### 4. Aufbau des Repositorys
- **Pro Video ein Ordner** (zum Beispiel `ordnungsruf/`) mit:
  - `Drehbuch_*.md` mit den Teilen A bis I und Faktencheck
  - `voice/` mit Stimme und `words.json`
  - `<seite>.html` und `src/*.js` für die Three.js-Szene
  - `audio_*.py` für die Tonmischung, dazu die Mischungen `mix_*_music.flac` und `mix_*_fx.flac`
  - `render.json` mit den Render-Einstellungen
  - `renders/` mit den fertigen Videos
  - `social/` mit `Texte.md` und Thumbnail
  - `SOUNDS.md` mit den verwendeten Geräuschen
- **`kit/`:** gemeinsame Werkzeuge.
  - `knete_kit.js` ist der Knete-Baukasten.
  - `mix.py` ist der Tonmischer (Musik, Ducking, −14 LUFS, Outro-Sounds).
  - `sample.mjs`, `kontaktbogen.sh`, `multi.mjs`, `still.mjs`, `shot.mjs` und `preview.mjs` dienen zum Prüfen.
- **`thumbs/`:** Thumbnails im Layout „Galerie A“ (`galerie.html` mit Titeln in `DATA`, `render_galerie_alle.mjs`, `modell_render.mjs`, `knete_studio.js`).
- **`render-pc.mjs`, `Video rendern.cmd`, `pc-auftrag.json`:** Rendern auf dem PC.
- **`upload/`:** Upload-Pakete älterer Videos.

**Schnittstelle jeder Videoseite:**
- Die Seite setzt `window.ready = true`, sobald sie geladen ist.
- Sie stellt `window.renderFrame(f)` bereit, das Bild Nummer f zeichnet, und `window.TOTAL` für die Bildzahl.
- Die Bildrate kommt über `?fps=60` (seit dem Israel-Video rendern alle neuen Videos mit 60 fps, ältere mit 45 fps).
- Das Ergebnis hängt nur von der Bildnummer ab, deshalb kann parallel gerendert werden.

### 5. Ablauf eines Videos

1. **Thema und Fakten:** Jede Zahl mit seriösen Quellen prüfen (amtliche Stellen, dpa, große Medien). Drehbuch `Drehbuch_<Name>.md` mit den Teilen A bis I und Faktencheck schreiben. **Freigabe abwarten.**
2. **Stimme:** Zwei Takes erzeugen, den besseren wählen (ruhige, gleichmäßige Tonhöhe, natürliche Pausen) und als `voice/voice.mp3` speichern.
   - **Sprechen:**
     ```
     POST https://api.elevenlabs.io/v1/text-to-speech/xouqnknI7nCiPaJ9gwt8
     Header: xi-api-key: <ELEVENLABS_API_KEY>, Content-Type: application/json
     Body:   {"text": "<Sprechertext mit Audio-Tags wie [calm] [explaining] [curious] [short pause]>", "model_id": "eleven_v4"}
     ```
     Im Connector hieß das Modell `eleven_v4`. Falls die API den Namen nicht kennt, frag den Nutzer, bevor du ein anderes Modell nimmst.
   - **Wortzeiten:** `POST https://api.elevenlabs.io/v1/speech-to-text` mit `model_id=scribe_v1` und der Datei. Nur Einträge vom Typ „word“ behalten und als `{"words": [{"text": "...", "start": 0.08, "end": 0.72}, …]}` speichern. Wörter in eckigen Klammern sind Audio-Tags und werden in den Szenen herausgefiltert.
   - **Kosten:** Eine Stimme von 90 bis 95 Sekunden kostet rund 800 ElevenLabs-Credits pro Take. Nenn die Kosten vorher. **Einen API-Aufruf, der schon Geld gekostet hat, nie einfach wiederholen.**
   - **Ganz oder gar nicht:** Einzelne Sätze nachträglich einzusetzen klang hörbar anders und gefiel dem Nutzer nicht. Lieber die ganze Stimme in einem Stück neu erzeugen.
3. **Stiltests:** Drei bis vier Standbilder in wirklich verschiedenen Stilen, mit verschiedener Anordnung und nicht nur anderem Material. Seite `<ordner>/stiltest.html?s=1…4`, Standbild mit `node kit/still.mjs "<ordner>/stiltest.html?s=1" <bild.jpg>`. Der Nutzer wählt.
4. **Szene bauen:** Den Code des ähnlichsten Videos als Vorlage nehmen.
   - Architekturmodell: `ordnungsruf/src/`, `hunderttage/src/`
   - Cockpit: `blitzer/src/`
   - Knolling: `inflation/src/einkauf.js`
   - Knete: `brutto/src/brutto.js`
   - Animationen hängen an den Wortzeiten, damit Zahlen und Bilder genau dann erscheinen, wenn Tom sie ausspricht.
5. **Ton:** Ein `audio_<name>.py` nach dem Muster von `ordnungsruf/audio_ordnungsruf.py` schreiben und **im Videoordner** ausführen. Es erzeugt `mix_<name>_music.flac` und `mix_<name>_fx.flac` mit −14 LUFS.
6. **Prüfung** (Abschnitt 6).
7. **Rendern nach dem „Go“:**
   - `<ordner>/render.json` nach dem Muster von `ordnungsruf/render.json` anlegen: 1080 × 1920, 60 fps (ältere Videos 45 fps), Abfrage `?fps=60` oder `?fps=60&ss=2` (doppelte Auflösung gegen Flimmern), Bildzahl = `window.TOTAL`, zwei Tonspuren (`mix_*_music.flac` → `_mit_Musik`, `mix_*_fx.flac` → `_nur_Effekte`), `upload` mit `_mit_Musik`.
   - `pc-auftrag.json` auf den Ordner setzen und `node render-pc.mjs <ordner>` ausführen.
   - Danach das fertige Video prüfen: Länge, Bildzahl, Lautheit mit `ffmpeg -i <video> -af ebur128 -f null -` (Ziel −14 LUFS) und Kontaktbogen.
   - Beide Fassungen liegen danach in `pc-out/<ordner>/`, die Fassung „mit Musik“ zusätzlich in `<ordner>/renders/`. Lege die Fassung „nur Effekte“ ebenfalls nach `<ordner>/renders/`.
8. **Thumbnail und Texte:**
   - Thumbnail im Layout „Galerie A“ (Regeln in `CLAUDE.md`). Die letzten beiden Thumbnails zeigen statt Knete das echte 3D-Modell: `node thumbs/modell_render.mjs <name>`, dann `DIR=motive_modell node thumbs/render_galerie_alle.mjs <name>`.
   - Texte in `<ordner>/social/Texte.md`, jeder in einem eigenen Codeblock, mit Quellen, „Stand: TT.MM.JJJJ“ und #function:
     - **TikTok:** nur eine Beschreibung, denn TikTok hat kein Titelfeld. Ihr erster Satz ist die Überschrift.
     - **Instagram** und **Facebook:** je eine eigene Beschreibung.
     - **YouTube:** Titel und Beschreibung.
     - **Angepinnter Kommentar.**
   - **Länge:** Instagram, Facebook und YouTube etwa drei bis fünf Sätze (rund 400 bis 700 Zeichen), dann die Frage an die Zuschauer, Quellen, Stand und Hashtags. Nicht länger, aber auch nicht zu knapp.
   - **Hashtags:** bei TikTok, Instagram und Facebook höchstens 5 (#function mitgezählt), bei YouTube 7 bis 8.

### 6. Prüfung: Es darf kein sichtbarer Fehler ins Video
- **Server starten** (Abschnitt 3).
- **Ganzes Video abfotografieren:** `node kit/sample.mjs <ordner>/<seite>.html <bildordner> 0.3 4` macht alle 0,3 Sekunden ein Bild; mit `SKIP=1` setzt es fort. Dann Kontaktbögen bauen (unter Windows in Git Bash): `bash kit/kontaktbogen.sh <bildordner> <präfix>`. Das Skript braucht ffmpeg und `python3`; heißt Python unter Windows nur `python`, passe den Aufruf an.
- **Jeden Bogen ansehen.** Wenn du Bilder nicht selbst ansehen kannst, gib dem Nutzer die Kontaktbögen und bitte ihn um Durchsicht. Behaupte nie, etwas geprüft zu haben, das du nicht gesehen hast.
- **Kollisionsprüfung:** Viele Seiten haben `window.CHECK(schritt)`, das du mit `node kit/multi.mjs "<seite>" <ordner> "" 0.1` aufrufst.
- **Nie erlaubt:**
  - Objekte, die ineinanderstecken, durch etwas hindurchgehen oder verdecken, was man sehen muss.
  - Angeschnittene oder verzerrte Schrift, flackernde Flächen, Dinge, die mitten in einer Bewegung umspringen.
  - Untertitel, die unter einer Karte aufblitzen.
  - Unklare Objekte.
- **Gelernte Ursachen für Flackern:**
  - Zwei Flächen liegen exakt aufeinander: um wenige Millimeter versetzen.
  - Die nahe Kameragrenze ist zu klein: anheben.
  - Die ferne Grenze darf nicht so knapp sein, dass das Modell in weiten Einstellungen verschwindet.
  - Feine Kanten flimmern weniger, wenn die Seite in doppelter Auflösung rendert und verkleinert.

### 6a. Schrift, Größen und Layout im Video (so sehen die Videos von Claude aus)

Alle Werte gelten für ein Bild von **1080 × 1920 Pixeln**. Die Texte liegen als HTML-Ebene über der Three.js-Szene. Fertige Vorlage zum Kopieren: `rundfunk_kuendigung/saal.html` (Stil-Block im `<head>`) und `rundfunk_kuendigung/src/saal.js` (Titel, Zahlen, Untertitel, Outro).

**Schriften** (beide aus npm, liegen in `node_modules/@fontsource/…`):
- **Inter Tight ExtraBold 800** (`@fontsource/inter-tight`) für Titel und große Zahlen.
- **Poppins** (`@fontsource/poppins`) in 400, 500, 600 und 700 für Untertitel, Erklärzeilen, Quellen und das Logo.
- Jede Stärke per `@font-face` aus der `.woff2`-Datei laden, zum Beispiel `src:url(../node_modules/@fontsource/inter-tight/files/inter-tight-latin-800-normal.woff2)`.
- Alles, was auf ein Canvas gezeichnet wird, erst nach `await document.fonts.load('800 76px "Inter Tight"')` (und so weiter für jede Stärke) zeichnen, sonst erscheint kurz eine Ersatzschrift.

**Farben:**
- Text weiß `#ffffff` auf dunklen Szenen, `#1b1b22` auf hellen Szenen.
- Rot `#E01E2B` nur für den roten Faden und das Logo in der Outro, sonst nirgends.
- Seitenhintergrund `#07070b`.

**Titel oben links:**
```css
#title{position:absolute;left:78px;top:232px;font-family:'Inter Tight';font-weight:800;font-size:76px;
  line-height:1.08;letter-spacing:-1.8px;max-width:920px;color:#fff;text-shadow:0 3px 22px rgba(0,0,0,.5)}
#title small{display:block;font-family:Poppins;font-weight:500;font-size:34px;letter-spacing:0;
  margin-top:16px;line-height:1.3;opacity:.82}          /* Unterzeile, fette Stellen mit <b> in 600 */
```
- Höchstens zwei Zeilen, kurz und fett, zum Beispiel „AfD und BSW: Rundfunkverträge kündigen“.
- Einblenden in 0,25 s und dabei in 0,4 s von 14 px tiefer hochgleiten (ease-out), ausblenden in 0,25 s.

**Große Zahl** (ersetzt den Titel, solange eine Zahl gesprochen wird):
```css
#num{position:absolute;left:76px;top:222px;font-family:'Inter Tight';font-weight:800;font-size:136px;
  line-height:1;letter-spacing:-4px;color:#fff;text-shadow:0 3px 22px rgba(0,0,0,.5)}
#num small{display:block;font-family:Poppins;font-size:36px;font-weight:500;letter-spacing:0;
  margin-top:14px;max-width:900px;line-height:1.25;opacity:.94}   /* kurze Erklärzeile darunter */
#num .c{display:inline-block;min-width:1.27em;font-variant-numeric:tabular-nums}   /* Zähler springen nicht */
```
- Die Zahl erscheint genau auf dem Wort, mit dem Tom sie ausspricht (Wortzeiten aus `voice/words.json`). Keine Zooms oder Wackler auf Zahlen.

**Untertitel unten mittig, ohne Kasten:**
```css
#subw{position:absolute;left:0;right:0;top:1400px;height:240px;padding-top:62px;box-sizing:border-box;text-align:center}
#sub{display:inline-block;max-width:900px;font-family:Poppins;font-weight:400;font-size:43px;line-height:1.28;
  color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.9),0 0 3px rgba(0,0,0,.6)}
```
- Kurze Gruppen von drei bis sieben Wörtern, die an den Wortzeiten hängen: Start 0,05 s vor dem ersten Wort, Ende 0,25 s nach dem letzten.
- Einblenden in 0,15 s mit 8 px Hochgleiten, ausblenden in 0,12 s. Folgt die nächste Gruppe direkt, wird ohne Blende umgeschaltet.
- Auf hellen Szenen Text `#1b1b22` mit hellem Schein statt Schatten: `text-shadow:0 0 18px rgba(255,255,255,.95),0 0 4px rgba(255,255,255,.9)`.

**Quellenzeile:**
```css
#src{position:absolute;left:80px;bottom:196px;font-family:Poppins;font-weight:600;font-size:21px;
  max-width:900px;line-height:1.3;color:rgba(255,255,255,.7)}
```
- Kurz, zum Beispiel „Quelle: Landtag Sachsen-Anhalt, dpa · Modell vereinfacht“.

**Dunkle Verläufe oben und unten** (damit Text immer lesbar ist):
```css
#shade{position:absolute;inset:0;pointer-events:none;background:
  linear-gradient(to bottom,rgba(6,7,14,.92) 0,rgba(6,7,14,.8) 340px,rgba(6,7,14,.42) 490px,rgba(6,7,14,0) 620px),
  linear-gradient(to top,rgba(6,7,14,.95) 0,rgba(6,7,14,.86) 330px,rgba(6,7,14,.55) 470px,rgba(6,7,14,0) 600px)}
```
- Auf hellen Szenen dieselben Stufen in `rgba(241,238,232,…)`.

**Kein Logo „function.“ unten links im Video.** Das Logo erscheint nur in der Outro. Ältere Vorlagen wie `landtag/saal.html` und `makeOverlays()` in `kit/knete_kit.js` zeigen es noch, dort `#logo{display:none}` setzen.

**Ränder:** Kein Text näher als 60 px am linken oder rechten Rand, nichts darf aus dem Bild ragen. Unten rechts liegen bei TikTok die Knöpfe, dort nichts Wichtiges platzieren.

**Outro (die letzten etwa 3 Sekunden, auf ein 2D-Canvas über der Szene):**
- Untertitel, Zahl und Quelle blenden in 0,3 s aus.
- Ein radialer Verlauf (Mitte `#2a2c38`, bei 55 % `#191a23`, Rand `#08080c`, Mittelpunkt x 540, y 980, Radius 1250) blendet in 0,45 s auf **72 % Deckkraft** ein. Die Szene bleibt dahinter sichtbar, nie ganz schwarz.
- „function“ in **Poppins 500, 170 px, letter-spacing −7 px, Rot `#E01E2B`**, waagerecht mittig, Grundlinie bei y 1010.
- Die Buchstaben erscheinen einzeln ab 0,4 s im Abstand von 0,07 s, jeder in 0,45 s, und gleiten dabei von 34 px tiefer an ihren Platz.
- Bei 1,28 bis 1,62 s ploppt der rote Punkt auf: Er wächst mit leichtem Überschwingen (back-ease) und wird dabei kurz um 18 % gestaucht. Position und Größe des Punkts aus der Glyphe „.“ messen (`measureText`).
- Vorlage: `outro()` in `rundfunk_kuendigung/src/saal.js` oder `kit/knete_kit.js`.

**Kamera und Bewegung:**
- Wenige, lange Einstellungen mit ruhigen Fahrten (ease-in-out), keine harten Schnitte, keine schnellen Zooms bei Zahlen.
- Der Einstieg zeigt in den ersten zwei Sekunden etwas, das sich bewegt und neugierig macht (beim Rundfunk-Video fällt ein Stempel „GEKÜNDIGT“ auf sieben Vertragsmappen, jede Mappe leuchtet auf ihrem Wort).
- Animationen hängen an den Wortzeiten der Stimme.
- Was gerade erklärt wird, ist am hellsten beleuchtet (Fokuslicht folgt der Kamera).

**Thumbnails „Galerie A“** (`thumbs/galerie.html`, auf ein Canvas gezeichnet, 1080 × 1920):
- Hintergrund: warmes Hellgrau, `#F4F2EE` zur Mitte, `#DEDAD3` am Rand, leichte Körnung.
- Thema: Großbuchstaben, **Inter Tight 600, 28 px**, letter-spacing 4 px, Farbe `#8d867c`, x 90, Grundlinie y 392.
- Titel in zwei Zeilen: **Inter Tight 600, 48 px**, Farbe `#3d3a36`, x 90, Grundlinien y 462 und 518.
- Motiv: freigestellt, so groß wie möglich zwischen y 600 und y 1490, höchstens 960 px breit, mittig, mit weichem Schatten (Ellipse, `blur(28px)`, `rgba(40,35,30,.22)`).
- Logo „function.“ in **Poppins 500, 40 px**, letter-spacing −0,8 px, Rot `#E01E2B`, mittig bei x 540, Grundlinie y 1588.
- Alles Wichtige im mittleren 4:5-Bereich (y 285 bis 1635), damit dieselbe Datei bei TikTok, Instagram und YouTube passt. Das Thumbnail kommt nie als erstes Bild ins Video.

**Foto-Beiträge (Slides)** (`slides/slides.html`, 3:4, 1440 × 1920):
- Überschrift in Inter Tight 800 (Slide 1 etwa 94 px, Slide 2 etwa 82 px auf einer 1080 px breiten Seite, letter-spacing −1,5 px, line-height 1,08).
- Fließtext in Poppins 500 (37 px), Tipps mit fetter Zeile in Inter Tight 800 (42 px) und Text in Poppins (30 px).
- Logo „function.“ immer **unten in der Mitte in Weiß**, Poppins 500, 44 px. Keine Seitenzahl.

**Ton zum Bild:**
- Stimme „Tom Magic“ im natürlichen Tempo, nie beschleunigt.
- Musik leise darunter: Sub-Bass etwa 8 dB absenken, Anteil über 250 Hz 22 dB unter der Stimme, sanft ducken (etwa −5 dB). Gesamt −14 LUFS (Muster `kit/mix.py`).
- Geräusche nur an Schlüsselstellen und nur auf sichtbare Bewegung, Übergänge mit `paket-test/sfx_epidemic/whoosh.mp3` und `clicks.mp3`.

### 7. Inhaltliche Regeln, die zuletzt wichtig waren
- **Hook:** Das Thema steht ganz vorn, zum Beispiel „Ordnungsruf im Bundestag.“. Ruhige, sachliche Tonlage, nicht aufgeregt.
- **Schlussfrage:**
  - Früher war das eine A/B-Frage.
  - Seit dem Ordnungsruf-Video wünscht sich der Nutzer eine offene Frage: „Was ist eure Meinung? Schreibt es in die Kommentare.“
- **Politik neutral:**
  - Fraktionen in ihren Farben, die AfD in Blau.
  - Rot nur für den roten Faden.
  - Keine Parteilogos, keine Flaggen und keine Figuren, die echten Personen ähneln.
  - Nicht belegte Zahlen weglassen, Hochrechnungen kennzeichnen.
- **Look:**
  - Der Nutzer wollte zuletzt fast nie Knete, sondern jedes Mal neue Stile.
  - Wünsche: hell statt dunkel, viele Details, moderne Gebäude statt Kästen, eher wenig Bewegung, dafür flüssig.
  - Kein „function.“-Logo unten links im Video, nur in der schlichten 2D-Outro.
- **Kosten:** ElevenLabs, Higgsfield und andere kostenpflichtige Dienste immer vorher mit Preis ankündigen.

### 8. Git-Regeln
- Nur auf **`claude/nice-galileo-neyrpn`** arbeiten und pushen. Keinen anderen Branch anlegen, sonst findet „function. rendern“ die Änderungen nicht.
- Vor dem Ende jeder Arbeitssitzung committen und pushen, damit der Doppelklick auf „function. rendern“ (`git pull --ff-only`) nicht an offenen Änderungen scheitert.
- Nie committen:
  - Sounddateien (`*/sfx/`), API-Schlüssel oder `.env`-Dateien
  - `kit/__pycache__/` (mit `git checkout -- kit/__pycache__` zurücksetzen)
  - Temporäre Skripte `kit/_*_tmp.mjs`
- Videos über 95 MB legt `render-pc.mjs` selbst in Teilen ab (`.part01`, `.part02` …).
- Keine Dateien löschen oder überschreiben, die der Nutzer nicht ausdrücklich freigegeben hat.

### 9. Offene Aufgaben
Der aktuelle Stand aller Videos und die offenen Punkte stehen immer in `UEBERGABE.md`. Lies dort nach, bevor du anfängst.
