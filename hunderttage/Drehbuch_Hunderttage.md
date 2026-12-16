# Siegmunds 100-Tage-Plan: Was kann er wirklich umsetzen? (Stand 10.12.2026)

- Länge: etwa 85 s (223 Wörter bei Toms natürlichem Tempo, dazu 3 s Outro)
- Politisches Thema: neutral, nur belegte Fakten, keine Bewertung der Inhalte. Das Video erklärt, was eine Landesregierung ohne eigene Mehrheit darf.
- Drehbuch und Szenenplan in Stichpunkten (Wunsch vom 10.12.2026), Sprechertext in ganzen Sätzen

## A Drei Hook-Varianten

1. „Zehn Punkte, hundert Tage, aber nur neununddreißig von dreiundachtzig Stimmen. Kann der erste AfD-Ministerpräsident seinen Plan überhaupt umsetzen?“
2. „Die AfD regiert jetzt ein Bundesland und hat einen Plan für die ersten hundert Tage. Aber was davon darf sie überhaupt allein entscheiden?“
3. „Sachsen-Anhalt will aus dem MDR aussteigen. Den Rundfunkbeitrag zahlen die Leute dort trotzdem noch mindestens zwei Jahre.“

## B Beste Hook

- Variante 1
- Drei konkrete Zahlen in den ersten zwei Sekunden, dazu eine offene Frage
- Neutral: fragt nach den Regeln, nicht nach der Meinung
- Variante 3 kommt als zweiter Haken im Mittelteil (Rundfunkbeitrag betrifft jeden Haushalt)

## C Drehbuch

| Zeit (geschätzt) | Bild | Ton |
|---|---|---|
| 0–6 s | Knete-Landtag im Halbkreis, 83 Sitze, 39 leuchten auf; daneben eine Checkliste mit 10 Kästchen und ein Abreißkalender „100“ | Hook |
| 6–24 s | Kamera fährt an der Checkliste entlang; zu jedem genannten Punkt ploppt ein kleines Knet-Symbol auf (Funkturm, Gitter, Schaufel, Schulbank, Fördertopf, Führerschein, Ministeriumsgebäude, Lupe) | Inhalt des Plans |
| 24–35 s | Ein Ministeriumsgebäude sinkt in die Platte; die Lupe wird zum Ausschusstisch, 21 von 83 Sitzen genügen, Anzeige „¼“ | Was schnell geht |
| 35–52 s | Waage im Landtag: 39 gegen 44; danach ein Geldkoffer mit Schloss „Haushalt 2027“, der Führerschein-Zuschuss bleibt davor liegen | Mehrheit und Haushalt |
| 52–68 s | MDR-Funkturm mit Kalender, der bis „Ende 2028“ blättert; ein Briefkasten mit Beitragsbescheid bleibt unverändert; dann ein Wegweiser „Bundesgesetz“ zu Abschiebung und Arbeitspflicht | Rundfunk und Bund |
| 68–85 s | Totale über alle Stationen, Kalender springt auf „Mitte März“, Fragekarte A/B, 2D-Outro | Schlussfrage |

## D Sprechertext für Tom (ElevenLabs „Tom Magic“, eleven_v4)

```
[curious] Kann der erste AfD-Ministerpräsident seinen Plan überhaupt umsetzen? [short pause] Zehn Punkte, hundert Tage, aber nur neununddreißig von dreiundachtzig Stimmen.
[explaining] Seit dem 8. Dezember regiert Ulrich Siegmund in Sachsen-Anhalt. Seine Partei hat schon im Sommer ein Sofortprogramm für die ersten hundert Tage beschlossen. Darin stehen unter anderem die Kündigung der Rundfunkstaatsverträge, mehr Abschiebehaftplätze, eine Arbeitspflicht für Asylbewerber, eigene Klassen für ihre Kinder, weniger Geld für Demokratieprojekte, ein Führerscheinzuschuss für Azubis, ein Ministerium weniger und ein Untersuchungsausschuss zu Corona.
[warm] Manches geht schnell. Die Streichung eines Ministeriums hat das Kabinett schon auf den Weg gebracht. Und den Corona-Ausschuss kann die AfD-Fraktion allein durchsetzen, denn dafür reicht ein Viertel der Abgeordneten.
[explaining] Für Gesetze und den Haushalt braucht Siegmund aber eine Mehrheit. Stimmen alle anderen Fraktionen dagegen, steht es vierundvierzig zu neununddreißig. Einen Haushalt für 2027 gibt es noch nicht, und solange keiner beschlossen ist, darf das Land vor allem laufende Ausgaben weiterführen. Neue Zuschüsse wie der für den Führerschein müssen warten.
Auch der Kündigung des MDR-Staatsvertrags muss der Landtag zustimmen. Wirksam würde sie frühestens Ende 2028, bis dahin zahlt man den Rundfunkbeitrag ganz normal weiter. Und bei Abschiebungen und der Arbeitspflicht gelten Bundesgesetze, da hat das Land nur begrenzten Spielraum.
[curious] Die hundert Tage enden Mitte März. Was glaubst du: Schafft Siegmund bis dahin mehr als die Hälfte seiner zehn Punkte? Schreib A für ja oder B für nein.
```

