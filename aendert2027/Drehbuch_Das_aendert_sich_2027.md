# Das ändert sich 2027 (Stand 02.01.2027)

Fassung 2 vom 02.01.2027, komplett neu gezeichnet und vertont (Wunsch des Nutzers: „überarbeite das Video komplett neu! Auch etwas andere Animationen!“). 2D-Motion in einer einzigen Einstellung: Münzen werden zu allem, worum es gerade geht. 56,72 Sekunden, 50 Bilder je Sekunde, Stimme Take 2, nahtloser Loop. Anfang am 02.01. auf Wunsch ersetzt („das mit den Münzen und der Zange gefällt mir nicht so“): Aus drei Clips hat der Nutzer Nummer 1 „Sperrbildschirm“ gewählt, die beiden anderen liegen in `v2/einstiege/`. Bühne mit Remotion und GSAP in `v2/` (`src/ein1.js` Anfang und Schleifenende, `src/film.js` Stationen und Zeiten, `src/ov.js` Schrift, `src/werk.js` Werkzeug), Geräusche in `SOUNDS.md`, Fakten und Quellen in `Fakten.md`. Die erste Fassung (Banking-App mit Jeanstasche) liegt noch als `video.html`, `src/video.js` und `ton.py` im Ordner und wird nicht mehr gebraucht.

## A Hooks
1. „2027 greift dir dreimal in die Tasche.“
2. „Seit heute Nacht kostet dein Rezept bis zu 50 Prozent mehr.“
3. „Sechs Preise haben sich geändert, und drei davon treffen dich sofort.“

## B Beste Hook
- Nummer 1: gleiche Bauart wie „2027 klaut dir vier Feiertage“, das Jahr ist der Täter
- Zahl „dreimal“ hält bis zum dritten Punkt, danach Wendung („gibt dir auch etwas zurück“)

## C Drehbuch
| Zeit | Bild | Ton |
|---|---|---|
| 0,0–3,3 | Sperrbildschirm in der Neujahrsnacht, drei Mitteilungen schlagen ein: −2,50 €, −3,80 €, −0,20 € | Handy-Vibration, dumpfer Stoß, auf den Takt |
| 3,9–10,9 | Das rote Minus-Zeichen wird zum Kreuz und zur Tablette: 5 €, daneben bricht eine rote durch, eine Hälfte bleibt: +2,50 | Zweig bricht, Andocken |
| 11,0–14,0 | Tabletten klappen zum Krankenbett auf: Decke aus 10 hellen und 5 roten Streifen | Kupplung, fünf Rasten |
| 14,0–18,9 | Bett wird Zug, Anzeige „Deutschlandticket“, roter Waggon +3,80 kuppelt an | Fahrt, Kupplung |
| 19,0–21,8 | Schiene rollt sich zum Jahresring, Waggon fährt zwölf Monate ab: 12 × 3,80 € | Ticken je Monat |
| 21,9–27,6 | Ring wird Poststempel, Brief stößt an den geschlossenen Kasten, erst mit +20 Cent geht der Deckel auf | Papier, Blech, Marke |
| 27,7–31,0 | Schlitz wird rotes Minus, Minus wird grünes Plus, grüner Greifer legt zwei Münzen hin, Folgen-Blase | Musik weg, dann Refrain, Münzen |
| 31,0–34,3 | Münze wird Zifferblatt: eine Stunde, das grüne Stück obendrauf ist +0,70 € | Ticken, Glocke |
| 34,4–42,0 | Zifferblatt kippt zur Zählerscheibe auf rotem Steuerstapel, der stürzt auf 0,1 Cent; sieben 10-€-Münzen füllen genau die Lücke, Klammer „Dein Anbieter“ gibt frei | Sturz, Zählwerk, Münzen, Druckluft |
| 42,1–52,4 | Münzen schmelzen zu Sprit, Plakette „Tankrabatt“ springt ab, Pegel steigt, roter Deckel „Höchstpreis“ schlägt zu, Pegel schwankt darunter | Einschenken, Platsch, Deckel |
| 52,5–55,0 | Sechs runde Themenzeichen: „Was trifft dich am meisten?“ | Tropfen, Münzen |
| 55,1–56,7 | Sie schieben sich hinter das Apotheken-Zeichen, dessen Kreuz wird zum Minus, dahinter klappt die erste Mitteilung auf = erstes Bild | leise Klacks, Luftzug |

