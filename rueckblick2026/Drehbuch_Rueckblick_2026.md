# „Das ist 2026 alles passiert“ – Drehbuch (Entwurf vom 31.12.2026, wartet auf Freigabe)

Ziel: Neujahr online. 1080 × 1920, rund 65 bis 70 s (164 Wörter bei Toms üblichem Tempo), 50 Bilder/s, nahtloser Loop. Wunsch des Nutzers: Originalaufnahmen einbauen, höchste Qualität.

## Idee

- Wand mit zwölf beleuchteten Fächern (3 × 4), in jedem Fach ein Monat als hochwertige, bewegte Miniatur.
- Kamera fliegt in ein Fach, das Modell wird im selben Blickwinkel zur **Originalaufnahme** (Match-Cut „Modell wird Wirklichkeit“), dann weiter ins nächste Fach.
- Spannungsbogen: Ein Fach bleibt dunkel („mindestens einen Monat hast du vergessen“). Aufgelöst wird es erst nach gut 50 Sekunden, beim Oktober.
- Keine KI-Bilder: Neben echten Aufnahmen muss man sich auf jedes Bild verlassen können.

## A Drei Hook-Varianten

1. „Das ist 2026 alles passiert, und mindestens einen Monat hast du schon vergessen.“
2. „2026 fing damit an, dass in Berlin das Licht ausging. Und danach wurde es nicht ruhiger.“
3. „Zwölf Monate, zwölf Bilder: Bei welchem denkst du zuerst, das war doch nie im Leben dieses Jahr?“

## B Beste Hook: 1

- Sagt sofort, worum es geht, und fordert das Gedächtnis heraus.
- Bild passt: elf Fächer leuchten, eines ist dunkel, das Auge sucht es.
- Der Satz „Das ist 2026 alles passiert“ trägt zugleich den Loop.

## C Drehbuch

| Zeit (ca.) | Sprecher | Bild | Original |
|---|---|---|---|
| 0–5 s | Das ist 2026 alles passiert, und mindestens einen Monat hast du schon vergessen. | Wand mit zwölf Fächern, alles bewegt sich, ein Fach dunkel und flackernd; Kamera zieht schnell heran | – |
| 5–11 s | Januar: verschneite Berliner Häuserzeile, Fenster gehen Haus für Haus aus | 3D | Foto offen, noch keines gefunden |
| 11–15 s | Februar: Tanker in der Meerenge, rotes Warnlicht | 3D → Aufnahme | US-Militärvideo auf DVIDS, gemeinfrei (nur Schiffe, keine Einschläge) |
| 15–23 s | März: Wal im flachen Wasser, Helfer, Bagger | 3D → Foto mit Tiefe | Wikimedia-Sammlung „Timmy (whale)“ |
| 23–29 s | April: Kapsel vor dem Mond | 3D → Foto | NASA, Fotos der Crew vom 06. und 07.04.2026, gemeinfrei |
| 29–34 s | Mai: Zapfsäule, Preis läuft hoch, Rabatt-Schild klappt um | 3D | – |
| 34–39 s | Juni: Thermometer steigt auf 41,8, Boden reißt | 3D → Foto | Berlin, 28.06.2026, Wikimedia |
| 39–44 s | Juli: Pokal, Konfetti, Stadion | 3D | kein FIFA-Material (geschützt) |
| 44–48 s | August: Mond schiebt sich vor die Sonne | 3D → Aufnahme | Spanien, 12.08.2026, Fotos und Videos, CC BY 4.0 |
| 48–55 s | September: Wahlurne, Balken 43,8 % | 3D → Foto | Landtag Magdeburg, Foto noch zu prüfen |
| 55–60 s | Oktober: **das dunkle Fach geht an**, Medaille und Mikroskop | 3D | – |
| 60–64 s | November: Kapitol | 3D → Foto | Kapitol, Foto noch zu prüfen |
| 64–68 s | Dezember: Hafen von Havanna bei Nacht, Suchscheinwerfer | 3D (Modell aus `kuba3d/`) | – |
| 68–73 s | Frage, dann Übergang in den Anfang | Kamera zieht zurück, alle zwölf Fächer leuchten; bei „denn“ erlischt das eine Fach wieder: Bild = erstes Bild | – |

