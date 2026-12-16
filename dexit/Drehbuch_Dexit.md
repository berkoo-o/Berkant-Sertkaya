# Drehbuch: Was wäre, wenn Deutschland aus der EU austritt?

Stand: 16.12.2026 · **Fassung 3 des Videos (fertig gerendert):** Länge 76,3 Sekunden (Stimme 72,7 s, dann Outro) · Stimme Tom Magic, Take 1 der Fassung 2 · Musik „Fragment“ · Ordner `dexit/`

Verlauf der Fassungen: Fassung 1 (Europakarte, 94,5 s, gerendert am 14.12.2026) liegt in `renders/`. Fassung 2 (15.12.2026) hat denselben Karten-Look mit Pointe im Hook, gekürztem Recht und neuer Stimme, sie wurde nicht gerendert, weil dem Nutzer der Karten-Look nicht mehr gefiel („Mir gefällt die Animationen an sich nicht“). Danach hat er aus drei Stiltests Stil A gewählt, „aber mit was anderem als Stühle“, und daraus die Scheibe aus 27 Teilen (Stiltest A3). Fassung 3 erzählt alles an diesem einen Modell, Fassung 4 war die Gegenprobe mit eigenen Szenen und harten Schnitten. Gewählt am 15.12.2026: **Fassung 3**, mit dem Auftrag, Übergänge, Kameraführung, Flackern und Symmetrie durch Agenten prüfen zu lassen und danach fertig zu rendern.

Stiltests (Einstiegsbild): `Stiltest_1_Knete.jpg`, `Stiltest_2_Modell_farbig.jpg`, `Stiltest_3_Nachtmodell.jpg`, Übersicht `Stiltests_Uebersicht.jpg`. Seite `dexit/stiltest.html?s=1`, `?s=2&k=1`, `?s=2&k=2`. Roter Faden ist in allen drei Stilen der rote Umriss der Lücke, die Deutschland in Europa hinterlässt.

Gewählt (12.12.2026): Stil 1, aber als Karte über das ganze Bild und mit deutlich weniger Knete-Struktur (`dexit/src/s3.js`, `stiltest.html?s=3`). Alle EU-Länder sind einheitlich blau, die übrigen Länder sandfarben. Beim Austritt hebt sich Deutschland heraus und wechselt die Farbe (Fassung „grau“ = sandfarben wie die Nicht-EU-Länder oder Fassung „gold“). Der Nutzer hat am 12.12.2026 **gold** gewählt, das ist jetzt der Standard. Testbilder `Stiltest_1b_*.jpg`, Animation `Vorschau_1b_Austritt.mp4`.

## A Drei Hook-Varianten

1. „Was wäre, wenn Deutschland aus der EU austritt? Spielen wir das einmal durch.“
2. „690 Milliarden Euro. So teuer wäre ein EU-Austritt für Deutschland, schätzt eine Studie.“
3. „Deutschland zahlt jedes Jahr Milliarden mehr an die EU, als zurückkommt. Also einfach raus?“

## B Beste Hook

- Fassung 2: Variante 1 als Frage, direkt danach das Versprechen aus Variante 2 („13 Milliarden sparen, gut zehnmal so viel verlieren. Hier ist die Rechnung.“)
- Frage im Titel = Bild: Deutschland hebt sich aus der Karte, roter Umriss bleibt zurück
- Versprechen in den ersten 10 s: zwei Zahlen, Auflösung erst am Ende → hält die Zuschauer
- Neutral formuliert („laut einer Studie“, „geschätzt“), trotzdem kommentarstark

## C Drehbuch

Fassung 3 (Zeiten im Video, Stimme beginnt bei 0,15 s):

