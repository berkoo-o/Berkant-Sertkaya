# Textebene der function.-Videos (Stand 25.12.2026)

Vorschlag, gilt als Standard, sobald der Nutzer ihn bestätigt hat. Bilder: `Vorschlag.jpg`, `Vergleich.jpg`. Zum Ausprobieren: `http://localhost:8780/schrift/muster.html?bild=nacht|saal|schwarz|karte&z=quiz|titel|zahl|volt|gedanke`, mit `&app=tiktok|reels|shorts` liegt die Bedienfläche darüber, ohne `z` und mit `&spiel` läuft die Bewegung.

## Einbau in ein Video

1. In `video.html` **nach** dem `<style>`-Block: `<link rel="stylesheet" href="../schrift/schrift.css">`. Die alten Regeln für `.t`, `.n`, `#sub`, `#src`, `#shade` und `#cta` samt Poppins können weg, der HTML-Aufbau bleibt gleich.
2. Bildart am `body`: `bild-nacht`, `bild-hell`, `bild-schwarz` oder `bild-warm`, bei Quizvideos zusätzlich `quiz`. Passt keine, `--ton`, `--oben` und `--unten` selbst setzen (Kontrast unten).
3. In `src/ov.js` nur noch die Daten: `import {textebene} from '../../schrift/schrift.js';` und `export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN, WORTE});`. Die Formate von `TITEL`, `SUB` und `FOLGEN` sind die bisherigen, `QUELLEN` ist `[[ab, 'ganzer Text'], …]`.
4. Einheiten kleiner setzen: `15.000<i class="r">Volt</i>`. „328 → 245“ genügt als Text, der Pfeil wird gezeichnet. Mit `{neu: Sekunde}` als fünftem Eintrag erscheint die neue Zahl genau auf dem gesprochenen Wort. Läuft eine Zahl über echte Zwischenwerte (zum Beispiel durch die Jahre), `zaehle(element, wert, laeuft)` benutzen.
5. `#ov` bekommt keine Deckkraft, keinen Filter und keine Verschiebung, sonst wirkt der Verlauf nicht. Wird die Textebene einzeln als durchsichtige PNG aufgenommen (`kit/textebene.mjs`), gehört die Klasse `ebene` an den `body`.

## Schrift, Größe, Lage

Eine Familie: **Inter Tight** (800 für Titel und Zahlen, 600 für alles Kleinere, 700 nur in der Folgen-Blase). Poppins steht nur noch auf dem Thumbnail. Alles beginnt an derselben linken Kante, **x 84**. „y“ ist die Oberkante der Großbuchstaben.

| Element | Schrift | Lage | Grenze |
|---|---|---|---|
| Titel | 800, 104 px | y 288, zweite Zeile y 396 | 2 Zeilen, 912 px breit (etwa 17 Zeichen) |
| Große Zahl | 800, 168 px, Einheit 84 px | y 288, statt des Titels | 1 Zeile, 912 px |
| Unterzeile | 600, 42 px | 38 px unter Titel oder Zahl | möglichst 1 Zeile |
| Zeichenleiste (Quiz) | 6 Felder zu 48 px | y 288 bis 336, Titel im ganzen Video auf y 366 | nur Quizvideos |
| Untertitel | 600, 48 px | y 1400 und 1458, Einzeiler immer oben | 2 Zeilen, 806 px breit (etwa 34 Zeichen) |
| Quelle | 600, 24 px, Weiß 86 % | y 1540 | 1 Zeile, etwa 65 Zeichen |
| Folgen-Blase | 700, 37 px | x 798 bis 1004, Spitze x 953 / y 942 | etwa in der Mitte des Videos |

## Kontrast

- Schrift immer weiß, nie dunkel. Der Verlauf multipliziert das Bild mit seinem eigenen Farbton, der Himmel bleibt blau, der Sand warm. Er bleibt im ganzen Video gleich.
- Zielwert ohne Schatten: Weiß gegen den Hintergrund im Mittel mindestens 5 : 1, auf den hellsten 5 % mindestens 4 : 1. Gemessen auf den vier Testbildern: Titel, Zahlen und Untertitel 5,2 bis 20,7 im Mittel und mindestens 4,1 auf den hellsten Stellen, nur die Quelle liegt nachts knapp darunter (3,9).

## Zeilen und Texte

