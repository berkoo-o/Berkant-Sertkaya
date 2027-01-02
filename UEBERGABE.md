# Übergabe: function. (Stand 02.01.2027)

Für jede neue Sitzung, die ohne Vorwissen weitermachen soll. Die Regeln stehen in `CLAUDE.md` und gehen allem vor, der Stand aller Videos, offene Punkte, Termine und Ideen in `STATUS.md`. Die langen früheren Fassungen liegen in `archiv/` und werden nur gezielt durchsucht.

- **In Arbeit auf dem PC seit 02.01.2027: Führerschein-Quiz „Dein Führerschein verpetzt dich“ (`fuehrerschein/`).** Der Nutzer hat im PC-Chat den Stil 2D-Motion gewählt, dazu neuer Einstieg, andere Musik, 52,36 s. Bauanleitung `fuehrerschein/BAUEN.md`, Text und Fakten `fuehrerschein/Drehbuch_Fuehrerschein.md`. **Im Cloud-Chat bitte nicht parallel bauen.**

## Schnellstart

**Auf dem PC (bevorzugt):** Claude-App, neuer Chat im Ordner `C:\Users\sertk\function`, vor der ersten Nachricht den PC statt der Cloud auswählen.

1. `git pull`, dann `STATUS.md` lesen.
2. `node kit/server.mjs` im Hintergrund starten.
3. Vor jedem Render nachsehen, ob schon einer läuft. Läuft der Bilddienst für Testbilder (`node kit/bilddienst.mjs`, Port 8781), lässt `touch kit/.bilddienst_pause` neue Testbilder warten. Dann den selbst gestarteten Dienst beenden, rendern, ihn neu starten und die Datei löschen.

**In der Cloud:** Der PC ist von dort nicht erreichbar. Drehbuch, Code, Stimme, Ton und kleine Testbilder gehen, die Grafik läuft aber nur auf dem Prozessor. Reine 2D-Videos lassen sich mit Freigabe dort fertig rendern (Muster `aendert2027/render_cloud.mjs`, mit Remotion und GSAP `aendert2027/v2/render.mjs`). Alles andere entsteht auf dem PC: entweder im PC-Chat, oder der Auftrag kommt in `pc-auftrag.json` (`{"title", "folder", "task": "render"}`, mehrere mit `"queue"`, anhalten mit `"pause"`) und der Nutzer klickt doppelt auf „function. rendern“. Bleibt das Fenster offen, startet es neue Aufträge von selbst. Das Ergebnis kommt als Commit „PC-Render: …“.

**Satz für einen neuen Chat:**
> Arbeite auf dem Branch `claude/nice-galileo-neyrpn` weiter. Lies zuerst `CLAUDE.md`, `UEBERGABE.md` und `STATUS.md`.

**So arbeitet der Nutzer:** Er schreibt kurz, oft vom Handy, und will früh etwas sehen und ehrliche Zeiten hören. Flackern, Rauschen, Schiefes und unsaubere Übergänge fallen ihm sofort auf. Bei Korrekturen wird nur die betroffene Stelle neu gerendert und eingesetzt.

## Einrichtung in einem neuen Account

1. **GitHub** verbinden (claude.ai → Einstellungen → Connectors) und der Claude-GitHub-App Zugriff auf `berkoo-o/Berkant-Sertkaya` geben.
2. **Connectors:** ElevenLabs (die Stimme „Tom Magic“ muss im Konto liegen), Epidemic Sound (heißt in Claude „Sound“), Soundza, Higgsfield, Metricool (nur zum Auswerten), Runpod (nur für freigegebene Mietrechner).
3. **Cloud-Umgebung:** Netzwerk „eingeschränkt“, Paketmanager und MCP-Server erlaubt, zusätzlich `elevenlabsusercontent.com`, `audiocdn.epidemicsound.com` und `d8j0ntlcm91z4.cloudfront.net`.
4. **PC:** bleibt, wie er ist. „function. rendern“ hängt nicht am Claude-Account.
5. **Kommt nicht mit:** Chatverläufe, geplante Aufgaben, Artefakte und alle `sfx/`-Dateien. Die fertigen Mischungen `mix_*.flac` liegen bei den meisten Videos im Repository.
6. **ChatGPT Codex** hat eine eigene Anleitung in `AGENTS.md`.

## Inhaltliche Wünsche, die nicht in CLAUDE.md stehen