| Zeit | Bild | Ton (Tom) | Text im Bild |
|---|---|---|---|
| 0–10 s | EU-Scheibe aus 27 Teilen von vorn, Deutschlands Teil fährt heraus und wird gold, Lücke rot; davor 13 Goldbarren und 138 rote | Hook + Versprechen | Titel, dann „13 Mrd. €“ → „gut 10-mal“ → „Hier ist die Rechnung“ |
| 10–18 s | Vertrag auf der Mitte, dann zwei Scheiben Bundestag und Bundesrat, je zwei Drittel werden gold | Artikel 50, Zweidrittelmehrheit | „Artikel 50“, „2/3“ |
| 18–30 s | Grenze mit Schranke und Stau, Handy „Roaming 0 €“, goldene Figur mit Koffer und Antrag | Zoll, teurere Waren, Roaming, Arbeiten in Spanien | Titel je Thema |
| 30–49 s | Container, 100 Würfel, roter Stapel wächst auf 690 Barren, 25 Figuren werden rot | rund die Hälfte der Exporte, −5,6 %, 690 Mrd. €, 2,5 Mio. Jobs | große Zahlen |
| 49–67 s | Totale: Ersparnis, Schaden und Jobs nebeneinander, Münzen fliegen | Nettobeitrag 13,1 Mrd. €, 157 € pro Kopf, 65 Mrd. in fünf Jahren | Zahlen, dann „gut 10-mal“ in Rot |
| 67–76 s | ganzes Modell von vorn, alle Stationen rund um die Scheibe | Frage | Frage-Karte, BESSER / SCHLECHTER, Outro |

## D Sprechertext für Tom

Fassung 3 des Textes (15.12.2026, 180 Wörter, Stimme 72,7 s). Gegenüber dem Text vom 12.12.2026 gestrichen: „Spielen wir das einmal durch“, Artikel 23 Grundgesetz als eigener Satz, die zwei Jahre Verhandlung, „aus Frankreich oder Italien“, der Brexit-Vergleich beim Roaming, „Möglich wäre ein Austritt also, aber teuer“. Neu: das Versprechen im Hook und die Rechnung über fünf Jahre (5 × 13,1 = 65,5 Mrd. €, gesprochen „rund 65 Milliarden“). Stimme: `voice/voice.mp3` = Take 1 (72,6 s), Take 2 (73,0 s) als Alternative, beide wortgetreu, Wortzeiten in `voice/words.json` (ElevenLabs-Transkription). Der frühere Text und die frühere Stimme stehen in der Git-Historie (Commit 6dada9d).

[curious] Was wäre, wenn Deutschland aus der EU austritt? [short pause] Es würde 13 Milliarden Euro im Jahr sparen und laut einer Studie gut zehnmal so viel verlieren. Hier ist die Rechnung.

[explaining] Erlaubt wäre das nach Artikel 50 des EU-Vertrags, in Deutschland bräuchte es dafür aber wohl eine Zweidrittelmehrheit.

[short pause] Das würdest du merken: An der Grenze könnten wieder Zollkontrollen kommen, und viele Waren könnten teurer werden. Kostenloses Roaming wäre nicht mehr garantiert, und wer in Spanien arbeiten will, bräuchte womöglich eine Genehmigung.

[serious] Am härtesten träfe es die Wirtschaft, denn rund die Hälfte der deutschen Exporte geht in andere EU-Länder. Das Institut der deutschen Wirtschaft schätzt, dass die Wirtschaftsleistung nach fünf Jahren um 5,6 Prozent niedriger läge. Zusammengerechnet wären das rund 690 Milliarden Euro und etwa zweieinhalb Millionen Jobs.

[explaining] Sparen würde Deutschland seinen Nettobeitrag: 2024 zahlte es 13,1 Milliarden Euro mehr an die EU, als zurückkam, etwa 157 Euro pro Kopf. Über fünf Jahre sind das rund 65 Milliarden. Der geschätzte Schaden wäre gut zehnmal so groß.

[curious] Was meinst du: Stünde Deutschland ohne die EU besser oder schlechter da? Schreib es in die Kommentare.

## E Szenenplan

Fassung 3, umgesetzt in `dexit/video3.html` (`src/video3.js`, Bausteine in `src/eu.js` und `src/common.js`). Alle Zeiten hängen an den Wörtern in `voice/words.json`. Kein einziger Schnitt: eine durchgehende Kamerafahrt einmal im Uhrzeigersinn um das Modell.

