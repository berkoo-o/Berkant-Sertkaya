# Blitzer: Abzocke oder Sicherheit? (Stand 09.12.2026)

Thema vom Nutzer gewählt am 09.12.2026 („Blitzer“), Stil noch offen: sechs Stiltests in `stiltest.html?s=1…6` (Knete, Klemmbausteine, Filz, Comic, Pixel-Arcade, Cockpit bei Nacht). Länge etwa 70 Sekunden.

## A Drei Hook-Varianten

1. „Deine Blitzer-App kann dich mehr kosten als der Blitzer selbst.“
2. „Dieser eine Blitzer hat schon über 67 Millionen Euro eingenommen.“
3. „Hamburg hat letztes Jahr 41,8 Millionen Euro nur mit Blitzern eingenommen.“

## B Beste Hook

Variante 1. Sie widerspricht dem, was fast jeder Autofahrer glaubt (die App schützt vor Strafe), und sie betrifft sehr viele direkt. Die Auflösung kommt erst nach etwa 40 Sekunden, dadurch bleiben die Zuschauer dran. Die Millionen aus Variante 2 und 3 kommen gleich danach und halten die Spannung bis dahin.

## C Drehbuch

| Zeit | Bild | Ton |
|---|---|---|
| 0–4 s | Das Auto fährt auf die Säule zu, der rote Blitz geht los. Auf dem Handy in der Halterung leuchtet die Warnung einer Blitzer-App. | Hook |
| 4–15 s | Die Kamera fährt über die Straße, überall stehen Säulen. Große Zahl „4.756“ feste Blitzer. | Zahl der Blitzer |
| 15–26 s | Münzen fliegen von der Säule zum Rathaus und türmen sich. Große Zahl „41,8 Mio. €“ Hamburg, danach „37,9 Mio. €“ Berlin. | Einnahmen der Städte |
| 26–33 s | Eine einzelne Säule an der Autobahn, der Münzberg daneben wächst bis „67 Mio. €“. | Bielefelder Berg |
| 33–46 s | Tacho mit drei Stufen: 30 €, 50 €, 115 € und ein Punkt. Kurz wird „−3 km/h Toleranz“ abgezogen. | Bußgelder |
| 46–58 s | Das Handy mit der App wird zum Bußgeldbescheid „75 € + 1 Punkt“, daneben das Blitzerfoto mit 50 €. | Auflösung der Hook |
| 58–64 s | Das Geld fließt ins Rathaus und verschwindet im großen Haushalts-Topf. | Wohin das Geld geht |
| 64–70 s | Ruhige Totale, Frage A oder B, dann die 2D-Outro. | Schlussfrage |

## D Sprechertext für Tom (ElevenLabs „Tom Magic“, eleven_v4)

```
[curious] Deine Blitzer-App kann dich mehr kosten als der Blitzer selbst. [short pause] Dazu gleich mehr.
[explaining] In Deutschland stehen inzwischen fast 4.800 fest installierte Blitzer, dazu kommen mobile Geräte und Blitzer-Anhänger. Für die Städte lohnt sich das. Hamburg hat 2025 damit 41,8 Millionen Euro eingenommen, Berlin 37,9 Millionen.
Ein einziger Blitzer am Bielefelder Berg auf der A2 hat seit 2008 sogar mehr als 67 Millionen Euro eingebracht.
[explaining] Und was kostet es dich? Innerorts zahlst du bis zehn Kilometer pro Stunde zu schnell 30 Euro, bis fünfzehn sind es 50 Euro, und ab 21 zu viel werden 115 Euro und ein Punkt in Flensburg fällig. Vorher werden drei Kilometer pro Stunde Toleranz abgezogen.
Jetzt zur App. Wer während der Fahrt eine Blitzer-App nutzt, zahlt 75 Euro und bekommt einen Punkt, auch wenn die App auf dem Handy des Beifahrers läuft und dich warnt. Bis fünfzehn Kilometer pro Stunde zu schnell ist die App also teurer als das Foto.
[warm] Das Geld aus den Bußgeldern fließt übrigens in den allgemeinen Haushalt und ist nicht fest für mehr Verkehrssicherheit vorgesehen.
[curious] Und was meinst du? Sind Blitzer Abzocke, oder machen sie unsere Straßen sicherer? Schreib A für Abzocke oder B für Sicherheit.
```

## E Szenenplan

Für die Stile 1 bis 4 gilt dieselbe Straße (`src/street.js`): Straße von links nach rechts, hinten Gehweg mit Blitzersäule, Häuser, Rathaus mit Uhrturm und Münzhaufen, vorne Gehweg, Passantin, Fahrradständer und Wiese. Für das Video wird sie zu mehreren Stationen in einer Reihe ausgebaut, zwischen denen die Kamera ruhig fährt:

1. Säule mit dem roten Blitz und dem geblitzten Auto (Hook)
2. Straße mit mehreren Säulen und einer Zählertafel (4.756)
3. Rathaus mit wachsendem Münzberg (Hamburg, Berlin)
4. Autobahnstück mit Brücke und der Bielefelder Säule (67 Millionen)
5. Riesiger Tacho mit Preisstufen (Bußgeldtabelle)
6. Handy in der Halterung, das zum Bußgeldbescheid wird (App)
7. Am Ende eine Totale über alle Stationen

