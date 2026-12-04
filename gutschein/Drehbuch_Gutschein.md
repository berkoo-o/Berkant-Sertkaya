# Dein Gutschein läuft ab (Kurzvideo, etwa 32 s) – Drehbuch, Stand 04.12.2026

Look: Knete (aktueller Standard), lila Knetplatte mit cremefarbener Oberseite, Pastellfarben, Rot nur für den roten Faden. Der rote Faden ist die rote Fristlinie, die vom Geschenk bis zum letzten Tag der Frist läuft.

## A – Drei Hook-Varianten

1. „Dieser Gutschein läuft ab, und du merkst es nicht.“
2. „Wie lange gilt eigentlich ein Gutschein?“
3. „Auf deinem Gutschein steht ein Jahr? Das gilt oft gar nicht.“

## B – Beste Hook

Variante 1. Sie klingt nach Verlust, und dazu sieht man den Gutschein. Jeder hat zu Weihnachten einen bekommen oder verschenkt, deshalb fühlt sich fast jeder angesprochen und schaut weiter. Variante 3 kommt als Überraschung in der Mitte des Videos vor.

## C – Drehbuch

| Zeit | Bild | Ton und Text |
|---|---|---|
| 0–3 s | Nah am Geschenk mit Gutschein auf der Knetplatte, daneben ein Weihnachtsbaum. Der Gutschein steckt in der Schleife. | „Dieser Gutschein läuft ab, und du merkst es nicht.“ |
| 3–9 s | Die Kamera fährt ruhig zur Seite. Vier Kalenderblöcke 2026, 2027, 2028 und 2029 stehen in einer Reihe, die rote Linie beginnt am Geschenk. Große Zahl „3 Jahre“. | „Ein Gutschein ohne Datum gilt drei Jahre.“ |
| 9–17 s | Die rote Linie läuft nicht ab dem Geschenk, sondern springt erst zum Jahresende 2026 und zieht sich dann bis zum Block 2029. Dort klappt ein Kalenderblatt „31. Dez.“ hoch. Große Zahl „31.12.2029“. | „Die Frist startet aber erst am Ende des Jahres. Bekommst du ihn an Weihnachten 2026, gilt er bis zum 31. Dezember 2029.“ |
| 17–24 s | Ein zweiter Gutschein mit dem Aufdruck „1 Jahr gültig“ steht auf einem Podest. Ein Richterhammer aus Knete klopft, und die Klapptafel kippt von „1 Jahr“ auf „zu kurz“. | „Und steht nur ein Jahr drauf? Gerichte haben so kurze Fristen schon gekippt, zum Beispiel bei Amazon.“ |
| 24–29 s | Die Kamera fährt zurück auf die ganze Platte. Hinter dem Block 2029 bekommt der alte Gutschein einen roten Stempel „verjährt“. | „Nach drei Jahren kann der Laden aber ablehnen.“ |
| 29–32 s | Totale über alles, Titel oben, dann die 2D-Outro. | „Wie viele vergessene Gutscheine liegen bei dir?“ |

## D – Sprechertext für Tom (Tom Magic, eleven_v4, natürliches Tempo)

```
[curious] Dieser Gutschein läuft ab, und du merkst es nicht. [explaining] Ein Gutschein ohne Datum gilt drei Jahre. Die Frist startet aber erst am Ende des Jahres. [short pause] Bekommst du ihn an Weihnachten 2026, gilt er bis zum 31. Dezember 2029. [curious] Und steht nur ein Jahr drauf? [explaining] Gerichte haben so kurze Fristen schon gekippt, zum Beispiel bei Amazon. [short pause] Nach drei Jahren kann der Laden aber ablehnen. [warm] Wie viele vergessene Gutscheine liegen bei dir?
```

Das sind 66 Wörter, gesprochen etwa 28 bis 30 Sekunden, mit Outro rund 32 Sekunden.

## E – Szenenplan

Eine Knetplatte mit drei Stationen nebeneinander, damit nichts verdeckt wird: links das Geschenk unter dem Baum, in der Mitte die vier Kalenderblöcke als Zeitstrahl mit der roten Linie davor auf dem Boden, rechts das Podest mit dem Gutschein „1 Jahr gültig“ und dem Richterhammer. Kleine Büsche an den Ecken, ein paar Schneehäufchen. Eine Knetfigur läuft auf einer geschlossenen Runde hinten um die Platte, nie vor den Stationen.

## F – Higgsfield-Prompts (nur falls Referenzbilder gewünscht, sonst nicht nötig)

Das Video wird komplett in Three.js gebaut. Falls du Referenzbilder möchtest, kostet jedes etwa 0,25 Credits.