Aufbau des Modells:
- runde Scheibe aus 27 Teilen in EU-Blau, je Teil eine wehende Flagge, in der Mitte zwölf goldene Sterne
- Stationen auf einem Ring um die Scheibe, alle 40 Grad, spiegelbildlich zur Mittelachse
- vorn Ersparnis (Goldbarren), rechts davon Schaden (rote Barren), Jobs (Figuren), Würfel, Container
- links davon Bundestag und Bundesrat, Grenze, Handy, Spanien
- Maßstab: 1 Barren = 1 Mrd. €, 1 Würfel = 1 %, 1 Figur = 100.000 Jobs
- Rot und durchscheinend mit gestricheltem Umriss = das, was fehlt

Stationen der Fahrt (Zeit im Video):
1. **0–10,3 s, Hook, Scheibe von vorn**
   - Deutschlands Teil fährt ab dem ersten Bild heraus, wird gold, Lücke leuchtet rot
   - langsamer Schwenk auf die zwei Stapel: 13 Goldbarren, 138 rote Barren
   - „13 Mrd. €“ → „gut 10-mal“ → „Hier ist die Rechnung“
2. **10,3–18,0 s, Recht**
   - Flug zur Mitte: Vertrag „Artikel 50“ stellt sich auf
   - Kranfahrt hinunter zu Bundestag und Bundesrat, je zwei Drittel werden gold, „2/3“
3. **18,0–30,2 s, Alltag**
   - Grenze: Schranke senkt sich, Fahrzeuge stauen sich, Preisschild an den Waren
   - Handy: „0 €“ wird zum roten gestrichelten Umriss
   - Spanien: goldene Figur mit Koffer vor geschlossener Schranke, Antrag mit Stempel „in Prüfung“
4. **30,2–49,1 s, Wirtschaft**
   - zehn Container, fünf fahren zur Scheibe („rund 50 %“)
   - 100 Würfel, 5,6 werden rot („−5,6 %“)
   - Kranflug zum Schaden: roter Stapel wächst auf 690 Barren, 25 Figuren werden rot („2,5 Mio.“)
5. **49,1–66,7 s, Nettobeitrag, Totale**
   - Ersparnis, Schaden und Jobs zusammen im Bild
   - Münzen fliegen von Deutschlands Teil zur Mitte, weniger kommen zurück
   - „13,1 Mrd. €“, Figur mit Schild „157 €“, Goldstapel wächst auf 65 Barren, „gut 10-mal“ in Rot
6. **66,7–76,3 s, Frage**
   - Flug zurück nach vorn, alle Stationen erscheinen nacheinander wieder
   - Frage-Karte, Kacheln BESSER und SCHLECHTER, „Schreib es in die Kommentare“
   - ab 73,1 s schlichte 2D-Outro, Logo unter dem Modell

Verworfen: Fassung 2 auf der Europakarte (`video.html`) und Fassung 4 mit eigenen Szenen und 14 harten Schnitten (`video4.html`).

## F Higgsfield-Prompts (optional, nur als Referenzbilder)

Gebaut wird alles in Three.js. Higgsfield nur, wenn ein Referenzbild für Details hilft; Bild mit GPT Image 2 etwa 1 Credit, aktuell 7 Credits übrig. Kosten vor jedem Einsatz nennen.

- **Szene 1, Startbild:** „Handcrafted 3D map model of Europe seen from above at a 50 degree angle, EU countries as colourful raised plates with tiny trees and houses, Germany lifted out of its place and hovering above the map, a glowing red outline marking the empty spot, soft studio light, tilt-shift miniature look, vertical 9:16“
  - Bewegung: „Germany slowly rises out of the map while the camera glides gently forward, red outline stays, no text“
- **Szene 3, Startbild:** „Miniature border crossing on a model map, white barrier gate lowering, three small trucks waiting in a queue, tiny customs booth, soft daylight, shallow depth of field, vertical 9:16“
  - Bewegung: „the barrier lowers slowly, trucks stop, camera pans slightly left“

## G Animation und Kamera