Änderungen vom 11.12.2026 (Wunsch des Nutzers):
- Einstieg umgestellt: zuerst die Frage, dann „Zehn Punkte, hundert Tage …“. Ton aus Take 2 umgeschnitten (`voice/voice_v2.wav`), Wortzeiten in `voice/words.json`, alte Zeiten in `voice/words_v1.json`
- Titel 0–3,95 s „Erster AfD-Ministerpräsident“, Tafel bei „Zehn Punkte“, Kalender zählt bei „hundert Tage“, 39 Sitze werden bei „neununddreißig“ blau
- Tafel: „Eigene Klassen für Asylbewerber-Kinder“ statt „Eigene Klassen“
- Kalender flimmerte auf der Grafikkarte: Nahebene der Kamera 1,0, Beschriftungen mit Abstand und Polygon-Offset
- Waage: Münzstapel stehen zwischen den drei Schnüren

### Änderungen vom 11.12.2026 (Fassung 3)

- Einstieg „Kann der erste AfD-Ministerpräsident … dreiundachtzig Stimmen.“ mit ElevenLabs neu gesprochen (Take A, Generation veMOIl35ZJczf2a3l7tH), ab „Seit dem 8. Dezember“ unverändert Take 2 → `voice/voice_v3.wav`
- Tafel, Kalender, blaue Sitze, Titel und Klicks auf die neuen Wortzeiten gelegt (Zehn 4,68 s, hundert 5,64 s, neununddreißig 7,2 s)
- Station Bund: weißes Modellflugzeug fliegt bei „Abschiebungen“ ruhig hinter dem Wegweiser vorbei (76,45–80,1 s), ohne Schatten, leiser Überflug-Sound
- Ende: Modell bleibt in der Schlusseinstellung sichtbar (Sichtweite der Kamera 250 statt 60)

## E Szenenplan (Architekturmodell, gewählt am 10.12.2026, Stil 1 überarbeitet)

- Weißes Architekturmodell aus Gips und Karton auf Birkensperrholz (sichtbare Schichten an der Kante), warmes tiefes Sonnenlicht von links, lange Schatten
- Seite `stiltest.html?s=11` (Landtag), `&v=s` (Station Haushalt), `&v=w` (ganzes Modell); Szene `src/s11.js`
- Farben: Blau nur für die 39 AfD-Sitze, die „39“ in der Überschrift und die 39 Spielsteine; Rot nur für den Stift (roter Faden); sonst Weiß, Birke, Salbeigrün
- Kein Logo „function.“ im Bild (Wunsch vom 10.12.2026), Untertitel und Quellenzeile bleiben
- Keine Figur, die einer echten Person ähnelt; nur weiße Maßstabsfiguren ohne Gesicht
- Vier Stationen in einer Reihe, dazwischen Rasen aus Filz, Bäume, vorne ein heller Weg mit Bodenschildern
- Station 1, Landtag: aufgeschnittenes Gebäude (Pfeiler mit Acrylglas), Halbrund mit 83 Sitzen (39 blau rechts), Präsidium, Rednerpult mit Figur, Regierungsbank, Besuchertribüne
- Punkteplan direkt hinter dem Landtag (Wunsch vom 10.12.2026): Tafel „100-Tage-Programm“ mit den zehn Punkten, roter Stift auf der Leiste (hakt später nur zwei Punkte ab), daneben Kalender „100 Tage“ auf einem Sockel; beide ragen über die Rückwand
- Station 2, Staatskanzlei und Ausschuss: Gebäude mit Säulen, davor acht Ministeriumsblöcke (einer sinkt weich in die Platte), Ausschusstisch mit Lupe
- Station 3, Haushalt: Balkenwaage 39 blaue gegen 44 weiße Spielsteine (neigt sich nach rechts), Koffer mit Schloss „2027“, Führerschein-Karte
- Station 4, Rundfunk und Bund: Funkturm mit Schild „MDR“ (Schriftzug, kein Logo), Kalender „frühestens 2028“, Wegweiser „Bundesgesetz“
- Kamera fährt ruhig von Station zu Station, am Ende Blick über das ganze Modell; Funkturm ganz rechts außen, nichts Hohes vor einem Ziel

