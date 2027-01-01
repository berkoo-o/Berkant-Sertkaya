# Stiltest „Kennst du alle 6 Zeichen an deinem Auto?“ (Teil 2 des Zeichen-Quiz, 26.12.2026)

Teil 1 (`zeichen/`, Quiz bei Nacht) ging viral. Für Teil 2 entstehen drei wirklich verschiedene Stile, der Nutzer wählt einen. Jeder Stil liefert **ein Standbild** und **einen Clip** mit demselben Inhalt, damit er vergleichen kann.

## Inhalt (für alle drei gleich)
Zeiten aus `autozeichen/voice/test_zeit.js` importieren (`import {T} from '../autozeichen/voice/test_zeit.js'`), **alle** Bewegungen daran hängen: Die Zeiten werden später gegen die echten Wortzeiten getauscht, der Clip muss dann ohne Änderung stimmen.
1. **„Fährst du damit bei Schnee, kostet dich das sechzig Euro und einen Punkt.“** Schon in Bild 0 ist die Reifenflanke mit der erhabenen Prägung **M+S** groß zu sehen. Auf „Schnee“ Schnee oder Eis, auf „sechzig“ und „Punkt“ je ein deutlicher Akzent.
2. **„Denn M plus S allein reicht seit Oktober 2024 nicht mehr.“** M+S wird auf „nicht“ entwertet (stilgerecht, nicht einfach ein rotes X drüber).
3. **„Auf deinem Winterreifen muss dieser Berg mit Schneeflocke stehen.“** Das Alpine-Symbol erscheint groß: Umriss eines Bergs mit **drei Gipfeln** (der mittlere am höchsten), darin eine **sechsstrahlige Schneeflocke**. Auf dem Reifen erhaben im selben Schwarz, nur durch Licht lesbar.

Texte über die gemeinsame Textebene (`schrift/ANLEITUNG.md`, `schrift/schrift.js`, `schrift.css`, Quizvariante): Titel „Kennst du|alle 6?“, Unterzeile „Zeichen an deinem Auto“, bis `T.ende1`; danach „M+S|reicht nicht mehr“ mit Unterzeile „seit dem 1. Oktober 2024“; danach „Dieses Zeichen|muss drauf“. Untertitel wie gesprochen, „60 Euro“ und „M+S“ als Ziffern bzw. Zeichen. Quelle: „§ 36 StVZO, Bußgeldkatalog · Modell vereinfacht“. Zeichenleiste mit sechs Feldern wie in Teil 1 (`zeichen/src/leiste.js`), Feld 1 füllt sich am Schluss mit dem Alpine-Symbol.

## Messlatte
- Hochwertig, erwachsen, detailreich, **nicht kindisch, kein Spielzeug**. Handybildschirm: Das Hauptmotiv erkennt man in einer halben Sekunde. Nicht düster, das Motiv ist immer gut beleuchtet.
- **Ruhige, flüssige Bewegung**: möglichst nur eine Hauptbewegung zugleich, Umbauten 0,7 bis 1,15 s, wichtige Dinge 1,5 s ruhig stehen lassen. Keine hektischen Zooms.
- Keine Fehler: nichts steckt ineinander, springt, flackert, schwebt, wird angeschnitten. Schrift nie verzerrt oder verdeckt.
- Keine Marken, kein Hersteller auf Reifen und Auto, kein echtes Kennzeichen, kein „function.“. Echte Reifenflanke: weitere Prägungen wie Größe `205/55 R16 91H`, `TUBELESS`, `RADIAL`, `OUTSIDE`, ein erfundenes neutrales Muster statt Firmenname, feine Rippen, Scheuerrand.
- Sichtbarer Bereich TikTok: x 52 bis 1028; Titel und Leiste y 288 bis 620, Hauptmotiv zwischen y 620 und 1380, Untertitel und Quelle y 1390 bis 1575 ruhig halten; Knöpfe rechts ab x 895 / y 950.
- Jedes Bild hängt nur von t ab (`window.setT(t, n)` bzw. wie in den Vorlagen), `window.ready = true`, wenn alles geladen ist.

## Dateien und Regeln
- Nur diese eigenen Dateien anlegen: `stiltests/<name>.html`, `.js`, `.mjs` (dazu bei Bedarf weitere mit demselben Namensanfang) sowie `stiltests/bilder/<name>.png` (1080 × 1920, voll belichtet) und `stiltests/bilder/<name>.mp4` (720 × 1280, 25 Bilder/s, Länge `T.dauer`, ohne Ton). Vorlagen zum Aufbau: `stiltests/maenner_1_hifi.*` (Three.js) und `stiltests/urlaub_5_app.*` (Canvas 2D). Andere Ordner nur lesen, nichts committen, nichts pushen.
- Der Server läuft schon auf Port 8780 (nicht neu starten, nicht beenden). Grafikkarte: GTX 1060 mit 6 GB, drei Agenten teilen sie sich, also **höchstens ein Browser gleichzeitig**, zum Prüfen wenige Teilbilder und kleine Größe. Ein Clipbild soll höchstens rund 1 s Rechenzeit brauchen.
- Python: `"$LOCALAPPDATA/Programs/Python/Python313/python.exe" -X utf8`. Lange Befehle als Datei schreiben. Temporäres nach `C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/<name>/`.
- **Selbst ansehen:** Kontaktbogen und Standbild mit Read öffnen, streng beurteilen, nachbessern, bis es wirklich gut ist. Zwei bis drei Runden genügen, keine Kleinigkeiten endlos polieren.
- Bericht zum Schluss: höchstens 150 Wörter, was gebaut ist, Rechenzeit je Bild, bekannte Schwächen, Befehl zum Neu-Rendern des Clips.