- Umbruch nach Sinn: vor Präposition, Artikel oder Bindewort und nach Satzzeichen, nie zwischen Zahl und Einheit, kein einzelnes Wort in einer Zeile. Das macht `schrift.js`; `|` erzwingt einen Umbruch.
- Untertitel in Halbsätzen: lieber ein Sinnabschnitt in zwei Zeilen als drei kurze Häppchen hintereinander. Sätze über etwa 65 Zeichen gleich in `SUB` nach den Wortzeiten teilen, die Automatik ist nur das Netz.
- Der Titel sagt mehr als der Untertitel und wiederholt ihn nie wörtlich.
- „…“, –, Tausenderpunkt und Komma wie im Deutschen: 15.000, 12,5 %, 03. bis 22.12.2026.

## Dauer und Bewegung

- Titel mindestens 1,5 s, Zahlen mindestens 1,8 s, nach dem Erscheinen eines neuen Werts noch mindestens 1 s. Zwischen zwei Titeln rund 0,2 s Pause.
- Der erste Titel steht in Bild 0 fertig da und am Ende wieder genauso (Loop).
- Titel: Zeilen steigen 22 px in 0,42 s und blenden in 0,22 s ein, die zweite 0,06 s, die Unterzeile 0,16 s später. Ausblenden in 0,16 s ohne Bewegung.
- „328 → 245“: 328 allein in Weiß, dann der Pfeil, 0,25 s später 245, dabei geht 328 auf 64 % zurück. Kein Hochzählen, die Zwischenwerte wären falsche Zahlen.
- Untertitel: Lücke unter 0,3 s = harter Wechsel, der alte Satz bleibt bis dahin stehen. Nur an echten Pausen 0,10 s ein und 0,12 s aus. Verlauf und Quelle bewegen sich nicht.

## Platz in der Szene

- Hinter dem Text ruhig halten: x 84 bis 996, y 288 bis 480 (mit zweizeiligem Titel und Unterzeile bis 540, im Quiz bis 620), unten y 1390 bis 1565. Schilder und Schriftzüge mindestens 40 px Abstand. Stößt etwas an, die Kamera ändern, nicht die Schrift.
- Steht eine Zahl schon in der Szene, kommt sie nicht noch einmal als große Zahl darüber.

## Sicherheitszonen (1080 × 1920)

| App | Verdeckt | Woher | Ergebnis |
|---|---|---|---|
| **TikTok** | links und rechts je 52 px, oben bis y 250, Knöpfe x 895 bis 1010 ab y 953, automatische Untertitel y 1589 bis 1703, Name ab y 1730 | am iPhone des Nutzers gemessen, 25.12.2026 | alles frei |
| **Instagram Reels** | oben 270, seitlich 65; unten 672 bei Anzeigen, für normale Reels nennen Werkzeuge 250 bis 461 | [Socialync](https://www.socialync.io/tools/safe-zones/instagram-reels), [Hopper HQ](https://www.hopperhq.com/blog/instagram-reel-size/), [ContentStudio](https://contentstudio.io/blog/instagram-reel-size), [AI Carousels](https://www.aicarousels.com/free-tools/instagram-safe-zone-checker) | oben frei; nach der strengsten Angabe (ab y 1459) können zweite Untertitelzeile und Quelle verdeckt sein |
| **YouTube Shorts** | bei Anzeigen oben 288, unten 672, links 48, rechts 192; für normale Shorts nennen Werkzeuge oben 120 bis 210, unten 270 bis 461 | [Google, Anzeigen-PDF](https://services.google.com/fh/files/misc/universalsafezones-youtube.pdf), [Hopper HQ](https://www.hopperhq.com/blog/youtube-shorts-dimensions/?amp=1), [Social Rails](https://socialrails.com/sizes/youtube/shorts), [AI Carousels](https://www.aicarousels.com/free-tools/youtube-safe-zone-checker) | wie bei Reels |

Für normale Reels und Shorts gibt es keine offiziellen Pixelmaße, die Angaben der Werkzeuge widersprechen sich. Die Lage richtet sich deshalb nach TikTok. Klarheit bringt nur je ein Bildschirmfoto eines eigenen Reels und Shorts. Die Folgen-Blase zeigt nur bei TikTok auf das Profilbild.

## Nie

- „function.“ im Video, Kasten oder Balken hinter Untertiteln, einzelne Wörter hervorheben, Federn oder Wackeln, roter Zierstrich am Titel.
- Eine zweite Schrift, kursiv, Großbuchstaben-Titel, mittige Untertitel, dunkle Schrift.
- Text oberhalb von y 270, unterhalb von y 1575 oder unten rechts von x 890.
- Zwei Titel gleichzeitig, Titel mit drei Zeilen, Titel unter 80 px (dann kürzer formulieren).
