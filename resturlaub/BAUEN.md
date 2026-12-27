# Resturlaub – Bau und Stand (27.12.2026)

„Silvester will dir deinen Resturlaub klauen“, 1080 × 1920, 50 Bilder/s, 48,00 s (2400 Bilder), nahtloser Loop, reine 2D-Motion in der Kalender-App-Welt von `urlaub2027/`. Verbindlich ist `Drehbuch_Resturlaub.md`. Der Film ist gebaut, die Befunde der Prüfrunde sind eingearbeitet, **gerendert wird erst nach dem Go des Nutzers**.

## Idee der Übergänge

Ein cremefarbenes Ding wandert durch den ganzen Film und wird immer zum nächsten: fünf Tageskacheln → Hinweis → Mustermail → Zeile im Postfach → leerer Suchrahmen → Schalter „Du / Arbeitgeber“ → Band, das sich in fünf Kacheln im Urlaubskonto teilt → Foto → Daumenbild auf der Karte „Urlaubs-Check“ → Karte schrumpft und teilt sich wieder in die fünf Kacheln der Zeile. Rot gibt es nur an der Lösch-Zeile, am dritten Markerstrich und am Plus der Folgen-Blase.

## Dateien

| Datei | Inhalt |
|---|---|
| `src/zeit.js` | alle Zeiten (aus `voice/worte.json`), `L = 48` |
| `src/basis.js` | Zeichnen, Kurven, Teilbilder in linearem Licht, Hintergrund, Korn (eigene Kopie) |
| `src/teile.js` | Rechtecke, Karten, Symbole, Tageskachel, Teilen in fünf, gleichmäßige Fahrt |
| `src/tag.js` | Tagesansicht: Zeile mit „Löschen“, Datumsrad, Stunden, Sekundenuhr, Hinweis |
| `src/post.js` | Mustermail mit Marker, Postfach, Suche, „0 Treffer“, Aufgabe mit Schalter |
| `src/konto.js` | Urlaubskonto, Extratage, Foto, Sucherrahmen, Karte „Urlaubs-Check“ |
| `src/video.js` | Reihenfolge der Ebenen, `setT(t)`, `renderFrame(f)` |
| `src/ov.js` | Titel, Untertitel, Quellen, Folgen-Blase über `schrift/schrift.js` |
| `ereignisse.mjs` → `ereignisse.json` | 22 Geräuschpunkte für den Ton |
| `vorschau.mjs` | Vorschau mit Ton, 540 × 960, 25 Bilder/s |

`ereignisse.json`: `t` in Sekunden (0 bis 48), `x` von −1 (links) bis 1 (rechts), `dauer` bei Bewegungen. `zeile_zieht` beginnt bei 47,34 s und läuft über die Naht bis 1,72 s. „liste_haelt“ (19,00 s) und „blatt_haelt“ (47,00 s) liegen dort, wo das Auge den Stillstand sieht, nicht am rechnerischen Ende der Fahrt. Wer die Zahl der Mails (`POST`, `ZIEL` in `post.js`) oder der Stationen auf dem Datumsrad (`JAHR` in `tag.js`) ändert, passt `MONATE` und `RAD` in `audio_resturlaub.py` mit an. Der Umsprung „31. Dezember“ → „1. Januar“ bei 7,30 s hat kein eigenes Ereignis. **Nach jeder Änderung an `zeit.js`: `node resturlaub/ereignisse.mjs`**, danach den Ton neu mischen.

## Naht

Die Zeile wird schon ab 47,34 s gezogen und ist in Bild 0 mitten in der Bewegung. `naht(t)` rechnet Zeiten nach der Mitte des Films auf negative Werte um. Sonnen (eine Umdrehung in 48 s), Sekundenuhr (23:59:54 bis 23:59:59, dann 00:00:00) und Schreibmarken (1 s) passen von selbst. Titel und Untertitel des Einstiegs stehen am Schluss schon vor der Naht.

## Prüfen und Rendern

- Kontaktbogen: `node resturlaub/film.mjs <ziel.jpg> "0:48:0.4" 8 270 15`, Übergang fein: `"26.88:28.08:0.04" 8 340 10` (Zeitliste oder `von:bis:schritt`, nicht mischen).
- Volle Einzelbilder: `node resturlaub/film.mjs <ordner> "0,2.6,11.3" 16 einzeln`.
- Vorschau mit Ton: `node resturlaub/vorschau.mjs` → `vorschau/Resturlaub_Vorschau.mp4` (rund eine Minute, 5 MB). Stürzt ein Tab ab, weil die Grafikkarte belegt ist, einfach noch einmal starten.
- Fertig rendern (erst nach dem Go): `node render-pc.mjs resturlaub`, Einstellungen in `render.json`.

## Stand

- Alle neun Szenen fertig, Texte und Quellen wie im Drehbuch, Folgen-Blase 25,32 bis 27,22 s.
- Vorschau (1200 Bilder) auf Sprünge gemessen: Ausreißer nur bei gewollten Textwechseln und beim Fotoblitz. Naht: Bild 2399 zu Bild 0 unterscheidet sich um 2,35, die Nachbarbilder um 2,35 und 2,36.
- Mischung `mix_resturlaub_music.flac` liegt bereit, 48,000 s.
