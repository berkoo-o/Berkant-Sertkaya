# Was kostet dein Auto wirklich im Monat? (29.11.2026)

## Idee

Fast jeder Autofahrer denkt beim Auto an Tanken und Versicherung und unterschätzt dabei, was sein Auto wirklich kostet. Laut einer Studie in der Fachzeitschrift Nature liegen Autofahrer im Schnitt um die Hälfte daneben. Das Video rechnet es an einem neuen VW Golf mit den Zahlen des ADAC vor: Ein Auto fährt eine Straße entlang und hält an vier Stationen, der Tankstelle, der Versicherung, der Werkstatt und zuletzt am Autohaus, wo der größte und unsichtbarste Posten wartet, der Wertverlust. Der rote Faden ist die rote Navi-Route, die das Auto auf die Straße zeichnet und die am Ende alle Stationen verbindet.

Looks (Stiltests vom 29.11.2026, Seite `auto/strasse.html?s=1|2|3`): 1 Miniatur am sonnigen Morgen mit Tilt-Shift, 2 Stadt bei Nacht mit Neonlicht, 3 Wintermorgen mit Schnee. Der Nutzer hat die beiden hellen Looks 1 und 3 gewählt; von beiden gibt es eine animierte Testversion (`auto/Test_Autokosten_Morgen.mp4`, `auto/Test_Autokosten_Winter.mp4`, 15 Bilder pro Sekunde).

## A. Drei Hook-Varianten

1. „Dein Auto kostet dich wahrscheinlich doppelt so viel, wie du denkst.“
2. „Was kostet dein Auto wirklich im Monat? Schätz mal.“
3. „Der größte Kostenpunkt an deinem Auto ist einer, den du nie bezahlst.“

## B. Beste Hook: Variante 1

Der Satz trifft jeden Autofahrer persönlich und klingt erst einmal übertrieben, also bleibt man dran, um zu sehen, ob er stimmt. Er ist durch die Nature-Studie gedeckt: Im Schnitt schätzen Autofahrer ihre Kosten um 52 Prozent zu niedrig, die echten Kosten sind also gut doppelt so hoch wie die Schätzung. Variante 2 hatten wir gerade beim Kinder-Video, Variante 3 ist rätselhaft, braucht aber zu lange bis zur Auflösung.

## C. Drehbuch

Ein durchgehender One-Take an einer Straße mit vier Stationen in einer Reihe. Das Auto fährt von Station zu Station und zieht dabei die rote Route hinter sich her.

| Zeit (Stimme) | Bild | Was passiert |
|---|---|---|
| 0–3 s | Nah am Auto am Anfang der Straße | Titel „Was kostet dein Auto im Monat?“, die rote Route erscheint vor dem Auto. |
| 3–8 s | Tankstelle | Das Auto hält an der Zapfsäule, die Anzeige der Säule läuft. „157 €“ für Sprit und Pflege. |
| 8–12 s | Versicherung und Kfz-Steuer | Das Auto fährt weiter zum Versicherungsbüro, ein Brief „Kfz-Steuer“ steckt im Briefkasten. „116 €“. |
| 12–15 s | Werkstatt | Das Auto fährt auf die Hebebühne, daneben stehen Reifen. „87 €“. |
| 15–23 s | Autohaus | Das Auto parkt im Hof, das rote Preisschild hinter der Scheibe zählt von 34.349 € auf 23.429 € herunter. „182 €“ im Monat, in fünf Jahren fast 11.000 €. |
| 23–28 s | Die Kamera fährt zurück und zeigt die ganze Straße | Die rote Route verbindet alle vier Stationen. „543 €“ im Monat, „43 Cent“ pro Kilometer. |
| 28–35 s | Ganze Straße | „52 %“: So stark unterschätzen Autofahrer ihre Kosten im Schnitt. |
| 35–38,5 s | Ganze Straße | Frage „Was kostet dich dein Auto?“ |
| 38,5–42 s | Outro | Schlichte 2D-Outro mit dem roten Punkt. |

## D. Sprechertext für Tom (eleven_v4, Audio-Tags)

```
[curious] Dein Auto kostet dich wahrscheinlich doppelt so viel, wie du denkst.

[explaining] Nehmen wir einen neuen VW Golf. Fürs Tanken und die Pflege zahlst du rund hundertsechzig Euro im Monat. Versicherung und Steuer kosten etwa hundertfünfzehn Euro, Werkstatt und Reifen noch einmal knapp neunzig.

Der größte Posten fehlt aber noch, und den vergessen fast alle: der Wertverlust. Rund hundertachtzig Euro im Monat, in fünf Jahren fast elftausend Euro.

Zusammen sind das über fünfhundertvierzig Euro im Monat. Jeder Kilometer kostet dich gut vierzig Cent.

Eine Studie zeigt: Im Schnitt schätzen Autofahrer ihre Kosten nur halb so hoch ein, wie sie wirklich sind. Beim Tanken liegen sie richtig, alles andere unterschätzen sie.

[curious] Was kostet dich dein Auto im Monat? [short pause] [warm] Schreib's in die Kommentare.
```

(etwa 105 Wörter; Take 1 dauert 45,9 Sekunden, mit Outro wird das Video etwa 49,5 Sekunden lang)

## E. Szenenplan (Technik)

