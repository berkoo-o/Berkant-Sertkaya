# „1 Böller = 1 Verletzter“ – die Silvesternacht 2026/27 in Zahlen (Stand 01.01.2027)

52,4 s, 1080 × 1920, 50 Bilder/s, nahtloser Loop, Stil 4 „Der Morgen danach“ (Wahl des Nutzers vom 01.01.2027). Alle Zahlen sind vorläufig.

## A Drei Hook-Varianten

1. „Jeder dieser Böller steht für eine Einsatzkraft, die in der Silvesternacht verletzt wurde.“
2. „1.611 Mal rückt allein in Berlin die Feuerwehr aus, und das gilt als ruhige Nacht.“
3. „Schon drei Tage vor Silvester verliert ein Vierzehnjähriger Teile seiner Hand.“

## B Beste Hook: 1

- Bild und Satz sind dasselbe: Böller fallen, stapeln sich, werden zum Balkendiagramm
- Sofort klar, worum es geht, auch ohne Ton (Titel „1 Böller = 1 Verletzter“)
- Offene Frage im Kopf: Wie hoch werden die Stapel?
- Satz lässt sich in einer Schleife lesen („… aber denk daran: Jeder dieser Böller …“)

## C Drehbuch

| Zeit | Bild | Sprecher | Text im Bild |
|---|---|---|---|
| 0,0–4,4 | Neujahrsmorgen im Nebel, Böller fallen im Takt auf fünf Halter, Kamera fährt zurück | Jeder dieser Böller steht für eine Einsatzkraft, die in der Silvesternacht verletzt wurde. | 1 Böller = 1 Verletzter |
| 4,9–14,4 | Fünf Säulen, Zahlkarten schieben sich hinter den Böllern hoch | Bisher sind es mindestens 77: 28 in Berlin, 24 in NRW, 13 in Hannover und je sechs in Hamburg und Leipzig. | 77 |
| 14,5–19,2 | Böller drehen sich und färben sich um: blau, gelb, weiß | 71 sind von der Polizei, fünf von der Feuerwehr, eine vom Rettungsdienst. | 71 · 5 · 1 |
| 19,4–22,7 | Löschfahrzeug mit Blaulicht kommt aus dem Nebel und fährt vorbei | In Berlin rückt die Feuerwehr 1.611 Mal aus, | 1.611 |
| 22,8–25,4 | 60 Böller fallen als Uhr, Rakete läuft als Zeiger auf 25 | das ist etwa alle 25 Sekunden. | 25 Sekunden |
| 25,4–28,0 | 409 Handschellen fallen als Welle auf die Straße | Die Polizei nimmt dort 409 Menschen fest. | 409 |
| 28,9–33,5 | Zwei Grablichter und weiße Rosen im Schatten, Musik fast weg | Zwei Männer sterben durch Feuerwerk, einer in Niedersachsen, einer in Brandenburg. | 2 |
| 34,1–39,5 | Blauer Kinderhandschuh zwischen Papierresten | Und schon vor Silvester trifft es die Jüngsten: In Lübeck verliert ein Vierzehnjähriger Teile seiner Hand. | Lübeck |
| 39,7–42,9 | Gelber Kinderhandschuh hält einen Böller | In Unna explodiert ein Böller in der Hand eines Zwölfjährigen. | Unna |
| 43,6–47,2 | Zwei Stapel wachsen: 1.830 und 1.611 Einsätze | Und trotzdem sagt die Berliner Feuerwehr: Das hat sich in Maßen gehalten. | −12 % |
| 47,6–52,4 | Ein einzelner Böller steht auf der Straße, Kamera zieht weiter zu den leeren Haltern, die ersten Böller fallen | Sollte privates Feuerwerk verboten werden? Schreib es in die Kommentare, aber denk daran: | Verbieten? → 1 Böller = 1 Verletzter |

## D Sprechertext für Tom

Jeder dieser Böller steht für eine Einsatzkraft, die in der Silvesternacht verletzt wurde. Bisher sind es mindestens siebenundsiebzig: 28 in Berlin, 24 in Nordrhein-Westfalen, 13 in Hannover und je sechs in Hamburg und Leipzig. 71 sind von der Polizei, fünf von der Feuerwehr, eine vom Rettungsdienst.

In Berlin rückt die Feuerwehr tausendsechshundertelf Mal aus, das ist etwa alle 25 Sekunden. Die Polizei nimmt dort 409 Menschen fest.

Zwei Männer sterben durch Feuerwerk, einer in Niedersachsen, einer in Brandenburg. Und schon vor Silvester trifft es die Jüngsten: In Lübeck verliert ein Vierzehnjähriger Teile seiner Hand. In Unna explodiert ein Böller in der Hand eines Zwölfjährigen.

Und trotzdem sagt die Berliner Feuerwehr: Das hat sich in Maßen gehalten. Sollte privates Feuerwerk verboten werden? Schreib es in die Kommentare, aber denk daran:

Stimme: ElevenLabs „Tom Magic“, eleven_v4, Take 1 (51,12 s), drei zusätzliche kurze Pausen vor den Toten, vor den Kindern und vor dem Vergleich (`blender/plan.py`).

## E Szenenplan

- Eine einzige Straße, eine einzige Fahrt, kein Schnitt
- Straße wiederholt sich nach 49,76 m (acht Häuser), deshalb ist das letzte Bild gleich dem ersten
- Stationen in Fahrtrichtung: Säulen (0 m), Löschfahrzeug (Gegenverkehr), Uhr (10,8 m), Handschellen (15–23 m), Grablichter (30 m, Gehweg rechts), Fäustling Lübeck (34,9 m), Fäustling Unna (37,8 m), Vergleich (43 m), einzelner Böller (46,7 m), leere Halter (49,8 m)
- Zahlen stimmen im Bild: 77 Böller, 60 Böller in der Uhr, 409 Handschellen, 18 und 16 Böller im Vergleich (1 Böller = 100 Einsätze, gerundet)