## D Sprechertext (Tom)

[curious] Das ist 2026 alles passiert, und mindestens einen Monat hast du schon vergessen. [explaining] Im Januar sitzen in Berlin 45.000 Haushalte im Dunkeln, nach einem Brandanschlag auf Stromkabel. Im Februar greifen Israel und die USA den Iran an. [warm] Im März strandet Wal Timmy in der Ostsee. Halb Deutschland fiebert mit, aber er schafft es nicht. [curious] Im April fliegen vier Menschen um den Mond, weiter weg von der Erde als je ein Mensch zuvor. [explaining] Im Mai ist der Sprit so teuer, dass es einen Tankrabatt gibt. Im Juni fällt der Hitzerekord: 41,8 Grad. Im Juli wird Spanien Weltmeister, da ist Deutschland längst wieder zu Hause. Im August verschwindet die Sonne hinter dem Mond. Im September gewinnt die AfD in Sachsen-Anhalt mit 43,8 Prozent, seit Dezember regiert dort ihr erster Ministerpräsident. [curious] Und der Oktober? Da geht der Nobelpreis für Medizin auch an zwei Deutsche. [explaining] Im November verlieren Trumps Republikaner den Kongress. Und im Dezember bombardieren die USA Kuba. [warm] Welcher Monat bleibt dir im Kopf? Überleg gut, denn:

(Schleife: „Das ist 2026 alles passiert …“)

## E Szenenplan

- 14 Einstellungen, eine durchgehende Kamerafahrt, keine harten Schnitte.
- Jeder Monat: Flug ins Fach 0,6 s, Miniatur 1,5 bis 2 s, Original 1,5 bis 2,5 s, weicher Flug weiter.
- Oben groß der Monat als Titel, bei Januar, Juni und September die Zahl.

## F Higgsfield-Prompts

- Keine. Im Rückblick nur echte Aufnahmen und eigene Modelle, keine erfundenen Bilder.

## G Animation und Kamera

- Miniaturen mit echten Materialien (Metall, Glas, Schnee, Wasser), warmes Fachlicht, geringe Tiefenschärfe, weiche Schatten durch Mehrfachbelichtung.
- Fotos in Ebenen zerlegt, leichte Kamerafahrt mit Tiefe statt stehendem Bild. Inhalt bleibt unverändert.
- „Folgen“-Blase bei etwa 35 s direkt über dem Profilbild.
- Originale in der Quellenzeile klar gekennzeichnet: „Originalaufnahme: NASA“, sonst „Modell vereinfacht“.

## H Übergänge und Sounddesign

- 0 s: schwerer Schalter, Brummen des flackernden Fachs, kurzer Luftzug beim Heranfahren.
- Je Monat ein echtes Geräusch: Strom fällt ab, Schiffshorn, Meer und Wal, Funk und Stille im All, Zapfpistole, Zikaden, Stadionjubel, Menge staunt, Stimmzettel, Medaille, Hammer, ferne Sirene.
- Übergang Modell → Original: weicher tiefer Zug, kein Knall.
- Musik mit Auftrieb, drei Hörproben zur Auswahl; läuft über die Nahtstelle weiter. −14 LUFS.

## I TikTok-Beschreibung

```
Das ist 2026 alles passiert, und mindestens einen Monat hast du schon vergessen. Vom Stromausfall in Berlin bis zu Wal Timmy, vom Mondflug bis zum Hitzerekord.

Welcher Monat bleibt dir im Kopf?

Quellen: bpb, ZDFheute, DWD, NASA. Stand: 31.12.2026
#2026 #jahresrückblick #nachrichten #deutschland #function
```

## Faktencheck (Stand 31.12.2026)