- **Politik bleibt neutral:** Fraktionen in ihren Farben (AfD blau), keine Parteilogos, keine Flaggen (Ausnahmen waren Themen, die davon handeln, wie NATO und Dexit). Nicht belegte Zahlen entfallen, Hochrechnungen sind gekennzeichnet.
- Im Bild stehen keine Zahlen, die Tom nicht sagt.
- **Stimme nur im Ganzen neu aufnehmen.** Einzeln nachgesprochene Sätze klangen beim Ordnungsruf und beim Zeichen-Quiz hörbar anders. `zeichen/stimme_neu.py` setzt eine neue Aufnahme ohne neuen Render auf die alten Bildzeiten.
- Eigene Titelbilder übernimmt TikTok nur bei Business-Konten und YouTube nur bei freigeschalteten Shorts-Thumbnails. Bei YouTube ist sonst das erste Bild des Videos das Titelbild.

## Bausteine zum Wiederverwenden

- **Nachricht vom selben Tag:** 2D-Lagekarte `kuba/src/karte.js`.
- **2D-Motion als App:** `urlaub2027/src/basis.js` (auch Grundlage von `aendert2027/` und `resturlaub/`).
- **2D-Motion in einer Einstellung (Remotion, GSAP):** `aendert2027/v2/src/werk.js` mit Schlüsselbildern `K()`, Münzen, Zählwerk, farbigem Licht und Teilbildern in linearem Licht; Stationen in `film.js`, in denen jede Form aus der vorigen entsteht.
- **Fahrzeuge und Militär:** rotes Auto `autozeichen/modelle/wagen.glb`, Panzer, Hubschrauber, Jet, Transporter und Soldaten in `nato_fahnen2/modelle/`, weitere Modelle in `zeichen3/modelle/`.
- **Stadt mit spielerischen Einstürzen (Blender):** `ohnesteuern/blender/STADT.md`.

## Technische Lehren

**Flackern und Fehlbilder**
- Flächen, die genau aufeinanderliegen, gegeneinander versetzen. Die nahe Kameragrenze nicht zu klein, die ferne nicht zu knapp wählen. Ragt eine Ecke der Bodenplatte genau in die Kameraebene, kann ein riesiges Dreieck aufblitzen.
- Auch Karten und Umrisse dürfen nur von `t` abhängen. Typischer Fehler: ein Wert der vorigen Kameradrehung. Vorwärts und rückwärts gerenderte Bilder vergleichen.
- Die Grafikkarte erzeugt manchmal ein einzelnes Lichtblitz- oder Dunkelbild, das in der Vorschau fehlt. Deshalb jedes fertige Video prüfen (`kit/film_pruefen.sh`), Ausreißer über 1 mit `kit/bildfix.py` (für 50 Bilder/s) ersetzen. Dafür muss nicht neu gerendert werden. `signalstats` von ffmpeg schlägt dabei falsch aus.
- Ändert sich eine geladene Datei, gelten bei `kit/render_three.mjs` und `kit/blender_pc.mjs` die alten Bilder nicht mehr. Kurz vor Schluss also keine gemeinsamen Module anfassen.

**Tempo auf der GTX 1060**
- 2D mit sechs Browsern (`TABS=6 JE_BROWSER=1`): rund 20 Minuten für 46 Sekunden, 10- bis 14-mal so schnell wie `render-pc.mjs`, weil das Packen der PNG-Bilder sonst nur auf einem Kern läuft.
- Three.js-Nachtfahrten: 50 bis 65 Minuten je Video. Mehrfachbelichtung mit 96 Teilbildern: rund 45 Minuten für 67 Sekunden.
- Blender: 3 Stunden (`kennzeichen/`) bis 9 Stunden (`konto/`). Innenräume mit viel Metall und vielen Lampen sind teuer, deshalb die Zeit je Bild messen, bevor die Szene ausgebaut wird.

**Blender (Cycles)**
- Mindestens 16 Strahlen je Pixel, Entrauscher mit Normalen-Pass und `denoising_prefilter = 'FAST'` (sieht aus wie `'ACCURATE'`, halbiert die Zeit), dazu immer der Zeitfilter (`"filter": 2` oder `3` in `render.json`). Sonst „kochen“ Kanten und kleine Schrift. Der OptiX-Filter lässt Körnung in der Unschärfe stehen.
- Vorschauen mit 4 Strahlen rauschen. Das dem Nutzer dazusagen.
- Steht in `render.json` ein Block `"blender"`, rendert `node render-pc.mjs <ordner>` über `kit/blender_pc.mjs`, Meldungen stehen in `pc-out/<ordner>/blender.log`. Muster für den Aufbau: `konto/`, `krieg/`, `silvester_bilanz/`.

