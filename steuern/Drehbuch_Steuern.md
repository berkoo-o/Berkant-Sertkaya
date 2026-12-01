# Wohin geht eigentlich dein Steuergeld? (30.11.2026)

## Idee

Der Bund gibt 2027 rund 560 Milliarden Euro aus. Das Video rechnet das auf 100 Euro herunter und zeigt, wie sich diese 100 Euro verteilen. Der größte Posten ist nicht die Bundeswehr, sondern die Rente: Fast jeder vierte Euro geht als Zuschuss an die Rentenversicherung. Danach folgen Bundeswehr, Bürgergeld und Co., die Zinsen, Bildung und Forschung, Verkehr und alles andere. Am Ende kommt die Wendung: Mehr als jeder fünfte dieser 100 Euro ist geliehen.

Bild: eine realistische Miniatur-Stadt wie im Auto-Video (Wunsch des Nutzers vom 30.11.2026: kein Knete-Look). Eine Straße läuft in die Tiefe, links und rechts stehen abwechselnd acht Stationen: Staatskasse, Rentenkasse, Bundeswehr, Jobcenter, Bank, Schule, Eisenbahnbrücke, Polizei und Krankenhaus. Vor der Staatskasse liegen 100 große Goldmünzen (zehn Stapel zu je zehn). Sie fliegen nach oben aus dem Bild und regnen an jeder Station auf einen Stapel, der genau so hoch wird wie der Betrag. Am Ende drückt ein roter Stempel „GELIEHEN“ auf einen Schuldschein über 21 € vor der Staatskasse, dann zeigt die Kamera die ganze Straße.

Viele Details (Wunsch vom 01.12.2026): Autos fahren in beiden Spuren und verschwinden an beiden Enden in Tunneln (geschlossene Runde), sie halten an zwei Zebrastreifen, über die Fußgänger auf einer festen Runde gehen; dazu Bushaltestelle, Fahrräder, geparkte Autos, Spielplatz, Krankenwagen, Baustelle mit Bagger, Pflanzkübel, Laternen, Mülleimer und Bäume. Ein eigener Prüf-Agent prüft das ganze Video auf Fehler.

Look: Morgen-Miniatur (Seite `steuern/stadt.html?s=1`, gewählt am 01.12.2026). Ältere Stiltests: `steuern/steuern.html?s=1|2|3|4` (Knete und Abwandlungen, abgelehnt) und `stadt.html?s=3|4` (Wintermorgen, Abendsonne).

## A. Drei Hook-Varianten

1. „Wohin geht eigentlich dein Steuergeld? Der größte Brocken überrascht fast jeden.“
2. „Von 100 Euro, die der Bund ausgibt, gehen 23 in die Rente.“
3. „Mehr als jeder fünfte Euro, den der Bund ausgibt, ist geliehen.“

## B. Beste Hook: Variante 1

Die Frage betrifft jeden, der Steuern zahlt, und der zweite Satz erzeugt Neugier, ohne die Antwort zu verraten. Die meisten tippen auf die Bundeswehr, also bleibt man dran, bis die Rente kommt. Variante 3 ist stärker als Schluss und wird deshalb die Wendung am Ende.

## C. Drehbuch

Ein durchgehender One-Take entlang einer Reihe von Stationen.

| Zeit (Stimme, ungefähr) | Bild | Was passiert |
|---|---|---|
| 0–4 s | Staatskasse, 100 Münzen in zehn Stapeln | Titel „Wohin geht dein Steuergeld?“. |
| 4–9 s | Staatskasse | Große Zahl „≈ 560 Mrd. €“, dann wird daraus „100 €“. Die Münzen heben ab und fliegen nach oben aus dem Bild. |
| 9–14 s | Station Rente (Seniorenhaus mit Bank und Rentnerpaar) | 23 Münzen regnen auf den Stapel. „23 €“, der größte Posten. |
| 14–17 s | Station Bundeswehr (Kaserne mit Lkw) | 20 Münzen. „20 €“. |
| 17–21 s | Station Bürgergeld und Co. (Amt mit Wartebank) | 13 Münzen. „13 €“. |
| 21–27 s | Station Zinsen (Bank mit Prozentzeichen) | 7 Münzen fallen in einen Schlitz und verschwinden. „7 €“, Zeile „bis 2030 fast doppelt so viel“. |
| 27–30 s | Station Bildung und Forschung (Schule und Sternwarte) | 7 Münzen. „7 €“. |
| 30–33 s | Station Straßen und Schienen (Brücke mit Zug) | 5 Münzen. „5 €“. |
| 33–37 s | Station Alles andere (Polizei, Krankenhaus, Rathaus) | 25 Münzen. „25 €“. |
| 37–42 s | Die Kamera fährt zurück und zeigt alle Stapel | Wendung: roter Stempel „21 € geliehen“ an der Staatskasse. Große Zahl „21 €“. |
| 42–46 s | Ganze Platte | Frage „Wofür sollte der Staat mehr ausgeben?“ |
| 46–49 s | Outro | Schlichte 2D-Outro mit dem roten Punkt. |