- Kamera: eine Fahrt ohne Schnitt, Richtung immer gleich (einmal um das Modell), Flüge mit weichem An- und Abbremsen, dazwischen nur ganz langsame Drift
- Blickrichtung, Höhe und Abstand werden einzeln überblendet, der Abstand im Verhältnis (gleichmäßiges Heran- und Wegfahren)
- Hauptlicht dreht mit der Kamera, bleibt während der langsamen Drift stehen (kein Lichtsprung, keine wandernden Schatten im Stand)
- Stationen erscheinen erst, wenn der Flug zu ihnen beginnt, und verschwinden erst, wenn sie aus dem Bild sind; nichts taucht im Bild auf oder springt weg
- Ausnahme mit sichtbarem Schrumpfen (0,3 s): Spanien-Figur und Antrag, Würfel
- Schilder, Vertrag, Antrag und Handy (im Schlussbild) drehen sich zur Kamera
- Balken füllen sich von der Mitte, Schranke in der Bildmitte, Fahrzeuge spiegelbildlich
- nahe Kameragrenze wird je Bild nachgeführt (kein Flimmern übereinanderliegender Flächen)
- Prüfwerkzeug `node kit/cutcheck.mjs dexit/video3.html 0.1`: meldet Stationen, die im Stand vom Bildrand angeschnitten sind
- bewusst so gelassen: in der Nahaufnahme am Vertrag ragt das goldene Teil unten rechts ins Bild

## H Übergänge und Sounddesign

- Musik „Fragment“, Mix nach `kit/mix.py`, −14 LUFS, Fassung mit Musik und nur mit Effekten (`audio_dexit3.py`, Zeiten hängen an Wörtern und Flügen)
- Whoosh nur auf Bewegung: Teil fährt heraus, Flug zum Vertrag, zum Alltag, zur Wirtschaft, Container, Flug zum Schaden, zum Nettobeitrag, zurück aufs ganze Modell
- Klick: 13 Barren liegen, 138 Barren stehen, Zweidrittel-Segmente, Schranke unten, „0 €“ wird zur Lücke, Würfel werden rot, Stapel steht bei 690, Kacheln
- Pop: Vertrag, zwei Scheiben, Preisschild, Antrag, erste Figur, Figur mit „157 €“, „gut 10-mal“, Frage-Karte
- Stempel bei „Genehmigung“, Münze landet in der Mitte, Münzstapel beim Wachsen auf 65
- Outro: Pop und Glockenspiel
- alle Effekte klar unter der Stimme, kein Sound ohne sichtbare Bewegung
- Sound-IDs und Zeiten in `dexit/SOUNDS.md`

## I TikTok

- **Titel:** Was wäre, wenn Deutschland aus der EU austritt?
- **Beschreibung:** Dexit als Gedankenexperiment: Wie ein Austritt ablaufen würde, was sich für dich ändert und was er laut einer Studie kosten könnte. Quellen: IW Köln (2024), Destatis, bpb, Art. 50 EUV, Art. 23 GG. Stand: 15.12.2026. Modell vereinfacht.
- **Hashtags:** #function #dexit #eu #deutschland #wirtschaft #politik #lernenmittiktok #wissen
- **Angepinnter Kommentar:** Besser oder schlechter ohne EU? Schreib deine Meinung, aber bleib fair. Alle Zahlen und Quellen stehen in der Beschreibung.

## Faktencheck