Three.js ohne Knete, Seite `auto/strasse.html?s=1|2|3`, Code `auto/src/strasse.js`. Eine Modellplatte mit einer Straße (Fahrbahn mit Markierungen, Bordsteine, Gehwege, Laternen, Bäume, Bänke, Verkehrsschilder) und vier Stationen in einer Reihe: Tankstelle mit Dach, Zapfsäulen und Preismast, Versicherungsbüro mit Briefkasten, Werkstatt mit Hebebühne und Reifenregal, Autohaus mit Glasfront und Gebrauchtwagen auf dem Hof. Das Hauptauto ist ein schlichter, moderner Kompaktwagen ohne Markenlogo. Firmenschilder stehen auf den Dächern, nie über Fenstern. Alles, was sich bewegt, fährt auf festen Bahnen, und kein Gebäude steht vor einer Station, die gerade gezeigt wird.

## F. Higgsfield-Prompts

Komplett in Three.js gebaut, Higgsfield wird nicht gebraucht. Falls nötig: „Tilt-shift miniature diorama of a small German street with a gas station, an insurance office, a car workshop and a car dealership in a row, a compact hatchback driving along a glowing red route line, soft morning light, highly detailed, stylized 3D render.“

## G. Animations- und Kameraanweisungen

Die Kamera begleitet das Auto ruhig von Station zu Station und bleibt dabei auf derselben Seite der Straße, damit nichts verdeckt wird. An jeder Station hält sie kurz etwas näher. Beim Wertverlust bleibt sie länger am Autohaus, damit man das Preisschild herunterzählen sieht. Danach fährt sie zurück auf die ganze Straße und bleibt dort bis zum Schluss. Kleine Bewegungen halten das Bild lebendig: Die Zapfsäulenanzeige läuft, die Hebebühne hebt das Auto an, Fahnen am Autohaus wehen leicht.

## H. Übergänge und Sounddesign

Musik „Radar Focus“. Ein leiser Motor- oder Rollgeräusch-Whoosh, wenn das Auto losfährt, das Klacken der Zapfpistole und das Zählwerk der Säule an der Tankstelle, ein Briefkasten-Klappern bei der Steuer, ein Druckluftschrauber in der Werkstatt, ein Klicken bei jedem Betrag und ein Münzklang beim Gesamtbetrag. Skript `audio_auto.py`, Liste in `SOUNDS.md`.

## I. TikTok-Titel, Beschreibung und Hashtags

Alle Texte je Kanal stehen in `social/Texte.md`.

## Faktencheck (Stand 29.11.2026)

- **Kosten des Beispielautos:** Der ADAC-Autokostenrechner nennt für den VW Golf 1.5 TSI GOAL (Baujahr 07/24 bis 06/25, Fahrzeugpreis 34.349 €) 543 € im Monat oder 43,5 Cent pro Kilometer. Davon entfallen 182 € auf den Wertverlust, 157 € auf die Betriebskosten, 116 € auf die Fixkosten und 87 € auf die Werkstattkosten (zusammen 542 €, die Abweichung ist Rundung). Der ADAC rechnet mit fünf Jahren Haltedauer und 15.000 Kilometern im Jahr. Die ADAC-Seiten selbst ließen sich aus dieser Umgebung nicht öffnen, die Werte stammen aus den Suchergebnissen zu den ADAC-Katalogseiten und werden vor dem Rendern noch einmal geprüft.
- **Was in den Posten steckt:** Betriebskosten sind Kraftstoff, Öl, AdBlue und Pflege, Fixkosten sind Steuer und Versicherung, Werkstattkosten sind Inspektionen, Verschleißteile und Reifenersatz. Tom sagt deshalb „Tanken und die Pflege“, „Versicherung und Steuer“ und „Werkstatt und Reifen“.
- **„Über fünfhundertvierzig Euro“:** Neuere Golf-Ausstattungen ab 06/25 kosten laut ADAC deutlich mehr, zum Beispiel der 1.5 eTSI ENERGY DSG mit einem Fahrzeugpreis von 40.700 € rund 777 € im Monat. Der GOAL ist also eher die günstige Variante, deshalb „über“.
- **Wertverlust in fünf Jahren (eigene Rechnung):** 182 € × 60 Monate = 10.920 €, also „fast elftausend Euro“. Das Preisschild im Video zählt von 34.349 € auf 23.429 € herunter.
- **Studie:** Andor, Gerster, Gillingham und Horvath, „Running a car costs much more than people think“, Nature 580 (2020), S. 453–455 (RWI, Universität Mannheim, Yale). Befragte Autobesitzer in Deutschland schätzten ihre monatlichen Gesamtkosten im Schnitt um 221 € zu niedrig, das sind 52 Prozent der tatsächlichen Kosten. Die Kraftstoffkosten schätzten sie recht genau, unterschätzt wurden vor allem Wertverlust, Steuern, Versicherung und Reparaturen. Bei 52 Prozent Unterschätzung liegt die Schätzung bei 48 Prozent der echten Kosten, die echten Kosten sind also etwa doppelt so hoch, daher die Hook.
- **Einschränkung:** Die Zahlen gelten für dieses eine Auto mit den ADAC-Annahmen. Wer weniger fährt, ein älteres oder günstigeres Auto hat, zahlt weniger, und Zinsen für einen Kredit sind nicht eingerechnet.

Quellen: ADAC-Autokostenrechner, Katalogseite VW Golf 1.5 TSI GOAL (07/24–06/25) und VW Golf 1.5 eTSI ENERGY DSG; ADAC-Kostencheck Kompaktklasse (Annahmen fünf Jahre, 75.000 km); Andor u. a., Nature 2020, und Pressemitteilung des RWI über idw-online.de.
