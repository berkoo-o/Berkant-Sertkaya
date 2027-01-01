# Drehbuch: Umtausch ist kein Recht (Knete, 46,9 s)

Stand: 17.12.2026 · Veröffentlichung am besten am 26. oder 27.12.2026 · Look: Knete-Platte mit vier Stationen (Vorlage `blackfriday/`) · Stimme: Tom, Take 1 · Musik: „Fragment“

## A – Drei Hook-Varianten

1. „Der Laden muss dein Geschenk nicht zurücknehmen. Auch nicht mit Kassenbon.“
2. „Umtauschen nach Weihnachten? Im Laden hast du darauf gar kein Recht.“
3. „Dein Gutschein von 2023 ist in zwei Wochen wertlos.“

## B – Beste Hook mit Begründung

- Hook 1 gewählt
- Räumt mit einem weit verbreiteten Irrtum auf, das sorgt für „Echt jetzt?“ und Kommentare
- „Auch nicht mit Kassenbon“ legt sofort nach, genau dann schüttelt der Verkäufer den Kopf
- Bild in den ersten zwei Sekunden: das Geschenk rutscht über die Theke und wird zurückgeschoben
- Hook 3 steckt als Überraschung am Ende im Video (Gutscheine)

## C – Drehbuch

| Zeit (Stimme) | Bild | Ton | Text im Bild |
|---|---|---|---|
| 0,0–3,7 | Laden „GESCHENKE“, Geschenk mit roter Schleife rutscht zum Verkäufer, kommt zurück, Kopfschütteln, Kassenbon erscheint | Whoosh, Pop | Titel „Umtausch ist kein Recht“ |
| 4,1–10,0 | Klapptafel „RECHT?“ kippt auf „KULANZ“, Geschenk wandert doch zum Verkäufer, Nicken | Pop, Whoosh, Klick | „Im Laden: nur Kulanz“ |
| 10,2–14,6 | Kamera fährt langsam an den Kassenbon, grüner Stempel „UMTAUSCH BIS 15.01.“ | Klick | „Sicher nur mit Zusage“ |
| 15,4–25,4 | Haustür, Tafel „14 TAGE“, Paket landet auf der Fußmatte, Tafel kippt auf „31. JAN.“, Pfeil zurück | Whoosh, Pops | „14 Tage“, „31.01.“ |
| 25,6–31,2 | Spielzeugauto verliert ein Rad, Kind schaut, Schild „2 JAHRE“ | Klick, Pop | „2 Jahre“ |
| 31,4–39,6 | Kommode, Schublade geht auf, Gutschein „50 € · gekauft 2023“ steigt heraus, Kalender „31.12.“, Gutschein wird grau | Klick, Pops | „Alte Gutscheine“, „31.12.2026“ |
| 39,6–43,5 | Ganze Platte | Whoosh | „Was würdest du umtauschen?“ |
| 43,75–46,75 | Schlichte 2D-Outro „function.“ | Outro-Ton | – |

## D – Sprechertext für Tom (Take 1, 43,4 s)

```
[curious] Der Laden muss dein Geschenk nicht zurücknehmen. Auch nicht mit Kassenbon. [explaining] Umtauschen ist im Geschäft kein Recht, sondern Kulanz. Viele Händler machen es trotzdem, aber freiwillig. Verlassen kannst du dich nur darauf, wenn der Händler es zusagt, zum Beispiel auf dem Bon. [short pause] Online ist das anders. Da hast du vierzehn Tage Widerrufsrecht, ab dem Tag, an dem das Paket ankommt. Bei Amazon kannst du viele Weihnachtskäufe sogar bis Ende Januar zurückgeben. [short pause] Ist das Geschenk kaputt, hast du überall zwei Jahre Gewährleistung, im Laden genauso wie online. [curious] Und schau in deine Schublade: Gutscheine ohne Ablaufdatum, die zweitausenddreiundzwanzig gekauft wurden, verfallen am einunddreißigsten Dezember. [warm] Welches Geschenk würdest du am liebsten umtauschen? Schreib es in die Kommentare.
```

Zwei Takes erzeugt (zusammen rund 840 ElevenLabs-Credits), Take 1 gewählt, weil die Pausen etwas knapper sind. Wortzeiten in `voice/words.json`.

## E – Szenenplan

- Eine Knetplatte (9,8 × 2,9), vier Stationen in einer Reihe, Büsche an den Ecken, Bäume hinten
- A Laden: Fassade mit Schaufenster, Markise, Dachschild „GESCHENKE“, Theke, Verkäufer dahinter, Kundin rechts, Klapptafel links, Kassenbon schwebt rechts
- B Haustür: Hausfront mit Fenstern, Fußmatte, Paket mit roter Schleife, Klapptafel rechts, Pfeil zurück
- C Spielzeug: großes Geschenk mit roter Schleife, Spielzeugauto, Kind, Schild „2 JAHRE“
- D Kommode: Schublade, Gutschein mit roter Schleife, Kalender „31.12.“
- Rot nur an den Geschenkschleifen (roter Faden)