Beim Stil 5 (Pixel-Arcade) scrollt die Straße wie in einem Rennspiel nach oben. Die Stationen kommen nacheinander ins Bild, und die Anzeigen „TEMPO“ und „LIMIT“ zählen mit. Beim Stil 6 (Cockpit) fährt die Kamera die ganze Zeit durch eine nächtliche Stadt, und die Zahlen erscheinen im Head-up-Display. Am Rand tauchen nacheinander Säulen, das Rathaus und eine Autobahnauffahrt auf.

## F Higgsfield-Prompts (nur für Referenzbilder, Kosten vorher nennen)

- Start image: „Miniature clay diorama of a German street at dusk, a grey speed camera pillar flashing red at a small blue car, a town hall with a clock tower and a pile of gold coins, pastel colours on a lilac clay board, soft studio light, vertical 9:16“. Motion: „slow dolly along the street, the red flash pulses once, coins pop up one by one“.
- Start image: „First-person view from a car at night on a German city street, glowing head-up display shows 63 km/h, a speed camera on the right flashes red, street lamps, wet asphalt, cinematic, vertical 9:16“. Motion: „car drives slowly forward, the red flash lights up the road, subtle camera shake“.

## G Animations- und Kameraanweisungen

- Der rote Blitz ist der rote Faden: Er leuchtet bei jeder neuen Station kurz auf, und am Ende wird er zum roten Punkt im Logo „function.“.
- Münzen fliegen auf Bögen von der Säule zum Rathaus und landen auf dem Stapel, ohne durch etwas hindurchzugehen.
- Der Tacho zählt sichtbar hoch, die Preisstufen klappen als Tafeln über die waagerechte Achse um (wie das Schild im Black-Friday-Video).
- Die Autos fahren nur auf ihren Spuren, die Passantin geht eine geschlossene Runde auf dem Gehweg.
- Die Säule steht nie vor einem Ziel, das man gerade sehen muss.

## H Übergänge und Sounddesign

- Übergänge mit den Epidemic-Sounds `paket-test/sfx_epidemic/whoosh.mp3` und `clicks.mp3`.
- Blitz: kurzes, helles Kamera-Auslösegeräusch nur beim ersten Blitz und bei der Bielefelder Säule.
- Münzen: einmal ein leises Münzklimpern, wenn der Stapel wächst, nicht bei jeder Münze.
- Handy: kurzer Warnton der App und dann ein dumpfer Stempel beim Bußgeldbescheid.
- Musik „Radar Focus“ nach `kit/mix.py`, alles −14 LUFS.

## I TikTok-Titel, Beschreibung und Hashtags (Entwurf)

- Titel: „Deine Blitzer-App kostet mehr als der Blitzer“
- Beschreibung: „Hamburg nahm 2025 mit Blitzern 41,8 Millionen Euro ein, ein einziger Blitzer in Bielefeld brachte seit 2008 über 67 Millionen. Und die Blitzer-App während der Fahrt kostet 75 Euro und einen Punkt. Abzocke oder Sicherheit? Schreib A oder B.“
- Hashtags: #function #blitzer #bußgeld #autofahren #verkehr #wissen

## Faktencheck

| Aussage | Stand | Quelle |
|---|---|---|
| Hamburg 41,8 Mio. € Blitzereinnahmen 2025, davon 34,5 Mio. aus mobilen Messungen, Platz eins der Umfrage | Umfrage der Arbeitsgemeinschaft Verkehrsrecht im Deutschen Anwaltverein, veröffentlicht 15.07.2026, 63 von 126 Städten antworteten | autohaus.de, auto-medienportal.net, berliner-kurier.de (Blitzer-Vergleich) |
| Berlin 37,9 Mio. € im selben Jahr | wie oben | wie oben |
| Blitzer Bielefelder Berg (A2) hat seit 2008 mehr als 67 Mio. € eingebracht | Angabe der Stadt Bielefeld, dpa-Meldung Januar 2019 (neuere Gesamtsumme nicht veröffentlicht, deshalb „mehr als“) | verkehrsrundschau.de („Gericht: Blitzer am Bielefelder Berg bleibt“) |
| Fast 4.800 fest installierte Blitzer (4.756), dazu 937 mobile Geräte und 479 Anhänger | Stand April 2025 | autozeitung.de |
| Innerorts bis 10 km/h 30 €, 11–15 km/h 50 €, 21–25 km/h 115 € und 1 Punkt | Bußgeldkatalog-Verordnung, Stand 09.11.2021, gilt weiter | adac.de (Blitzer-Kosten), bussgeldkatalog.org |
| Toleranzabzug 3 km/h bis 100 km/h (darüber 3 %) | geltende Messpraxis | fachanwalt.de, bussgeldkatalog.org |
| Blitzer-App während der Fahrt: 75 € und 1 Punkt (§ 23 Abs. 1c StVO), auch wenn die App beim Beifahrer läuft und der Fahrer sich warnen lässt | OLG Karlsruhe, Beschluss vom 07.02.2023, Az. 2 ORbs 35 Ss 9/23 | test.de, bussgeldkatalog.org, iww.de |
| Bußgelder fließen in den allgemeinen Haushalt, keine Zweckbindung | Haushaltsgrundsatz der Gesamtdeckung | kommunal.de („Blitzer: Einnahmen, Kosten, Sicherheit“) |

Weggelassen, weil nicht sicher belegt: eine Rangliste einzelner Blitzer nach Einnahmen, Zahlen für Düsseldorf und Stuttgart aus der Umfrage und eine angebliche Bußgeldreform 2026.