## D Sprechertext (rund 60 Sekunden, nahtloser Loop)
2027 greift dir dreimal in die Tasche. Erstens in der Apotheke: Für ein Medikament auf Rezept zahlst du jetzt in der Regel mindestens 7,50 Euro dazu statt fünf, und im Krankenhaus 15 Euro am Tag statt zehn. Zweitens beim Fahren: Das Deutschlandticket kostet jetzt 66,80 Euro, das sind 45,60 Euro mehr im Jahr. Drittens am Briefkasten: Ein normaler Brief kostet 1,15 Euro statt 95 Cent.

Aber 2027 gibt dir auch etwas zurück. Der Mindestlohn steigt auf 14,60 Euro die Stunde. Und die Stromsteuer fällt fast komplett weg. Bei 3.000 Kilowattstunden sind das rund 70 Euro im Jahr, wenn dein Anbieter es weitergibt.

Und an der Tankstelle? Da ist gerade der Tankrabatt weggefallen, und ab dem 6. Januar gilt ein Deckel. Er legt fest, wie teuer Sprit höchstens sein darf, ein fester Preis ist er aber nicht.

Was davon trifft dich am meisten? Schreib es in die Kommentare, denn (→ Anfang)

## E Szenenplan
- Eine Einstellung ohne Schnitt, jede Station entsteht aus der Form davor
- Rot = kostet, Grün = bringt, Gold = Geld
- Mengen stimmen: 1 Streifen = 1 Euro im Krankenhaus, 1 Münze = 10 Euro beim Strom, Steuerstapel maßstäblich 2,05 zu 0,1 Cent

## F Higgsfield-Prompts
- Nicht nötig, alles in Code gezeichnet

## G Animation und Kamera
- Kurven mit GSAP, jedes Bild hängt nur von t ab; 16 Teilbilder je Bild in linearem Licht
- Nur eine Hauptbewegung zugleich, Umbauten 0,5 bis 0,9 s, wichtige Zahlen mindestens 1,5 s ruhig
- Kein Stillstand über 0,5 s (gemessen), farbiges Licht wechselt mit der Aussage

## H Übergänge und Ton
- Formen gehen ineinander über: Tablette → Decke → Waggon, Schiene → Ring → Stempel, Schlitz → Minus → Plus, Münze → Uhr → Scheibe, Münzen → Sprit → Münzen
- „Displaced“: leichte Strophe, einen halben Takt Pause, Refrain genau auf das Plus (28,36 s); Schleife läuft im Stück weiter

## I Beschreibung
- Siehe `social/Texte.md`

## Faktencheck (02.01.2027 erneut geprüft)
- Zuzahlung Medikament 7,50 bis 15 € statt 5 bis 10 €, zehn Prozent des Preises, nie mehr als der Preis selbst; Krankenhaus 15 statt 10 € am Tag, höchstens 28 Tage im Kalenderjahr: [Öko-Test](https://www.oekotest.de/gesundheit-medikamente/medikamente-zahnersatz-klinik-diese-aenderungen-kommen-2027-auf-versicherte-zu_602579_1.html), [Pharmazeutische Zeitung](https://www.pharmazeutische-zeitung.de/was-versicherte-2027-erwartet-172325/)
- Standardbrief 1,15 statt 0,95 €: [DHL Group](https://group.dhl.com/de/presse/pressemitteilungen/2026/deutsche-post-ag-passt-briefporto-und-produkte-zum-ersten-januar-2027-an.html)
- Deckel: erste Höchstpreise am 5. Januar veröffentlicht, gültig ab 6. Januar, 12 Uhr; Tankrabatt endete am 31. Dezember: [Tagesspiegel](https://www.tagesspiegel.de/wirtschaft/neue-obergrenzen-ab-januar-benzinpreisdeckel-konnte-bei-bis-zu-238-euro-liegen-16456677.html), [Stuttgarter Zeitung](https://www.stuttgarter-zeitung.de/wirtschaft/spritpreisdeckel-2027-ab-wann-gilt-der-erste-hoechstpreis-mke-79906156.html)
- Eigene Rechnungen: 12 × 3,80 € = 45,60 €; 40 h × 0,70 € = 28 € vor Abzügen; 3.000 kWh × 1,95 Cent × 1,19 = 69,62 €, also rund 70 €
- Alles Übrige mit Quellen in `Fakten.md`