## F – Higgsfield-Prompts

Nicht nötig, das Video ist komplett in Three.js gebaut.

## G – Animation und Kamera

- Kamera: Laden (0–10,3), langsame Fahrt an den Kassenbon (10,3–11,7), Haustür (16,1), Spielzeugauto (26,3), Kommode (32,1), ganze Platte (40,6)
- Fahrten je etwa 1 Sekunde, ruhig (smootherstep), keine Zooms bei Zahlen
- Klapptafeln kippen über die waagerechte Achse, nichts schwenkt seitlich in etwas hinein
- Alles hängt an den Wortzeiten: „nicht zurücknehmen“, „Kassenbon“, „Kulanz“, „zusagt“, „vierzehn“, „Paket“, „Ende Januar“, „zurückgeben“, „kaputt“, „zwei Jahre“, „Schublade“, „Gutscheine“, „einunddreißigsten“, „Dezember“
- Kein Logo unten links, Logo nur in der Outro

## H – Übergänge und Sounddesign

- Musik „Fragment“, leise unter der Stimme, −14 LUFS
- Übergänge mit `whoosh` und `clicks` aus `paket-test/sfx_epidemic/` (Kopien in `israel/sfx/epidemic/`)
- Pops nur, wenn etwas erscheint, keine Effekte ohne sichtbare Bewegung
- Liste in `SOUNDS.md`, Mischung in `audio_umtausch.py`

## I – TikTok-Beschreibung und Hashtags

TikTok hat kein Titelfeld, deshalb gibt es nur die Beschreibung. Sie steht mit den Texten für Instagram, Facebook, YouTube und den angepinnten Kommentar in `umtausch/social/Texte.md`.

## Faktencheck mit Quellen

| Aussage | Stand | Quelle |
|---|---|---|
| Im Laden gibt es kein gesetzliches Umtauschrecht, Umtausch ist Kulanz, auch mit Kassenbon | gilt | Verbraucherzentrale: https://www.verbraucherzentrale.de/wissen/vertraege-reklamation/kundenrechte/geschenke-umtauschen-das-sind-ihre-rechte-10498 · test.de: https://www.test.de/presse/pressemitteilungen/Kaufrecht-Was-beim-Umtausch-von-Weihnachtsgeschenken-gilt-5690516-0/ |
| Verbindlich nur, wenn der Händler den Umtausch zusagt (zum Beispiel schriftlich auf dem Bon) | gilt | Verbraucherzentrale (wie oben), ZDFheute: https://www.zdfheute.de/ratgeber/weihnachten-geschenke-umtausch-retoure-rechte-100.html |
| Online 14 Tage Widerrufsrecht ab Erhalt der Ware | § 355, § 356 BGB | Verbraucherzentrale, ZDFheute (wie oben) |
| Amazon: Käufe vom 1.11. bis 25.12.2026 können bis 31.01.2027 zurückgegeben werden, für einige Kategorien gilt ein früheres Datum („viele Weihnachtskäufe“) | Saison 2026/27 | onlinemarktplatz.de: https://onlinemarktplatz.de/295099/amazon-weihnachtsretouren-2026/ · Händlerbund: https://ohn.haendlerbund.de/amazon/recht/amazons-verlaengerte-rueckgabefrist-2026 |
| Gewährleistung bei Mängeln zwei Jahre, im Laden und online | § 438 BGB | Verbraucherzentrale (wie oben) |
| Gutscheine ohne Ablaufdatum verjähren nach drei Jahren, gerechnet ab Ende des Kaufjahres; 2023 gekauft → gültig bis 31.12.2026 | § 195, § 199 BGB | Verbraucherzentrale: https://www.verbraucherzentrale.de/wissen/vertraege-reklamation/kundenrechte/gutscheine-als-geschenk-so-lange-sind-sie-gueltig-13861 · VZ Niedersachsen: https://www.verbraucherzentrale-niedersachsen.de/themen/kaufen-reklamieren/produkte-kaufen/gueltigkeitsdauer-von-gutscheinen-regeln-ausnahmen-tipps-bei-problemen |

Hinweise: Der Betrag „29,99 €“ auf dem Bon, „50 €“ auf dem Gutschein und „Umtausch bis 15.01.“ sind Beispiele. Kein Rechtsrat, Modell vereinfacht.