## F Higgsfield-Prompts (nur für Referenzbilder, Kosten vorher nennen)

- Nicht nötig, alles in Three.js. Falls doch (je etwa 0,25 Credits):
- Station 1: „Claymation miniature of a semicircular state parliament with 83 small pastel plasticine seats, 39 of them lit softly, on a purple clay board with cream top, small bushes at the corners, soft studio light, dark violet background, tilt-shift, no flags, no logos.“ Bewegung: „Slow dolly from the seats to a clay checklist with ten empty boxes.“
- Station 5: „Plasticine radio tower with a small sign, a clay wall calendar, a clay mailbox with a letter, a wooden signpost, pastel colours on a purple clay board, claymation style.“ Bewegung: „Calendar pages flip from 2026 to 2028, camera glides sideways.“

## G Animations- und Kameraanweisungen

- Ruhige Fahrt mit `fit()` durch die vier Stationen, keine Schnitte, Totale am Ende
- Farben (Wunsch vom 10.12.2026 „mehr mit Farbe“): AfD-Sitze werden gestaffelt blau (39 in etwa 1,1 s), die anderen 44 Sitze von Anfang an in Fraktionsfarben, von der AfD aus nach links CDU (Anthrazit), BSW (Beere), SPD (gedämpftes Ziegelrot, damit der rote Stift heraussticht), Grüne, Linke (Magenta); Sitzordnung vereinfacht
- Legende „Linke 8 · Grüne 8 · SPD 8 · BSW 5 · CDU 15 · AfD 39“ als 2D-Zeile über dem Untertitel (3,3–9,4 s), keine Schrift mehr auf dem Boden des Landtags
- Spielsteine der Waage und Balken beim Corona-Ausschuss ebenfalls in Fraktionsfarben
- Rasen und Bäume in frischerem, hellerem Grün, Besucher und Passanten mit farbiger Kleidung, Haushaltskoffer hellbraun
- Bodenschilder der Stationen blenden am Bildrand weich aus, nie angeschnitten
- Symbole der Checkliste ploppen synchron zu den Wörtern (Wortzeiten aus der Transkription)
- Roter Stift hakt nur zwei Kästchen ab, die übrigen bleiben leer
- Ein Ministeriumsblock schrumpft weg, die Nachbarn rücken zusammen, nichts berührt sich
- Waage pendelt einmal und bleibt bei 44 schwerer stehen
- Jahreskalender klappt als Fallblatt 2026 → 2027 → 2028 über die waagerechte Achse, kein Umschalten mitten in der Drehung
- Sanduhr am Haushaltskoffer, zwei Schilder am Wegweiser „Bundesgesetz“ schwingen kurz aus
- Overlays mit `makeOverlays()`: große Zahlen „39 / 83“, „¼“, „44 : 39“, „Ende 2028“; Quelle „Landtag, dpa, MDR-Staatsvertrag · Modell vereinfacht“
- Ende: Fragekarte „A ja / B nein“, dann `outro()`

## H Übergänge und Sounddesign