## F Higgsfield-Prompts (nur falls gewünscht, im Video nicht benutzt)

- Start frame: “Foggy New Year's morning in a quiet German street, wet asphalt covered in red firecracker paper, five neat stacks of red firecrackers standing like a bar chart, low sun, shallow depth of field, cinematic, no people, no text.” Motion: “Slow dolly back, paper scraps drift in a light breeze.”
- Start frame: “Two red grave candles and three white roses on a kerb in front of an old apartment house at dawn, soft fog, muted colours.” Motion: “Very slow push-in, candle flames flicker.”

## G Animation und Kamera

- Böller im freien Fall mit echter Fallzeit und kleinem Hüpfer beim Aufsetzen
- Umfärben: eine Drehung um die eigene Achse, von unten nach oben
- Kamera: durchgehende weiche Bahn, an jeder Station ruhig, geringe Tiefenschärfe
- Nebel nimmt mit der Entfernung zu, tiefe warme Sonne, Kerzen im Hausschatten
- Keine Personen, keine Verletzungen: Kinder nur als leere, flach liegende Strickfäustlinge (bewusst keine geformten Handschuhe, die wirkten wie Hände), dort auch kein rotes Papier auf dem Boden

## H Übergänge und Sounddesign

- Alle Übergänge sind Weiterfahrten, keine Blenden
- Einstieg: jeder Böller mit eigenem Aufschlag, nach zwei Sekunden leiser
- Deutsches Martinshorn und Motor beim Vorbeifahren, Ticken der Uhr, Metall der Handschellen
- Bei den Toten und den Kindern tritt die Musik weit zurück
- Musik „Displaced“, 24 Takte, läuft über die Naht weiter; Geräusche in `SOUNDS.md`

## I TikTok-Beschreibung

Siehe `social/Texte.md`.

## Faktencheck

Die Artikel ließen sich hier nicht öffnen. Die Angaben stammen aus Suchergebnissen und sind am 01.01.2027 ein zweites Mal gegengeprüft.

| Aussage | Beleg |
|---|---|
| 28 verletzte Polizisten im Berliner Silvestereinsatz (weitere 11 im normalen Dienst, nicht mitgezählt), 409 Festnahmen | [Polizei Berlin](https://www.berlin.de/polizei/polizeimeldungen/2027/pressemitteilung.1757361.php), [Berliner Zeitung](https://www.berliner-zeitung.de/article/berlin-silvester-polizei-ermittlungsverfahren-pyrotechnik-10750584) |
| NRW 24: 23 Polizisten, dazu ein Feuerwehrmann im Kreis Wesel | [LZPD NRW](https://lzpd.polizei.nrw/presse/silvester-20262027-vorlaeufige-bilanz-der-polizei-in-nordrhein-westfalen), [Lokalklick](https://lokalklick.eu/2027/01/01/silvesterbilanz-nrw-friedliche-feiern-braende-und-gewalt/) |
| Hannover 13: 8 Polizei, 4 Feuerwehr, 1 Rettungsdienst | [regionalHeute](https://regionalheute.de/einsatzbilanz-der-polizeidirektion-hannover-zur-silvesternacht-1798801148/) |
| Hamburg 6, Leipzig 6 | [Presseportal](https://www.presseportal.de/blaulicht/pm/6337/6418749), [Antenne Sachsen](https://www.antennesachsen.de/beitrag/leipziger-silvesterbilanz-sechs-verletzte-polizisten-und-mehr-als-60-straftaten-897224/) |
| Summe 77 = 71 Polizei + 5 Feuerwehr + 1 Rettungsdienst | eigene Addition der gemeldeten Orte; eine bundesweite Gesamtzahl gab es noch nicht, deshalb „mindestens“ und „bisher“ |
| 1.611 Einsätze der Berliner Feuerwehr von 19 bis 6 Uhr, Vorjahr 1.830; „Das hat sich in Maßen gehalten“ | [Tagesspiegel/dpa](https://www.tagesspiegel.de/berlin/dpa-berliner-feuerwehr-zieht-positive-silvesterbilanz-16472379.html), [Berliner Zeitung](https://www.berliner-zeitung.de/article/hat-sich-in-massen-gehalten-berliner-feuerwehr-zieht-positive-silvesterbilanz-10749618); der Vorjahreswert steht nur in einer Quelle |
| etwa alle 25 Sekunden | 11 Stunden = 39.600 s, geteilt durch 1.611 = 24,6 s |
| −12 % | 1.611 zu 1.830 = −11,97 % |
| Zwei Tote: Saterland (Niedersachsen) und Karstädt (Brandenburg) | [ZDFheute](https://www.zdfheute.de/panorama/silvester-neujahr-2027-deutschland-100.html) |
| Lübeck, 28.12.: 14-Jähriger verliert Teile der Hand | [Tagesspiegel](https://www.tagesspiegel.de/gesellschaft/panorama/schwerer-unfall-in-lubeck-14-jahriger-verliert-wegen-boller-teile-von-hand-16462292.html) |
| Unna, 29.12.: Böller explodiert in der Hand eines 12-Jährigen | [Rundblick Unna](https://rundblick-unna.de/2026/12/30/12-jaehriger-im-unnaer-osten-durch-boeller-schwer-verletzt/) |

Vor dem Hochladen noch einmal prüfen, ob die Polizei die 28, 24 und 13 nach oben korrigiert hat. „Mindestens“ und „bisher“ decken kleine Nachmeldungen ab.
