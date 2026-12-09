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

## E Szenenplan (umgesetzt als Cockpit-Fahrt, Stil 6 in hell, vom Nutzer am 09.12.2026 freigegeben)

Das ganze Video ist eine einzige ruhige Fahrt aus der Sicht des Fahrers durch eine weihnachtliche Innenstadt zur blauen Stunde (`blitzer/fahrt.html`, `src/fahrt.js`, 78,3 s). Links und rechts stehen moderne, abgerundete Häuser mit Balkonen, Läden und begrünten Dächern, über der Straße hängen Lichterketten mit Sternen. Im Head-up-Display stehen Tempo und das 50er-Schild, rechts steckt das Handy mit der Blitzer-App in der Halterung. Es gibt keine Schnitte, die Stationen kommen nacheinander am Straßenrand vorbei:

Fassung 2 (09.12.2026, Wunsch des Nutzers „viel zu eintönig, da passiert nichts“ und „die Münzen sehen nicht gut aus“): Die Sicht bleibt im Cockpit, aber an jeder Station passiert etwas. Die Münzen sind ganz entfallen.

1. **Hook (0–5 s):** Die Blitzersäule rechts blitzt rot bei 63 km/h, und sofort springt das Blitzerfoto ins Bild: unser Auto von vorn mit dem Fahrer hinter der Scheibe, schwarz-weiß, mit Datenleiste „09.12.2026 17:42:08, 63 km/h, zul. 50 km/h“. Das Handy warnt „Blitzer in … m“.
2. **4.756 Blitzer (5–12,7 s):** Im Head-up-Display zeichnet sich der Umriss Deutschlands, darin erscheinen 4.756 rote Punkte. Danach blitzen rechts nacheinander ein Blitzer auf dem Stativ und ein Blitzer-Anhänger, dann alle drei zusammen.
3. **Hamburg und Berlin (12,7–22,2 s):** Vor uns steht ein Lieferwagen mit Warnblinker in zweiter Reihe, ein Paketbote steht mit einem Paket auf dem Gehweg. Der Blinker tickt, und wir überholen, kurz nachdem ein Transporter entgegengekommen ist. Die große Zahl zählt bis 41,8 und dann bis 37,9 Millionen Euro.
4. **Bielefelder Berg (22,2–29,7 s):** Wir ordnen uns wieder rechts ein, gleich danach kommt der Bus entgegen. Die Zahl zählt bis 67 Millionen Euro.
5. **Bußgelder (29,8–46,3 s):** Das Handy warnt vor der zweiten Säule, das Auto wird schneller (60, 65, 74 km/h), und nach jedem der drei Blitze fliegt ein Bußgeldbescheid von rechts ins Auto (30 €, 50 €, 115 € + 1 Punkt), schwebt kurz lesbar und rutscht auf den Beifahrersitz. Am Ende der Straße erscheint das Rathaus mit Uhr.
6. **Blitzer-App (46,4–60,5 s):** Vor dem Rathaus steht ein Polizeiauto mit Blaulicht, ein Polizist hält die Kelle hoch. Wir blinken, fahren rechts ran und halten. Der Polizist geht vor dem Auto zur Fahrerseite, das Handy zeigt „75 € + 1 Punkt“, danach „75 € > 50 €“.
7. **Allgemeiner Haushalt (60,5–67 s):** Wir fahren weiter, direkt auf den Schriftzug „RATHAUS“ zu und unter dem Rathaus hindurch.
8. **Frage (67–75,3 s):** Während wir aus der Durchfahrt kommen, erscheint die Karte „A Abzocke / B Sicherheit“, das Auto rollt langsam aus. Danach die schlichte 2D-Outro mit dem roten Punkt.

## F Higgsfield-Prompts (nur für Referenzbilder, Kosten vorher nennen)

- Start image: „Miniature clay diorama of a German street at dusk, a grey speed camera pillar flashing red at a small blue car, a town hall with a clock tower and a pile of gold coins, pastel colours on a lilac clay board, soft studio light, vertical 9:16“. Motion: „slow dolly along the street, the red flash pulses once, coins pop up one by one“.
- Start image: „First-person view from a car at night on a German city street, glowing head-up display shows 63 km/h, a speed camera on the right flashes red, street lamps, wet asphalt, cinematic, vertical 9:16“. Motion: „car drives slowly forward, the red flash lights up the road, subtle camera shake“.

## G Animations- und Kameraanweisungen

- Die Kamera sitzt fest auf dem Fahrersitz. Beim Überholen und beim Ranfahren an die Polizei wechselt das Auto ruhig die Spur, und der Blick dreht dabei leicht in die Fahrtrichtung. Das Tempo folgt einem ruhigen Profil ohne Ruckler, bei der Polizei steht das Auto gut drei Sekunden still.
- Der rote Blitz ist der rote Faden: Säulen, Stativ und Anhänger blitzen rot, dazu sind der Ring des 50er-Schilds und die Blitzer-Punkte der HUD-Karte rot.
- Das Blitzerfoto wird beim Laden einmal aus Sicht der Säule gerendert (Auto von außen mit Fahrer), die Bußgeldbescheide sind Teil des Innenraums und kommen nie durch Armaturenbrett, Handy oder A-Säule.
- Gegenverkehr fährt nur auf seiner Spur und ist frei, solange wir überholen. Lieferwagen, Polizeiauto, Polizist und Paketbote stehen so, dass unser Auto sie nie berührt, Fußgänger laufen nie durch sie hindurch (Prüfung mit `window.CHECK`). Die Kelle verdeckt den Schriftzug „RATHAUS“ nicht.
- Das Head-up-Display zeigt das Tempo, das zur Geschichte passt (63 km/h im Hook, 74 km/h bei 115 Euro, 0 km/h beim Halt), und die grünen Blinkerpfeile. Das Handy wechselt zwischen Sperrbildschirm, Warnung und Bußgeld.
- Titel, große Zahlen, Untertitel und Quellenzeile wie im Kanal-Standard. Der Titel „Allgemeiner Haushalt“ kommt erst, wenn der Schriftzug „RATHAUS“ aus dem Bild ist. Die Frage-Karte ist deckend weiß.

## H Übergänge und Sounddesign

- Es gibt keine Schnitte. Unter dem ganzen Video liegt leise das Innengeräusch eines fahrenden Autos, beim Halt an der Polizei leiser und in der Rathaus-Durchfahrt etwas voller.
- Jeder rote Blitz bekommt ein kurzes Blitzgeräusch mit leisem Auslöser, das Blitzerfoto einen kleinen Pop beim Erscheinen und einen leisen Whoosh beim Hinausgleiten, die HUD-Karte einen hellen Klick.
- Das Blinkerrelais tickt im Takt der grünen Pfeile, die Bußgeldbescheide gleiten mit einem Papiergeräusch ins Auto, beim Ranfahren an die Polizei gibt es einen kurzen, gedämpften Sirenen-Stoß.
- Das Handy macht bei jeder Warnung einen kurzen Hinweiston, vorbeifahrende Autos ein leises, gefiltertes Vorbeifahrgeräusch.
- Frage-Karte mit Pop, Markieren von A und B mit den Klicks des Nutzers, Outro mit Whoosh und Glocke.
- Musik „Radar Focus“ nach `kit/mix.py`, beide Fassungen −14 LUFS. Die genaue Liste steht in `SOUNDS.md`.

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