## D. Sprechertext für Tom (eleven_v4, Audio-Tags)

```
[curious] Wohin geht eigentlich dein Steuergeld? Der größte Brocken überrascht fast jeden.

[explaining] Der Bund gibt nächstes Jahr rund fünfhundertsechzig Milliarden Euro aus. Stell dir vor, das wären hundert Euro.

Fast ein Viertel, dreiundzwanzig Euro, geht in die Rente. Das ist der größte Posten. Knapp zwanzig Euro bekommt die Bundeswehr. Dreizehn Euro fließen in Bürgergeld, Grundsicherung und Arbeitsmarkt.

Gut sieben Euro zahlt der Bund nur für Zinsen, und bis zweitausenddreißig soll sich das fast verdoppeln.

Knapp sieben Euro gehen in Bildung, Familie und Forschung, knapp fünf in Straßen und Schienen. Die restlichen fünfundzwanzig Euro verteilen sich auf alles andere, von der Polizei bis zur Gesundheit.

[serious] Und mehr als jeder fünfte dieser hundert Euro ist geliehen.

[curious] Wofür sollte der Staat mehr ausgeben? [short pause] [warm] Schreib's in die Kommentare.
```

(etwa 125 Wörter, mit Outro voraussichtlich 50 bis 55 Sekunden)

## E. Szenenplan (Technik)

Three.js ohne Knete, Seite `steuern/stadt.html?s=1`, Code `steuern/src/stadt.js` (Werkzeuge aus `auto/src/strasse.js`). Die Fahrzeuge werden beim Laden einmal simuliert (Abstand halten, vor Zebrastreifen anhalten), deshalb ist jedes Bild nur von der Zeit abhängig. Eine lange Platte mit einem Weg und acht Stationen in einer Reihe, alle mit derselben Blickrichtung zur Kamera, damit sich nichts verdeckt. Jede Station hat ein Gebäude oder Symbol und davor einen freien Platz für ihren Münzstapel. Die Münzstapel werden so hoch wie der Betrag (eine Münze pro Euro), große Stapel stehen in zwei oder drei Säulen nebeneinander, damit sie nicht zu hoch werden. Über jedem Stapel erscheint eine kleine Karte mit dem Namen und dem Betrag. Die Looks unterscheiden sich nur in Material, Licht und Hintergrund, die Geometrie bleibt gleich.

### Fehlerprüfung (01.12.2026)

Ein eigener Prüf-Agent hat jedes Bild des Videos bei 30 und bei 45 Bildern pro Sekunde mit Messskripten geprüft: Fahrbahn, Spur, Sprünge, Abstände zwischen Autos, Fußgängern und Gebäuden, Zebrastreifen, Überschneidungen aller festen Objekte, Karten über den Stapeln, angeschnittene Schilder und das Ein- und Ausblenden der Autos in den Tunneln. Er hat vor allem gefunden, dass Autos durch Fußgänger fuhren, weil sie über die Haltelinie rollten und die Regel danach nicht mehr galt, dass Karten die Stapel verdeckten, dass Nachbarschilder am Bildrand angeschnitten waren, dass Münzen hoch im Bild aus dem Nichts auftauchten und beim Abprallen in die Münze darunter sanken und dass die Beine des Schuldscheins in den Münzflächen steckten.

