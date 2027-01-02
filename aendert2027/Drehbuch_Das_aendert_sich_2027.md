# Das ändert sich 2027 (Stand 02.01.2027)

2D-Motion im Look einer Banking-App (Wahl des Nutzers vom 02.01.2027: „Bei Kosten nimmst du die 2d Animation“). 56,72 Sekunden, 50 Bilder je Sekunde, Stimme Take 2, nahtloser Loop. Fakten und Quellen in `Fakten.md`, Geräusche in `SOUNDS.md`, alle Zeiten in `src/zeit.js`.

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
| 0,0–3,3 | Jeanstasche voller Münzen, rote Kachel „2027“ greift dreimal hinein, Zähler 1×, 2×, 3× | Stoff, dumpfer Stoß, Münzen |
| 4,2–14,0 | Apotheke: Tablettenstreifen, dann Münzreihen 5 gegen 7,50; Krankenhaus 10 gegen 15 | Klack, Münzen |
| 14,9–21,8 | Deutschlandticket rollt von 63,00 auf 66,80, zwölf Monate füllen sich, Summe 45,60 € | Klacken je Monat |
| 22,8–27,8 | Brief: Marke 0,95 löst sich, Marke 1,15 wird gestempelt | Papier, Stempel |
| 28,7–31,0 | Leere Tasche, Falter fliegt heraus, grüne Kachel legt Münzen hinein, Folgen-Blase | Stoff, Kassenglocke |
| 31,9–34,2 | Uhr läuft eine Stunde, 13,90 rollt auf 14,60, 40-Stunden-Woche +28 € | Ticken, Glocke |
| 35,0–42,0 | Stromsteuer 2,05 → 0,10 Cent, Zähler bis 3.000 kWh, rund 70 €, Schalter „Anbieter gibt es weiter“ | Abschalten, Zähler, Relais |
| 42,9–52,4 | Preiskurve, Tankrabatt fällt ab, roter Deckel „Höchstpreis“ senkt sich und bewegt sich | Metall, Zug |
| 53,2–55,7 | Sechs Kacheln: „Was trifft dich am meisten?“ | Pops |
| 55,7–56,7 | Fahrt zurück zur vollen Tasche = erstes Bild | Zug |

## D Sprechertext (rund 60 Sekunden, nahtloser Loop)
2027 greift dir dreimal in die Tasche. Erstens in der Apotheke: Für ein Medikament auf Rezept zahlst du jetzt in der Regel mindestens 7,50 Euro dazu statt fünf, und im Krankenhaus 15 Euro am Tag statt zehn. Zweitens beim Fahren: Das Deutschlandticket kostet jetzt 66,80 Euro, das sind 45,60 Euro mehr im Jahr. Drittens am Briefkasten: Ein normaler Brief kostet 1,15 Euro statt 95 Cent.

Aber 2027 gibt dir auch etwas zurück. Der Mindestlohn steigt auf 14,60 Euro die Stunde. Und die Stromsteuer fällt fast komplett weg. Bei 3.000 Kilowattstunden sind das rund 70 Euro im Jahr, wenn dein Anbieter es weitergibt.

Und an der Tankstelle? Da ist gerade der Tankrabatt weggefallen, und ab dem 6. Januar gilt ein Deckel. Er legt fest, wie teuer Sprit höchstens sein darf, ein fester Preis ist er aber nicht.

Was davon trifft dich am meisten? Schreib es in die Kommentare, denn (→ Anfang)

## E Szenenplan
- Neun Stationen untereinander, Ansicht gleitet von einer zur nächsten, Station 9 schließt an Station 1 an
- 1 Münze = 1 Euro, Rot = kostet, Grün = bringt, Blau = Tankstelle und Frage

## F Higgsfield-Prompts
- Nicht nötig, alles in Code gezeichnet

## G Animation und Kamera
- Nur eine Hauptbewegung zugleich, Fahrten 0,8 bis 0,9 s, wichtige Zahlen mindestens 1,5 s ruhig
- 16 Teilbilder je Bild (weiche Bewegungsunschärfe), feines Korn
- Zahlen rollen stellenweise, Karten federn kurz ein

## H Übergänge und Ton
- Senkrechte Fahrt, oben und unten blendet das Spielfeld hinter der Schrift aus
- „Displaced“, 26 Takte, genau eine Schleife; Effekte unter der Stimme, kräftig nur beim Einstieg, Stempel und Deckel

## I Beschreibung
- Siehe `social/Texte.md`

## Faktencheck (02.01.2027 erneut geprüft)
- Zuzahlung Medikament 7,50 bis 15 € statt 5 bis 10 €, zehn Prozent des Preises, nie mehr als der Preis selbst; Krankenhaus 15 statt 10 € am Tag, höchstens 28 Tage im Kalenderjahr: [Öko-Test](https://www.oekotest.de/gesundheit-medikamente/medikamente-zahnersatz-klinik-diese-aenderungen-kommen-2027-auf-versicherte-zu_602579_1.html), [Pharmazeutische Zeitung](https://www.pharmazeutische-zeitung.de/was-versicherte-2027-erwartet-172325/)
- Standardbrief 1,15 statt 0,95 €: [DHL Group](https://group.dhl.com/de/presse/pressemitteilungen/2026/deutsche-post-ag-passt-briefporto-und-produkte-zum-ersten-januar-2027-an.html)
- Deckel: erste Höchstpreise am 5. Januar veröffentlicht, gültig ab 6. Januar, 12 Uhr; Tankrabatt endete am 31. Dezember: [Tagesspiegel](https://www.tagesspiegel.de/wirtschaft/neue-obergrenzen-ab-januar-benzinpreisdeckel-konnte-bei-bis-zu-238-euro-liegen-16456677.html), [Stuttgarter Zeitung](https://www.stuttgarter-zeitung.de/wirtschaft/spritpreisdeckel-2027-ab-wann-gilt-der-erste-hoechstpreis-mke-79906156.html)
- Eigene Rechnungen: 12 × 3,80 € = 45,60 €; 40 h × 0,70 € = 28 € vor Abzügen; 3.000 kWh × 1,95 Cent × 1,19 = 69,62 €, also rund 70 €
- Alles Übrige mit Quellen in `Fakten.md`