| Monat | Aussage | Quelle |
|---|---|---|
| Januar | rund 45.000 Haushalte ohne Strom nach Brandanschlag vom 03.01., am 07.01. behoben | [Senat Berlin](https://www.berlin.de/sen/web/presse/pressemitteilungen/2026/pressemitteilung.1629952.php), [ORF](https://orf.at/stories/3416422/) |
| Februar | Angriff Israels und der USA auf den Iran am 28.02. | [bpb](https://www.bpb.de/kurz-knapp/hintergrund-aktuell/584234/jahresrueckblick-2026/), [GMX](https://www.gmx.net/magazine/panorama/aus-aller-welt/jahresrueckblick-ereignisse-2026-bewegt-43027326) |
| März | Strandung am 23.03. vor Timmendorfer Strand; tot gefunden am 14.05. vor Anholt | [Wikipedia](https://de.wikipedia.org/wiki/Timmy_(Buckelwal)), [IFAW](https://www.ifaw.org/de/aktuelles/buckelwal-ostsee-2026) |
| April | Entfernungsrekord am 06.04., vier Personen, rund 406.778 km | [NASA](https://www.nasa.gov/news-release/nasas-artemis-ii-crew-eclipses-record-for-farthest-human-spaceflight), [ZDFheute](https://www.zdfheute.de/panorama/artemis-2-mond-raumfahrt-astronauten-nasa-100.html) |
| Mai | Tankrabatt ab Anfang Mai bis Ende Juni | [web.de](https://web.de/magazine/wirtschaft/teures-tanken-preis-e10-kurz-rekordhoch-42643302), [ADAC](https://www.adac.de/news/spritpreise-steigen-durch-krieg-in-nahost/) |
| Juni | 41,8 °C am 27.06. in Möckern-Drewitz, laut ZDF bestätigt | [ZDFheute](https://www.zdfheute.de/wissen/wetter-hitze-temperatur-rekord-deutschland-100.html) |
| Juli | Spanien schlägt Argentinien am 19.07. mit 1:0 n. V.; Deutschland am 29.06. gegen Paraguay raus | [ZDFheute](https://www.zdfheute.de/sport/fussball-wm/fussball-wm-2026-finale-spanien-argentinien-new-jersey-100.html), [ZDFheute](https://www.zdfheute.de/sport/fussball-wm/fussball-wm-2026-deutschland-paraguay-spielbericht-100.html) |
| August | Sonnenfinsternis am 12.08., in Spanien total, in Deutschland rund 85 bis 90 % | [ZDFheute](https://www.zdfheute.de/panorama/sonnenfinsternis-dunkelheit-himmelsspektakel-sonne-mond-erde-100.html), [NASA](https://science.nasa.gov/science-research/heliophysics/nasa-shares-views-of-august-solar-eclipse-from-ground-air-space/) |
| September | AfD 43,8 % am 06.09.; Siegmund am 08.12. zum Ministerpräsidenten gewählt | [Berliner Zeitung](https://www.berliner-zeitung.de/article/10420839), [ORF](https://orf.at/stories/3450440/) |
| Oktober | Medizin-Nobelpreis am 05.10. an Hegemann, Nagel und Deisseroth (USA) | [Ärzteblatt](https://www.aerzteblatt.de/news/optogenetik-nobelpreis-fur-medizin-geht-an-zwei-deutsche-und-einen-us-forscher-510abec5-a600-4857-ab58-590cb6c5c33a) |
| November | Demokraten gewinnen am 03.11. Repräsentantenhaus und Senat | [ZDFheute](https://zdfheute.de/politik/ausland/midterms-usa-wahl-kongress-100.html) |
| Dezember | US-Angriff auf Ziele in Havanna am 28.12. | [Tagesspiegel](https://www.tagesspiegel.de/internationales/nachtlicher-luftschlag-der-us-angriff-auf-kuba-in-bildern-16458430.html), [USNI](https://news.usni.org/2026/12/28/u-s-f-35s-strike-cuban-drone-facilities-in-havana-officials-say) |

Grundlage sind Suchauszüge, die Seiten selbst ließen sich nicht öffnen. Lage in Kuba vor dem Rendern noch einmal prüfen.

## Originalaufnahmen: Rechte

- Verwenden: gemeinfrei (NASA, US-Behörden) und CC BY mit Namensnennung im Bild und in der Beschreibung. Bei CC BY-SA je Bild prüfen, ob die Einbindung passt.
- Nicht verwenden: Fernsehbilder (Tagesschau, ZDF), FIFA-Spielszenen, Agenturfotos, fremde TikToks.
- Je Aufnahme Datei, Urheber, Lizenz und Link in `ORIGINALE.md` festhalten.