Behoben ist das so: Die Autos bremsen jetzt exakt, halten vor jedem Zebrastreifen, sobald jemand ihn betritt oder in den nächsten 3,5 Sekunden betreten wird, und haben zusätzlich ein Sicherheitsnetz; die Fußgänger gehen in zwei kleinen Gruppen, damit der Verkehr trotzdem fließt (die Autos stehen in 16 Prozent der sichtbaren Bilder). Der kleinste Abstand zwischen Auto und Fußgänger beträgt 1,5 Meter, kein Auto berührt einen Gehweg. Im hinteren Tunnel hängt ein dunkler Vorhang, hinter dem die Autos wenden. Die Karten stehen über den Stapeln in einer eigenen Ebene, die Kamera jeder Station wurde automatisch so gesucht, dass kein Schild angeschnitten ist oder unter der großen Zahl liegt, die Dachschilder stehen am hinteren Dachende. Die Münzen erscheinen 2,8 Meter über ihrem Platz, wachsen dabei ein und landen ohne Abprall, und der Schuldschein steht mit beiden Beinen mittig auf zwei Münzflächen. Alle Bewegungsprüfungen ergeben danach null Fehler.

Beim Durchsehen der Kontaktbögen kam eine zusätzliche Prüfung dazu: Von jedem Münzstapel aus gehen Sichtstrahlen zur Kamera, und gemeldet wird alles, was davorsteht. Dabei fiel auf, dass der grüne Tunnelhügel im Einstieg zwei der hundert Münzstapel verdeckte und dass an der Station „Bürgergeld“ das Dach der Bushaltestelle vor den Fuß des Stapels ragte. Die Münzen der Staatskasse stehen deshalb jetzt drei Meter weiter von der Straße entfernt, der Schuldschein steht wieder genau auf zwei ihrer Flächen, und die Kameras für den Einstieg, den Schuldschein und die Station „Bürgergeld“ wurden mit dieser Bedingung neu gesucht. Danach ist an keiner Station mehr etwas vor einem Stapel.

## F. Higgsfield-Prompts

Komplett in Three.js gebaut, Higgsfield wird nicht gebraucht. Falls Referenzbilder nötig werden:

- Startbild: „Miniature diorama on a long plinth, a small treasury building with one hundred golden coins in ten neat stacks, behind it a row of tiny buildings: a retirement home with an elderly couple on a bench, army barracks with a truck, a job centre, a bank with a percent sign, a school with an observatory, a bridge with a train, a police station and a hospital, soft morning light, tilt-shift, 9:16“
- Bewegung: „Slow dolly along the row of buildings, coins rain down onto stacks in front of each building, the stacks grow, at the end the camera pulls back to show all stacks, calm and smooth, no cuts“

## G. Animations- und Kameraanweisungen

Die Kamera schaut leicht von oben auf die Reihe und fährt ruhig von links nach rechts, an jeder Station hält sie kurz etwas näher. Die Münzen fallen nacheinander mit kleinem Versatz, jede landet sauber auf der vorigen, nichts steckt ineinander. Bei den Zinsen fallen die Münzen in einen Schlitz im Dach der Bank und sind weg. Am Ende fährt die Kamera zurück und zeigt die ganze Platte, die Stapel stehen dann wie ein Balkendiagramm nebeneinander. Das Fokuslicht folgt der Kamera.

## H. Übergänge und Sounddesign

Musik „Radar Focus“, leise unter der Stimme. Ein einzelnes Münzklimpern beim Abheben der 100 Münzen, an jeder Station ein kurzes, leises Münzregen-Geräusch (nicht bei jeder Münze, nur einmal je Stapel), ein dumpfes Einwurf-Geräusch bei den Zinsen, ein satter Stempel-Schlag bei „geliehen“. Übergänge mit dem Epidemic-Whoosh des Nutzers. Effekte klar unter der Stimme.

## I. TikTok-Titel, Beschreibung und Hashtags

Die Texte je Kanal stehen in `social/Texte.md` (TikTok, Instagram und Facebook ohne Titel, YouTube mit Titel, dazu der angepinnte Kommentar). Das Thumbnail im Stil „Galerie A“ mit eigenem Knetmodell (Staatskasse, sieben Münzstapel, Schuldschein mit rotem Stempel) liegt in `social/Thumbnail_Steuern_9x16.png`.

## Faktencheck (Stand 30.11.2026)