- Startbild: `Claymation diorama on a purple clay plate with cream top, pastel colors, a gift box with a paper gift voucher tucked in the ribbon next to a small snowy fir tree, four clay calendar blocks 2026 2027 2028 2029 in a row, a thin red line on the ground, soft studio light, dark violet background, fingerprints and dents in the clay, 9:16`
- Bewegung: `Slow smooth camera truck from the gift box along the calendar blocks, the red line grows along the ground, gentle, no cuts`

## G – Animation und Kamera

- Ruhige Fahrt von links nach rechts über die drei Stationen, am Ende zurück in die Totale. Fokuslicht folgt der Kamera.
- Die rote Linie wächst über den Boden und folgt der Platte. Der Sprung zum Jahresende wird als kleiner Bogen gezeigt, damit klar ist, dass die ersten Tage nicht zählen.
- Die Tafel „1 Jahr“ → „zu kurz“ kippt als Klapptafel über die waagerechte Achse (wie bei `blackfriday/src/bf.js`). Der Hammer schwingt nur über dem Podest und berührt nichts außer der Unterlage.
- Der Stempel „verjährt“ kommt von oben und setzt sauber auf dem Gutschein auf, ohne einzudringen.
- Überlagerungen wie gewohnt: große Zahl mit Erklärzeile oben links, weiße Untertitelzeile, Quellenzeile mit „Modell vereinfacht“, Logo „function.“ unten links.

## H – Übergänge und Sounddesign

- Musik „Radar Focus“ wie eingestellt, −14 LUFS.
- Ein leiser Whoosh bei jeder Kamerafahrt (drei Stück), ein Papierrascheln beim Gutschein am Anfang, ein Holzklopfen beim Hammer, ein dumpfer Stempel bei „verjährt“, Pop und Glocke in der Outro. Sonst nichts.

## I – TikTok-Titel, Beschreibung und Hashtags

- Titel: Dein Gutschein läuft ab
- Beschreibung: Ein Gutschein ohne Datum gilt drei Jahre, und die Frist beginnt erst am Jahresende. Einer von Weihnachten 2026 gilt also bis zum 31.12.2029. Sehr kurze Fristen wie ein Jahr haben Gerichte schon gekippt. Wie viele vergessene Gutscheine liegen bei dir? 👇
- Hashtags: #function #wissen #gutschein #weihnachten #verbraucher

## Faktencheck mit Quellen

1. Ansprüche verjähren regelmäßig nach drei Jahren (§ 195 BGB), die Frist beginnt mit dem Schluss des Jahres, in dem der Anspruch entstanden ist (§ 199 Abs. 1 BGB). Für Gutscheine ohne Ablaufdatum gilt das ebenso. Quelle: [Verbraucherzentrale, Gutscheine als Geschenk](https://www.verbraucherzentrale.de/wissen/vertraege-reklamation/kundenrechte/gutscheine-als-geschenk-so-lange-sind-sie-gueltig-13861). ✅
2. Beispiel: Gutschein an Weihnachten 2026, Frist läuft ab 31.12.2026 und endet mit Ablauf des 31.12.2029. ✅
3. Eine Befristung auf ein Jahr hat das OLG München bei Amazon-Geschenkgutscheinen für unwirksam erklärt (Urteil vom 17.01.2008, Az. 29 U 3193/07). Quellen: [IHK-Merkblatt Gutscheine](https://www.ihk.de/blueprint/servlet/resource/blob/4445190/ead9881ae2c9091bb1ecbc6c91b31c5a/merkblatt-gutscheine--data.pdf), [PC-Welt](https://www.pcwelt.de/article/1122970/gerichtsurteil-amazon-gutschein-darf-nicht-verfallen.html). ✅ Im Video steht deshalb „Gerichte haben so kurze Fristen schon gekippt“ und nicht „ist immer verboten“, denn bei Gutscheinen für bestimmte Leistungen oder Termine können kürzere Fristen zulässig sein.
4. Nach Ablauf der Verjährung muss der Händler weder einlösen noch auszahlen, er kann sich auf die Verjährung berufen (LG Oldenburg, 20.08.2013, Az. 16 S 702/12); alles Weitere ist Kulanz. Quellen: [Verbraucherzentrale Hamburg](https://www.vzhh.de/themen/einkauf-reise-freizeit/gutscheine/gutscheine-unbegrenzt-gueltig), [Verbraucherzentrale Niedersachsen](https://www.verbraucherzentrale-niedersachsen.de/wissen/vertraege-reklamation/kundenrechte/gueltigkeitsdauer-von-gutscheinen-regeln-ausnahmen-und-tipps-bei-problemen-119855). ✅ Im Video steht bewusst „kann der Laden ablehnen“, weil manche Läden kulant sind.
