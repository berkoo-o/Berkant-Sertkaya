# Bauanleitung „Nur Männer ab 45“ (2D-Motion auf Canvas, nur YouTube)

- **Idee:** Ein einziges Bild trägt den Film: 100 gezeichnete Wähler, ein Regler für das Alter, einer für das Geschlecht. Jede Änderung der Auswahl ändert das Ergebnis darunter.
- **Vier Aufstellungen** (`PLAN` in `src/video.js`): B großes Feld (Einstieg, „66 von 100“, Schluss), S kleines Feld mit Balken, Q vier Gruppen, M Männer ab 45 mit Säulen und Schere. Die Figuren wandern als Welle von jung nach alt.
- **Auswahl** (`WAHL`): Alter und Geschlecht als Anteile 0 bis 1. Daraus ergeben sich Regler, heller Bereich, Lichtkante und welche Figuren leuchten.
- **Zeiten:** nur `src/zeit.js`; Titel und Untertitel `src/ov.js` (eine stehende erste Zeile und eine wechselnde zweite Zeile mit `UNTEN`), Zahlen `src/daten.js`, Zeichenhilfen und WebGL-Stufe (12 bis 16 Teilbilder in linearem Licht, Körnung) `src/basis.js`.
- **Regeln:** alle sieben Parteien immer im selben Maßstab, unter 5 Prozent mit Nachkommastelle, beim Gruppenwechsel fallen die Balken erst auf null, sonst steht der neue Titel über alten Zahlen. Vergleichslinie „alle Wähler zusammen“ nur in der ersten Gruppe.
- **Ansehen:** `node maenner45/film.mjs <ausgabe.jpg> "0,1,2" 6 480 8`, im Browser `http://localhost:8780/maenner45/video.html?spiel`.
- **Ton:** `python maenner45/audio_maenner45.py -v`. **Thumbnail:** `node maenner45/thumb.mjs`, dann `DIR=motive_modell node thumbs/render_galerie_alle.mjs maenner45`.
- **Rendern:** `CRF=17 TABS=6 JE_BROWSER=1 node kit/render_three.mjs rendern maenner45`.