**Windows**
- Pillow hat kein libraqm: Text ohne `features`, `language` und `direction` zeichnen, arabische Zeichen fertig geformt. Keine symbolischen Verknüpfungen. Schriften für Blender müssen im Repository liegen.
- Vor einem PC-Auftrag aus der Cloud die Kette mit wenigen Bildern in einem frischen Klon testen (`FUNCTION_EINMAL=1`, `"upload": []`).

**Cloud-Render (nur auf ausdrücklichen Wunsch)**
- Jeder Browser rechnet auf einem Kern, deshalb drei bis vier nebeneinander. Nie gleichzeitig Standbilder rendern, sonst geht der Speicher aus und Abschnitte werden mit schwarzem Hintergrund fertig.
- Der Container startet zwischen zwei Antworten neu, abgehängte Prozesse (`nohup`, `setsid`) sind dann weg. Als Hintergrundaufgabe in Abschnitten starten und denselben Befehl nach einem Abbruch wiederholen.

**Mietrechner (Runpod), Anleitung `kit/MIETRECHNER.md`**
- Jede Freigabe gilt nur für das genannte Video. Karte und Preis nennen, auf das Ja warten, danach löschen. Bisher privat 0,22 bis 0,34 $ pro Stunde, im Rechenzentrum 0,72 bis 0,89 $; 1,39 $ war ihm zu teuer. Ein Video kostete bisher rund 0,40 bis 3,20 $.
- Vorher alles einmal klein aus einem frischen Auszug des Repositorys laufen lassen. Ein fehlender Ordner (`schrift/`) hat zwei Stunden und rund 1,60 $ gekostet.
- Steht im Protokoll fünf Minuten lang dieselbe Zeile, sofort nachsehen. Erkennt Blender die Karte nicht, obwohl `nvidia-smi` sie zeigt: löschen und einen anderen Rechner nehmen.

**Ton**
- Musik lässt sich ohne neuen Render tauschen: neu mischen und mit dem Bild zusammensetzen.
- Der Epidemic-Connector verweigerte seit dem 17.12.2026 Downloads. Auf dem PC hilft `kit/epidemic.mjs`, in der Cloud bleiben vorhandene Dateien und Soundza.
- Bei 110 BPM ergeben 24 Takte genau 52,36 s, 26 Takte 56,73 s und 29 Takte 63,27 s.

## Weitere Befehle

Die wichtigsten stehen in `CLAUDE.md`. Hinweise zu Umgebungsvariablen stehen jeweils im Kopf des Skripts.

| Zweck | Befehl |
|---|---|
| Ein Standbild | `node kit/still.mjs "<ordner>/<seite>.html?…" <bild.jpg>` |
| Mehrere Zeitpunkte | `node kit/multi.mjs "<ordner>/<seite>.html" <ordner> "t1,t2,…"` |
| Ganzes Video alle 0,3 s, dann Kontaktbögen | `node kit/sample.mjs <ordner>/<seite>.html <bildordner> 0.3 4`, `bash kit/kontaktbogen.sh <bildordner> <präfix>` |
| Angeschnittene Stationen, ruckartige Schwenks | `node kit/cutcheck.mjs <ordner>/<seite>.html 0.1` |
| Einzelne Bilder im fertigen Video tauschen | `kit/bilder_ersetzen.py`, `kit/bildfix.py` |
| Film ohne Text zum fertigen Video machen | `kit/rohfilm_fertig.py` (Filter, Textebene, Schnitt, Ton) |
| Prüfrunde mit drei Agenten (Vorlage) | `kit/film_pruefen.workflow.js`, Arbeitsordner im Kopf anpassen |
| Upload-Eintrag nur für YouTube, oder Video noch nicht fertig | in `kit/hochladen.json` `"nur": "YouTube"` oder `"wartet": "<Grund>"` |
| Cloud-Render | `bash kit/final_cloud.sh <seite> <arbeitsordner> <bilder> <ton.flac> <ausgabe.mp4> <fps>` |
| Videos in Teilen zusammensetzen | Git Bash `cat x.mp4.part* > x.mp4`, Windows `copy /b x.mp4.part01 + x.mp4.part02 x.mp4` |

## Kosten und Git

- **ElevenLabs:** rund 800 Credits je Take von 90 Sekunden, die Transkription ist kostenlos. Higgsfield- und Runpod-Guthaben vor Gebrauch abfragen, hier steht absichtlich kein Stand.
- **Git:** nur auf `claude/nice-galileo-neyrpn`. Dateien über 95 MB legt `render-pc.mjs` in Teilen ab. `kit/__pycache__` und `sfx/` nie committen.