- **Gesamtausgaben 2027:** Der Haushaltsausschuss hat den Bundeshaushalt 2027 am 13.11.2026 mit Ausgaben von 560,92 Milliarden Euro beschlossen (Regierungsentwurf 555,4 Mrd. €). Der Bundestag hat ihn am 27.11.2026 verabschiedet. Einige Berichte nennen 555,94 Mrd. €. Im Video heißt es deshalb „rund 560 Milliarden“, und die Beträge pro 100 Euro sind so gerundet, dass sie bei beiden Summen stimmen.
- **Rente, 23 €:** Die Zuschüsse des Bundes an die Rentenversicherung liegen 2027 bei rund 130 Mrd. € (gemeldet waren rund 132 Mrd. €, der Haushaltsausschuss hat den zusätzlichen Zuschuss um rund zwei bis drei Milliarden gekürzt, laut DRV von 33,96 auf 31,99 Mrd. €). 129 bis 132 Mrd. € von 556 bis 561 Mrd. € sind 23,0 bis 23,7 Prozent. Der Rentenzuschuss gilt als größter Einzelposten des Bundeshaushalts.
- **Bundeswehr, knapp 20 €:** Einzelplan 14 (Verteidigung) mit 109,75 Mrd. € im Kernhaushalt, das sind 19,6 bis 19,7 Prozent. Dazu kommen Mittel aus dem Sondervermögen Bundeswehr, die nicht im Kernhaushalt stehen.
- **Bürgergeld, Grundsicherung und Arbeitsmarkt, 13 €:** Einzelplan 11 (Arbeit und Soziales) hat 203,29 Mrd. €. Ohne die rund 130 Mrd. € für die Rente bleiben rund 73 Mrd. € für Bürgergeld beziehungsweise Grundsicherung, Grundsicherung im Alter, Arbeitsmarkt und weitere Sozialausgaben, das sind rund 13 Prozent.
- **Zinsen, gut 7 €:** Die Zinsausgaben des Bundes liegen 2027 bei rund 41,4 bis 41,9 Mrd. € (7,4 bis 7,5 Prozent). Laut Finanzplan steigen sie bis 2030 auf 80,7 Mrd. €, also fast auf das Doppelte.
- **Bildung, Familie und Forschung, knapp 7 €:** Einzelplan 17 (Bildung, Familie, Senioren, Frauen und Jugend) rund 15,9 Mrd. € und Einzelplan 30 (Forschung, Technologie und Raumfahrt) rund 22,0 Mrd. €, zusammen rund 37,9 Mrd. € (6,8 Prozent).
- **Straßen und Schienen, knapp 5 €:** Einzelplan 12 (Verkehr) rund 25,4 Mrd. € im Kernhaushalt (4,5 Prozent), Regierungsentwurf 26,4 Mrd. €. Dazu kommen rund 17,7 Mrd. € aus dem Sondervermögen Infrastruktur, die nicht im Kernhaushalt stehen.
- **Alles andere, 25 €:** der Rest, unter anderem Gesundheit (rund 15 Mrd. €, vor allem der Zuschuss an die Krankenkassen), Inneres und Polizei, Wirtschaft, Entwicklung, Auswärtiges, Justiz und die allgemeine Finanzverwaltung.
- **„Mehr als jeder fünfte Euro ist geliehen“:** Die Nettokreditaufnahme im Kernhaushalt 2027 liegt bei rund 119 bis 123 Mrd. €, das sind 21 bis 22 Prozent der Ausgaben. Mit den Sondervermögen kommt der Bund auf über 210 Mrd. € neue Schulden.
- **Einschränkung:** Das Video zeigt nur den Bund. Länder und Gemeinden bekommen einen großen Teil der Steuern ebenfalls (zum Beispiel die Umsatzsteuer 2025: Bund 48,3 %, Länder 48,9 %, Gemeinden 2,9 %) und bezahlen davon unter anderem Schulen, Polizei der Länder und Kitas. Das steht in der Quellenzeile („nur Bundeshaushalt, Modell vereinfacht“).

Quellen: Deutscher Bundestag, hib 939/2026 (Haushaltsausschuss beschließt Bundeshaushalt 2027, 13.11.2026) und weitere hib-Meldungen zu den Einzelplänen 14, 32 und 60 sowie zu den Zinsausgaben; BMVg, Haushaltsausschuss beschließt Verteidigungshaushalt 2027; Deutsche Rentenversicherung, Stellungnahme zum Bundeshaushalt 2027 (13.11.2026); ZDFheute, Bundeshaushalt 2027: Verteilung der Gelder pro Ministerium; Bundestag Drucksache 21/6860 (Umsatzsteuerverteilung 2025). Vor dem Hochladen prüfe ich die Beträge noch einmal gegen die endgültige Drucksache.