| Aussage | Beleg | Quelle |
|---|---|---|
| Jeder Mitgliedstaat darf austreten | Art. 50 Abs. 1 EUV | [EUR-Lex, EUV Art. 50](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX:12016M050) |
| Zwei Jahre Verhandlungszeit (verlängerbar) | Art. 50 Abs. 3 EUV | wie oben |
| Hürde Grundgesetz, Zweidrittelmehrheit | Art. 23 Abs. 1 GG als maßgebliche Vorschrift, Änderung nach Art. 79 Abs. 2 GG; Mehrheitsmeinung, keine ausdrückliche Austrittsregel im GG | [Art. 23 GG](https://www.gesetze-im-internet.de/gg/art_23.html), [LTO](https://www.lto.de/recht/hintergruende/h/deutschland-bundeslaender-austritt-eu-europa-verfassungswidrig-brexit-dexit), [Uni Erfurt](https://www.uni-erfurt.de/en/university/current/news/news-detail/so-einfach-ist-der-dexit-nicht-zu-machen) |
| Keine verbindliche Volksabstimmung | GG sieht auf Bundesebene keinen verbindlichen Volksentscheid dafür vor (Wissenschaftlicher Dienst, zitiert bei DWN) | [DWN](https://deutsche-wirtschafts-nachrichten.de/708416) |
| Roaming nach dem Brexit | EE (ab 2022 für Neukunden, 2 £/Tag), Vodafone (2,25 £/Tag), Three (ab Mai 2022) | [ITPro](https://www.itpro.com/uk/hardware/mobile/359984/ee-to-reintroduce-europe-roaming-charges), [GSMArena](https://m.gsmarena.com/its_not_just_ee_vodafone_and_three_are_bringing_back_roaming_fees_for_the_eu_as_well-news-52491.php) |
| Etwa die Hälfte der Exporte in die EU | 49,7 % (2024, Destatis-Globalisierungsindikatoren, VGR-Basis); nach Außenhandelsstatistik 2025 rechnerisch 55,9 % (Drittstaaten 44,1 %) → im Video „etwa die Hälfte“ | [Destatis Tabelle](https://www.destatis.de/DE/Themen/Wirtschaft/Globalisierungsindikatoren/Tabellen/09_VGR.html), [Destatis PM März 2026](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/03/PD26_093_51.html) |
| −5,6 % BIP nach fünf Jahren, 690 Mrd. €, 2,5 Mio. Jobs | IW-Trends 2/2024 (Bardt, Bolwin, Busch, Matthes), Methode: synthetische Kontrollgruppe nach dem Vorbild Brexit; Kritik der HSU Hamburg: eher unterschätzt | [IW Pressemitteilung](https://www.iwkoeln.de/presse/pressemitteilungen/hubertus-bardt-lennart-bolwin-berthold-busch-juergen-matthes-dexit-wuerde-690-milliarden-euro-kosten.html), [IW-Trends PDF](https://www.iwkoeln.de/fileadmin/user_upload/Studien/IW-Trends/PDF/2024/IW-Trends_2024-02-06_Bardt_et_al.pdf), [HSU Hamburg](https://www.hsu-hh.de/ordnung/wp-content/uploads/sites/549/2024/06/EWUA_Dexit_JF_240603.pdf) |
| Nettobeitrag 2024: 13,1 Mrd. €, 157 € pro Kopf | operative Haushaltssalden; Bundesbank rechnet anders (etwa 18 Mrd. €, andere Abgrenzung) | [bpb](https://www.bpb.de/70580), [IW](https://www.iwkoeln.de/presse/pressemitteilungen/berthold-busch-samina-sultan-bjoern-kauder-deutschland-bleibt-trotz-wirtschaftskrise-groesster-nettozahler.html), [Bundesbank](https://www.bundesbank.de/de/aufgaben/themen/monatsbericht-zum-eu-haushalt-2024-deutschland-weiterhin-nettozahler-aber-kein-spitzenreiter-967478) |
| Zweidrittelmehrheit: 420 von 630 Abgeordneten, 46 von 69 Stimmen | Art. 79 Abs. 2 GG (zwei Drittel der Mitglieder des Bundestags und zwei Drittel der Stimmen des Bundesrats); Bundestag seit 2025 mit 630 Sitzen, Bundesrat mit 69 Stimmen | [Art. 79 GG](https://www.gesetze-im-internet.de/gg/art_79.html), [Bundestag](https://www.bundestag.de/abgeordnete), [Bundesrat](https://www.bundesrat.de/DE/bundesrat/verteilung/verteilung-node.html) |
| Roaming ohne Aufpreis in der EU seit 2017 | „Roam like at home“ seit 15.06.2017 (eingeführt mit Verordnung (EU) 2015/2120, seit 2022 Verordnung (EU) 2022/612, gültig bis 2032) | [EUR-Lex, VO 2022/612](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX:32022R0612) |
| „gut zehnmal so viel“ / „rund 65 Milliarden“ | 13,1 Mrd. € × 5 Jahre = 65,5 Mrd. € gegen 690 Mrd. € (Faktor 10,5); im Hook gerundet „13 Milliarden Euro im Jahr“ | Rechnung aus den Zahlen oben |

Bewusst weggelassen: Aussagen zu einer neuen D-Mark (reine Spekulation) und konkrete Zollsätze (hängen vom Austrittsabkommen ab).