- Musik „Radar Focus“, Mix nach `kit/mix.py`, −14 LUFS
- Übergänge leise mit `whoosh.mp3` des Nutzers
- Weiche Klicks beim Aufleuchten der Sitze nur einmal als Gruppe, nicht pro Sitz
- Filzstift-Kratzen bei den zwei Haken
- Plopp beim Ministerium, Spielstein-Klacker und Holzknarzen bei der Waage, Vorhängeschloss am Koffer, Kalenderblättern, Holz-Klopfen am Wegweiser (Liste in `SOUNDS.md`)
- Kein Sound ohne sichtbare Bewegung

## I TikTok-Titel, Beschreibung und Hashtags (Entwurf)

- Titel: „Was kann die AfD in 100 Tagen umsetzen?“
- Beschreibung und alle weiteren Texte in `social/Texte.md`
- Hashtags: #function #sachsenanhalt #landtag #politik #nachrichten #mdr

## Faktencheck

Die Seiten selbst konnte ich aus der Cloud nicht öffnen (Netzwerkeinstellungen). Alle Angaben stammen aus Suchergebnissen und sind mit mehreren Quellen abgeglichen.

| Aussage | Beleg | Anmerkung |
|---|---|---|
| Siegmund am 8.12.2026 gewählt, 44 von 83 Stimmen im zweiten Wahlgang, Kabinett am selben Tag vereidigt | [ZDFheute](https://www.zdfheute.de/politik/deutschland/sachsen-anhalt-afd-regierung-kabinett-100.html), [Berliner Zeitung](https://www.berliner-zeitung.de/article/sachsen-anhalt-ulrich-siegmund-ist-erster-afd-ministerpraesident-deutschlands-10674540), [Volksstimme](https://www.volksstimme.de/sachsen-anhalt/landespolitik/ministerpraesidentenwahl-afd-ulrich-siegmund-minister-4366520) | Acht Minister |
| Sitzverteilung: AfD 39, CDU 15, SPD 8, Grüne 8, Linke 8, BSW 5 (zusammen 83, Mehrheit 42) | [nacionale.com](https://www.nacionale.com/de/articles/siegmund-ministerpraesident-gewaehlt-wie-geht-es-weiter-kabinett-minderheitsregierung), Landeswahlleiterin (bereits im Landtag-Video belegt) | 83 − 39 = 44 |
| Sofortprogramm mit 10 Punkten, beschlossen auf dem Landesparteitag im Juli 2026 | [IWH Policy Notes 2/2026](https://www.iwh-halle.de/fileadmin/user_upload/publications/iwh_policy_notes/iwh-pn_2026-02_de_AfD-Wahlprogramm.pdf), [Tagesspiegel](https://www.tagesspiegel.de/politik/migration-rundfunk-demokratieforderung-afd-prasentiert-100-tage-plan-fur-sachsen-anhalt-15829992.html), [t-online](https://www.t-online.de/nachrichten/deutschland/parteien/id_101338856/wahl-zum-ministerpraesidenten-so-will-siegmund-sachsen-anhalt-umbauen.html) | Eine offizielle Volltext-Liste habe ich nicht gefunden, deshalb „unter anderem“ |
| Inhalte: Rundfunkstaatsverträge kündigen, Abschiebehaftplätze, Arbeitspflicht für Asylbewerber, eigene Klassen für Kinder von Asylbewerbern, Kürzungen bei Demokratieförderung und parteinahen Stiftungen, Führerscheinförderung für Azubis, weniger Ministerien, Corona-Untersuchungsausschuss | [Tagesspiegel](https://www.tagesspiegel.de/politik/migration-rundfunk-demokratieforderung-afd-prasentiert-100-tage-plan-fur-sachsen-anhalt-15829992.html), [web.de (dpa)](https://web.de/magazine/politik/wahlen/landtagswahlen/sachsen-anhalt/wahl-sachsen-anhalt-afd-praesentiert-100-tage-plan-42492704), [Ostdeutsche Zeitung](https://ostdeutsche-zeitung.de/politik/sachsen-anhalt-afd-100-tage-plan-siegmund-landtagswahl-2026-938), [Cicero](https://www.cicero.de/innenpolitik/afd-sachsen-anhalt-100-tage-sofortprogramm-alles-ist-moglich) | Weitere genannte Punkte: Sicherheitsdienste an Problemschulen, Kampagne „#deutschdenken“ statt „#moderndenken“ |
| Führerscheinförderung: 15,8 Mio. € pro Jahr veranschlagt | [IWH](https://www.iwh-halle.de/fileadmin/user_upload/publications/iwh_policy_notes/iwh-pn_2026-02_de_AfD-Wahlprogramm.pdf) | Nur für Beschreibung |
| Streichung eines Ministeriums bereits Gegenstand erster Kabinettsbeschlüsse | [Junge Freiheit](https://jungefreiheit.de/deutschland/zehn-vorhaben-in-100-tagen-was-siegmund-jetzt-umsetzen-will.html), [ZDFheute](https://www.zdfheute.de/politik/deutschland/sachsen-anhalt-afd-regierung-kabinett-100.html) | Deshalb „auf den Weg gebracht“, nicht „abgeschlossen“ |
| Untersuchungsausschuss als Minderheitenrecht (Art. 54 Landesverfassung) | [Landesverfassung](https://www.landtag.sachsen-anhalt.de/fileadmin/Downloads/Rechtsgrundlagen/Gesetze_8.WP/20260601_Landesverfassung_LV1.pdf), [LVerfG LSA 2020](https://verfassungsgericht.sachsen-anhalt.de/fileadmin/Bibliothek/Politik_und_Verwaltung/MJ/MJ/lvg/LVerfG-LSA_20201208_34-19_Urteil.pdf) | Quellen nennen ein Viertel oder ein Fünftel; „ein Viertel reicht“ stimmt in beiden Fällen, 39 Abgeordnete liegen weit darüber |
| Gesetze und Haushalt brauchen eine Mehrheit, andere Fraktionen zusammen 44 Stimmen | [nacionale.com](https://www.nacionale.com/de/articles/siegmund-ministerpraesident-gewaehlt-wie-geht-es-weiter-kabinett-minderheitsregierung), [Stuttgarter Zeitung](https://www.stuttgarter-zeitung.de/politik/afd-in-sachsen-anhalt-was-darf-ulrich-siegmund-ohne-mehrheit-im-landtag-entscheiden-79835367.html) | Bewusst „wenn alle dagegen stimmen“, weil Enthaltungen das Ergebnis ändern können |
| Kein Haushalt 2027, vorläufige Haushaltsführung (Art. 94 LV): nur laufende Ausgaben, keine neuen Vorhaben | [Verfassungsblog](https://verfassungsblog.de/haushalt-sachsen-anhalt/), [Volksstimme (dpa)](https://www.volksstimme.de/panorama/etat-lucke-2027-finanzminister-warnt-vor-harter-zeit-4329851) | |
| MDR-Staatsvertrag: Kündigung zum Jahresende mit zwei Jahren Frist (§ 42), also frühestens Ende 2028; Landtag muss zustimmen; MDR bleibt für Sachsen und Thüringen; Rundfunkbeitrag steht in einem eigenen Staatsvertrag | [Verfassungsblog](https://verfassungsblog.de/spater-sendeschluss/), [ZDFheute](https://www.zdfheute.de/politik/deutschland/medien-staatsvertrag-rechtliche-vorgaben-sachsen-anhalt-mdr-100.html), [LTO](https://www.lto.de/recht/hintergruende/h/machtuebernahme-afd-sachsen-anhalt-rundfunk-kuerzungen), [Berliner Kurier](https://www.berliner-kurier.de/article/gez-was-kuendigung-rundfunkvertrag-sachsen-anhalt-bedeutet-10682496) | Der Verfassungsblog bezweifelt, dass eine Kündigung noch 2026 gelingt; dann wäre es Ende 2029 |
| Abschiebungen und Arbeitspflicht nach Bundesrecht (Aufenthaltsgesetz, Asylbewerberleistungsgesetz) | [oe24 mit Einschätzung des Max-Planck-Instituts](https://www.oe24.at/a/radikal-programm-das-hat-siegmund-jetzt-vor-900140114), [Cicero](https://www.cicero.de/innenpolitik/afd-sachsen-anhalt-100-tage-sofortprogramm-alles-ist-moglich) | Daher „begrenzter Spielraum“, nicht „unmöglich“ |
| 100 Tage ab 8.12.2026 enden am 18.03.2027 | eigene Rechnung | Im Video „Mitte März“ |
