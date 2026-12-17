# Sachsen-Anhalt will die Rundfunkverträge kündigen (65,0 s) – Drehbuch, Stand 17.12.2026

Wunsch des Nutzers am 16.12.2026: ein Video über die Nachricht des Tages. Der Landtag von Sachsen-Anhalt hat mit den Stimmen von AfD und BSW dafür gestimmt, die Rundfunkstaatsverträge zu kündigen. Das Video bleibt neutral: Es zeigt, was beschlossen wurde, wer wie gestimmt hat, was das für den Rundfunkbeitrag heißt und was noch offen ist. Die Meinung kommt von den Zuschauern.

Der Nutzer sprach von der „Kündigung des Rundfunkbeitrags“. Beschlossen wurde etwas anderes: Der Landtag fordert die Regierung auf, die Verträge zu kündigen. Der Beitrag selbst bleibt vorerst. Genau diese Frage stellt der Einstieg („Was heißt das für deine 18,36 Euro?“).

**Entscheidungen des Nutzers (16.12.2026):** Hook 3, der Rest des Skripts passt. Als Look zuerst „andere Idee als Plenarsaal“; die drei Stiltests dazu (Stecker, Wohnzimmer, schwarzer Look) lehnte er alle ab („sieht alles beschissen aus“) und entschied: **Plenarsaal.** Gebaut ist das Video deshalb im hellen Architekturmodell des Plenarsaals aus „Feueralarm beim Amtseid“ (`landtag/`, 83 Plätze). Die drei abgelehnten Ideen nicht noch einmal anbieten.

**Neuer Einstieg (17.12.2026):** Der Nutzer wollte eine virale Anfangsanimation („nimm das, was am viralsten sein wird“) und hat neue Stimmen ohne Rückfrage zu den Kosten freigegeben. Der Einstieg ist deshalb neu gesprochen (Hook-Variante 4 unten), die Bewegungen sitzen auf den Wörtern, und die Kamera fährt nah an Stempel und Mappen. Ab „Der Landtag fordert …“ läuft Take 1 unverändert, nur 2,475 s früher.

**Stand:** Bild fertig (`saal.html`, `src/saal.js`), Stimme neu zusammengesetzt, Ton gemischt, geprüft. Der Nutzer hat ausdrücklich gebeten, dass Claude das Video selbst in der Cloud fertig rendert (17.12.2026).

## A – Drei Hook-Varianten

1. „Fällt in Sachsen-Anhalt bald der Rundfunkbeitrag weg? Der Landtag hat jetzt den ersten Schritt gemacht.“
2. „Dreiundvierzig zu neununddreißig: Sachsen-Anhalt will raus aus den Verträgen für ARD, ZDF und MDR.“
3. „AfD und BSW haben gemeinsam dafür gestimmt, die Rundfunkverträge zu kündigen. Was heißt das für deine achtzehn Euro sechsunddreißig?“ (vom Nutzer zuerst gewählt)
4. „Sachsen-Anhalt will die Verträge für ARD und ZDF kündigen. Was heißt das für deine achtzehn Euro sechsunddreißig?“ **(neuer Einstieg seit 17.12.2026, Vorschlag des Hook-Agenten)**

## B – Beste Hook

- Seit 17.12.2026 Hook 4: Thema und bekannte Namen (Sachsen-Anhalt, ARD, ZDF) in den ersten 3 s statt erst nach 5 s
- Jedes Wort hat eine Bewegung: Lichtwelle bei „Verträge“, Mappe ARD und Mappe ZDF leuchten auf ihrem Wort, bei „kündigen“ holt der Stempel aus und schlägt herunter, die Mappen blitzen
- AfD und BSW stehen weiter im Titel, die Unterzeile fragt „und deine 18,36 €?“
- Vorher Hook 3, vom Nutzer gewählt (AfD und BSW im ersten Satz)
- Zweiter Satz holt jeden ab: der eigene Beitrag von 18,36 €
- Erstes Bild sofort lesbar: Stempel „GEKÜNDIGT“ fällt auf sieben Vertragsmappen und stoppt knapp darüber
- Meine erste Empfehlung war Hook 1 (reine Frage nach dem Beitrag)

## C – Drehbuch

Zeiten = Stimm-Zeiten der fertigen Stimme (`voice/words.json`; im Video beginnt die Stimme bei 0,15 s). Vier Kamerafahrten, sonst lange ruhige Einstellungen.

| Zeit | Bild | Ton und Text |
|---|---|---|
| 0–7,2 s | Mappentisch im Saal, Kamera fährt in 4,5 s nah an Stempel und Mappen (Medien, Beitrag, Finanzierung, ARD, ZDF, Deutschlandradio, MDR). Stempel „GEKÜNDIGT“ fällt im ersten Bild und stoppt nach 0,5 s knapp darüber. „Verträge“: Lichtwelle über alle sieben Mappen. „ARD“ und „ZDF“: die beiden Mappen leuchten auf ihrem Wort. „kündigen“: Stempel holt aus, schlägt herunter und stoppt wieder knapp über den Mappen, die Mappen blitzen weiß, dann schwebt er zurück. „achtzehn Euro“: Mappe „Beitrag“ leuchtet, große Zahl „18,36 €“. Titel „AfD und BSW: Rundfunkverträge kündigen“, Unterzeile „Landtag Sachsen-Anhalt · und deine 18,36 €?“. Landesflagge, roter gestrichelter Umriss, Wandkalender „16. Dezember 2026“ | „Sachsen-Anhalt will die Verträge für ARD und ZDF kündigen. Was heißt das für deine achtzehn Euro sechsunddreißig?“ |
| 7,2–17,8 s | Fahrt auf den ganzen Saal. 43 Plätze werden gold (links), 39 dunkelblau (rechts), einer bleibt grau. Anzeigetafel zählt „JA 43 · NEIN 39“, Balken mit 83 Strichen. Große Zahlen „43 : 39“ (82 von 83 Abgeordneten anwesend), „7 Verträge“ (Mappen und Namen leuchten der Reihe nach), „31.12.2029“ (Kalender blättert um) | „Der Landtag fordert die Landesregierung mit dreiundvierzig zu neununddreißig Stimmen auf, alle sieben Rundfunkstaatsverträge zu kündigen, und zwar zum Ende des Jahres zweitausendneunundzwanzig.“ |
| 17,8–29,2 s | Kamera rückt etwas näher. Ja-Seite leuchtet: Titel „AfD – Partei von Ministerpräsident Ulrich Siegmund, Ziel: Rundfunkbeitrag abschaffen“, dann „BSW – Kündigung als Hebel für Reformen“. Danach leuchtet die Nein-Seite: „CDU, SPD, Grüne, Linke – 39 Nein-Stimmen für Reformen statt Kündigung“ | „Die AfD von Ministerpräsident Ulrich Siegmund will den Rundfunkbeitrag abschaffen, das BSW sieht die Kündigung als Hebel für Reformen. CDU, SPD, Grüne und Linke stimmten dagegen.“ |
| 29,2–41,4 s | Fahrt zurück zum Mappentisch. Stempel sinkt fast bis auf die Mappen und hebt wieder ab. Titel „Noch nichts gekündigt“ mit zwei Zeilen (Landesregierung, umstritten). Messingwaage neben den Mappen schwankt. Dann Titel „MDR – hält den Beschluss für falsch, rechtliche Schritte für den Ernstfall angekündigt“, die Mappe „MDR“ leuchtet | „Gekündigt ist damit aber noch nichts. Das muss die Regierung erst tun, und ob dieser Beschluss dafür ausreicht, ist rechtlich umstritten. Der MDR hält ihn für falsch und kündigt für den Ernstfall rechtliche Schritte an.“ |
| 41,4–56,5 s | Fahrt auf den ganzen Saal im oberen Bildteil, darunter Datentafeln. Titel „Und dein Beitrag?“, große Zahl „18,36 €“ (aktueller Beitrag). Zeitleiste „weiterzahlen 2027 · 2028 · 2029“ mit Monatsstrichen füllt sich, dahinter ein grauer gestrichelter Abschnitt „offen · ab 2030“, der rot wird, mit Fragezeichen. Dann drei Kacheln mit Sendemast, alle „MDR-Sendegebiet“; Sachsen und Thüringen wechseln mit der Stimme auf „MDR sendet weiter“, Sachsen-Anhalt bekommt einen roten Umriss („Auftrag fiele weg“) | „Und dein Beitrag? Die achtzehn Euro sechsunddreißig im Monat musst du erst einmal weiterzahlen. Ob die Pflicht nach zweitausendneunundzwanzig wirklich endet, ist offen. Der MDR würde für Sachsen und Thüringen weitersenden, nur sein Auftrag für Sachsen-Anhalt fiele weg.“ |
| 56,5–61,8 s | Titel „Deine Meinung?“, zwei Kacheln „Richtiger Schritt“ und „Fehler“, die nacheinander einen Rahmen bekommen, „Stand: 16.12.2026“ | „Was meinst du: ein richtiger Schritt oder ein Fehler? Schreib es in die Kommentare.“ |
| 61,8–64,8 s | Schlichte Outro: Bild dunkelt ab, der Saal bleibt sichtbar, „function“ blendet Buchstabe für Buchstabe ein, der rote Punkt ploppt auf | Musik klingt aus |

## D – Sprechertext für Tom (Tom Magic, eleven_v4, natürliches Tempo)

Aufgenommen am 16.12.2026 in zwei Takes (Flow „function. Rundfunkverträge Stimme“, `Qr2diEk7cgTcHoJWEPPi`), zusammen rund 1.180 ElevenLabs-Credits. Take 1 dauert 63,8 s, Take 2 63,4 s. Verwendet wird Take 1 (`voice/voice.mp3`, Wortzeiten in `voice/words.json`, Transkript stimmt Wort für Wort mit dem Text überein). Der Nutzer hat noch keinen Take gewählt; beide liegen in `voice/`.

**Neuer Einstieg (17.12.2026):** Der erste Absatz ist neu gesprochen (Flow `nAvJGAT5bznXAdNgNUug`, zwei Takes, je 162 Credits). Verwendet wird `voice/hook_take2.mp3` (Sprache ab 0,16 s), danach Take 1 ab „Der Landtag“ (Schnitt bei 7,225 s neu = 9,70 s alt). `voice/voice.mp3` ist die zusammengesetzte Stimme (61,3 s), `voice/words.json` die passenden Wortzeiten, die alten Wortzeiten von Take 1 liegen in `voice/words_take1.json`.

```
[curious] Sachsen-Anhalt will die Verträge für ARD und ZDF kündigen. [short pause] Was heißt das für deine achtzehn Euro sechsunddreißig?

[explaining] Der Landtag fordert die Landesregierung mit dreiundvierzig zu neununddreißig Stimmen auf, alle sieben Rundfunkstaatsverträge zu kündigen, und zwar zum Ende des Jahres zweitausendneunundzwanzig.

[explaining] Die AfD von Ministerpräsident Ulrich Siegmund will den Rundfunkbeitrag abschaffen, das BSW sieht die Kündigung als Hebel für Reformen. CDU, SPD, Grüne und Linke stimmten dagegen.

[explaining] Gekündigt ist damit aber noch nichts. Das muss die Regierung erst tun, und ob dieser Beschluss dafür ausreicht, ist rechtlich umstritten. Der MDR hält ihn für falsch und kündigt für den Ernstfall rechtliche Schritte an.

[warm] Und dein Beitrag? Die achtzehn Euro sechsunddreißig im Monat musst du erst einmal weiterzahlen. Ob die Pflicht nach zweitausendneunundzwanzig wirklich endet, ist offen. Der MDR würde für Sachsen und Thüringen weitersenden, nur sein Auftrag für Sachsen-Anhalt fiele weg.

[curious] Was meinst du: ein richtiger Schritt oder ein Fehler? Schreib es in die Kommentare.
```

Der Text sagt bewusst „dieser Beschluss“ statt „der heutige Beschluss“, damit das Video auch am 17.12. oder später noch stimmt. Das Datum steht im Bild.

## E – Szenenplan

- **1 Hook (0–7,2 s):** Fahrt nah an Stempel und Mappen, Lichtwelle, ARD und ZDF leuchten, Stempelschlag, „18,36 €“
- **2 Abstimmung (7,2–17,8 s):** ganzer Saal, 43 gold gegen 39 blau, „7 Verträge“, „31.12.2029“
- **3 Wer wie stimmte (17,8–29,2 s):** etwas näher, Ja-Seite leuchtet (AfD, BSW), dann Nein-Seite
- **4 Noch nichts gekündigt (29,2–41,4 s):** Mappentisch nah, Stempel sinkt und hebt ab, Waage, MDR
- **5 Dein Beitrag (41,4–56,5 s):** Saal oben, Zeitleiste bis 2029, drei Länder-Kacheln
- **6 Frage (56,5–61,8 s):** zwei Kacheln „Richtiger Schritt“ und „Fehler“
- **7 Outro (61,8–64,8 s):** schlichtes Logo

## F – Higgsfield-Prompts (nicht nötig, alles wird in Three.js gebaut)

Falls doch ein Referenzbild gewünscht ist (Kosten vorher nennen, aktuell sind noch 7 Credits da):

- **Szene 2, Startbild:** „Isometric cutaway architectural model of a German state parliament plenary hall, light pastel colors, 83 seats in a semicircle, 43 seats glowing warm gold and 39 seats dark navy, seven closed document folders in a row on the government bench, soft studio light, vertical 9:16“
- **Szene 2, Bewegung:** „slow camera rise from the front bench to a full view of the semicircle while the seats light up one after another in gold and navy“
- **Szene 5, Startbild:** „Minimal tabletop model of three German federal states as raised pastel plates with a small broadcasting tower in the middle, one plate marked with a glowing red dashed outline, soft studio light, vertical 9:16“
- **Szene 5, Bewegung:** „slow orbit around the three plates while the red dashed outline draws itself around one plate and the other two stay bright“

## G – Animations- und Kameraanweisungen

- Ein Modell, keine Schnitte, vier ruhige Fahrten: Tisch → Saal (7,2–9,2 s), Saal näher (17,8–19,6 s), Saal → Tisch (29,2–30,8 s), Tisch → Saal mit Datentafeln (41,4–43,2 s)
- Einheiten: 1 Platz = 1 Abgeordneter, 1 Mappe = 1 Staatsvertrag, 1 Strich im Balken = 1 Sitz
- Farben: Gold = Ja (links im Saal, links im Balken, links auf der Tafel), Dunkelblau = Nein (rechts), ein Platz grau dazwischen. Parteien nur als Schrift, keine Logos, Plätze nicht einzelnen Fraktionen zugeordnet
- Roter Faden: Stempel „GEKÜNDIGT“ (rote Schrift, rote Gummiplatte), der nie landet, dazu rote gestrichelte Umrisse für alles Offene (Mappen, „ab 2030“, Sachsen-Anhalt)
- Stempel: fällt in 0,5 s, schwebt mit leichtem Auf und Ab, holt bei „kündigen“ (3,0–3,4 s) aus und schlägt herunter (3,4–3,54 s), ohne Neigung und wieder nur bis knapp über die Mappen, schwebt ab 3,95 s zurück, sinkt bei „Gekündigt ist damit aber noch nichts“ ohne Neigung tiefer und hebt wieder ab. Kleinster Abstand 10 cm im Modell (`window.CHECK()`), damit auch aus dem Kamerawinkel ein Spalt zu sehen ist
- Mappen bleiben stehen und leuchten auf (ein Hüpfen würde sie durch den gestrichelten Umriss schieben)
- Kalender blättert bei „2029“ von „16. Dezember 2026“ auf „31. Dezember 2029“, das alte Blatt verschwindet
- In den Nahaufnahmen blendet ein stärkerer Verlauf die vorderen Sitzreihen aus, damit der Untertitel frei steht
- Titel oben links, große Zahl ersetzt den Titel, Untertitel einzeilig. Wo der Titel denselben Satz zeigt („Und dein Beitrag?“), entfällt der Untertitel
- Keine echten Personen, „Siegmund“ nur als Name im Text
- Prüfung am 16.12.2026: alle 0,3 s durchgesehen (225 Bilder), danach neun Prüf-Agenten (Viralität, Design, Fakten, Endkontrolle, Farbe, Ton, Symmetrie, Flackern, Kollision), Befunde eingebaut und erneut alle 0,3 s durchgesehen; Abstandsprüfung bestanden (Stempel mindestens 0,10 über den Mappen), Zählung 43 Ja, 39 Nein, 1 neutral

## H – Übergänge und Sounddesign

- Musik: „Fragment“ wie bei Israel und Dexit, leise unter der Stimme, −14 LUFS (`audio_rundfunk.py`, Liste in `SOUNDS.md`)
- Whoosh: Stempel fällt (0,3 s), Stempelschlag bei „kündigen“ (3,4 s), drei große Fahrten (8,2 s, 30,0 s, 42,3 s); die kurze Fahrt bei 17,8 s bleibt still
- Klicks: Mappe „Beitrag“ (5,5 s), Ja-Welle (9,5 s), Nein-Welle (10,5 s), „offen · ab 2030“ (47,0 s), Umriss um Sachsen-Anhalt (54,7 s), zwei Frage-Kacheln
- Pops: Zeitleiste (43,4 s), Länder-Kacheln (51,1 s), Frage-Kacheln (56,7 s), Outro
- Kein Stempel-Geräusch, weil der Stempel nie landet
- Kein Sound ohne sichtbare Bewegung
- Pegel: −14 LUFS, True Peak −1,5 dBTP (Limiter mit Überabtastung)

## I – TikTok-Titel, Beschreibung und Hashtags

```
AfD und BSW stimmen für die Kündigung der Rundfunkverträge. Was heißt das für deinen Rundfunkbeitrag von 18,36 €?
```

```
Der Landtag von Sachsen-Anhalt hat am 16.12.2026 mit 43 zu 39 Stimmen die Landesregierung aufgefordert, alle sieben Rundfunkstaatsverträge zum Ende des Jahres 2029 zu kündigen. Dafür waren AfD und BSW. Gekündigt ist damit noch nichts, und die 18,36 Euro im Monat musst du vorerst weiterzahlen. Ob der Beschluss rechtlich ausreicht, ist umstritten. Ein richtiger Schritt oder ein Fehler? 👇

Quellen: ZDFheute, Tagesspiegel, dpa, Euronews, DWDL, teltarif
Stand: 16.12.2026 · Modell vereinfacht

#function #rundfunkbeitrag #gez #sachsenanhalt #landtag #afd #bsw #mdr #ard #zdf
```

Die Texte für Instagram, YouTube und den angepinnten Kommentar stehen in `rundfunk_kuendigung/social/Texte.md`.

## Faktencheck (Stand 16.12.2026, Nachmittag)

**Wichtig zur Recherche:** Die Artikel selbst ließen sich aus dieser Sitzung nicht öffnen (das Netz der Sitzung lässt die Nachrichtenseiten nicht zu). Die Fakten stammen aus den Zusammenfassungen der Websuche zu diesen Seiten und wurden über mehrere Medien abgeglichen. Die Stimme ist inzwischen aufgenommen; die beiden unten markierten Punkte sind weiterhin nur abgeleitet und sollten vor dem Hochladen noch einmal an einem Originalartikel geprüft werden.

| Aussage im Video | Beleg | Sicherheit |
|---|---|---|
| Abstimmung am Mittwoch, 16.12.2026, Ergebnis 43 zu 39 | [Euronews](https://de.euronews.com/2026/12/16/sachsen-anhalt-leitet-kundigung-rundfunkstaatsvertrage-ein), [Salzburger Nachrichten](https://www.sn.at/politik/weltpolitik/votum-fuer-kuendigung-von-rundfunkvertraegen-in-sachsen-anhalt-art-689723), [onvista (Reuters)](https://www.onvista.de/news/2026/12-16-landtag-in-sachsen-anhalt-votiert-fuer-kuendigung-von-rundfunkvertraegen-0-20-26593315) | hoch, drei Medien |
| Dafür stimmten AfD und BSW | [Tagesspiegel](https://www.tagesspiegel.de/politik/mit-stimmen-von-afd-und-bsw-sachsen-anhalts-landtag-billigt-kundigung-von-rundfunkstaatsvertragen-16418698.html), [ZDFheute](https://www.zdfheute.de/politik/deutschland/sachsen-anhalt-landtag-afd-abstimmung-medien-staatsvertraege-100.html) | hoch |
| CDU, SPD, Grüne und Linke stimmten dagegen | **abgeleitet:** Die vier Fraktionen haben zusammen genau 39 Sitze (15 + 8 + 8 + 8), so viele Nein-Stimmen gab es. Vor der Abstimmung warben CDU, Grüne und Linke für Reformen statt einer Kündigung ([Stuttgarter Zeitung](https://www.stuttgarter-zeitung.de/politik/landtag-in-magdeburg-bsw-will-kuendigung-der-medienstaatsvertraege-zustimmen-79856678.html)). | **abgeleitet, vor dem Hochladen prüfen** |
| Sitze im Landtag: 83, davon AfD 39, CDU 15, SPD 8, Grüne 8, Linke 8, BSW 5 | [amtliches Ergebnis](https://wahlergebnisse.sachsen-anhalt.de/wahlen/lt26/sitze.html), [wahlrecht.de](https://www.wahlrecht.de/news/2026/landtagswahl-sachsen-anhalt-2026.html) | hoch |
| Der Landtag fordert die Regierung auf, alle sieben Verträge zum 31.12.2029 zu kündigen und mit den anderen Ländern über eine Neugestaltung zu verhandeln | [ZDFheute](https://www.zdfheute.de/politik/deutschland/sachsen-anhalt-landtag-afd-abstimmung-medien-staatsvertraege-100.html), [DWDL](https://www.dwdl.de/nachrichten/108996/mdrintendant_warnt_vor_axt_an_grundpfeiler_der_demokratie) | hoch |
| Gekündigt ist noch nichts, die Kündigung spricht die Landesregierung aus | [Euronews](https://de.euronews.com/2026/12/16/sachsen-anhalt-leitet-kundigung-rundfunkstaatsvertrage-ein), [DWDL](https://www.dwdl.de/nachrichten/108996/mdrintendant_warnt_vor_axt_an_grundpfeiler_der_demokratie) | hoch |
| Ob der Beschluss als Zustimmung des Landtags ausreicht, ist rechtlich umstritten | [onvista (Reuters)](https://www.onvista.de/news/2026/12-16-landtag-in-sachsen-anhalt-votiert-fuer-kuendigung-von-rundfunkvertraegen-0-20-26593315). Nach Darstellung des MDR müsste der Ministerpräsident den Landtag mit vier Wochen Frist eigens um Zustimmung bitten ([DWDL](https://www.dwdl.de/nachrichten/108996/mdrintendant_warnt_vor_axt_an_grundpfeiler_der_demokratie)). | mittel bis hoch |
| AfD will den Rundfunkbeitrag abschaffen | Siegmund spricht vom „Zwangsbeitrag“, von dem die Menschen befreit werden müssten ([Salzburger Nachrichten](https://www.sn.at/politik/weltpolitik/votum-fuer-kuendigung-von-rundfunkvertraegen-in-sachsen-anhalt-art-689723)) | hoch |
| BSW sieht die Kündigung als Hebel für Reformen | Fraktionschef Thomas Schulze: nötig, „um längst überfällige Reformen anzugehen“, Kosten „nicht mehr angemessen“, eine Zerschlagung schließt er aus ([t-online](https://www.t-online.de/nachrichten/deutschland/innenpolitik/id_101565184/sachsen-anhalt-bsw-stuetzt-kuendigung-des-rundfunkstaatsvertrags-durch-afd.html), [ZDFheute](https://www.zdfheute.de/politik/deutschland/bsw-afd-kuendigung-medienstaatsvertraege-sachsen-anhalt-100.html)) | hoch |
| MDR hält den Beschluss für falsch und kündigt für den Fall einer Kündigung rechtliche Schritte an | Intendant Ralf Ludwig ([DWDL](https://www.dwdl.de/nachrichten/108996/mdrintendant_warnt_vor_axt_an_grundpfeiler_der_demokratie), [HalleLife](https://www.hallelife.de/nachrichten/aktuelles/mdr-reagiert-auf-landtagsbeschluss-werden-die-unabhaengigkeit-verteidigen/)) | hoch |
| Rundfunkbeitrag 18,36 € im Monat | [finanz.de](https://www.finanz.de/ratgeber/rundfunkbeitrag/), [ms-aktuell](https://ms-aktuell.de/welt/rundfunkbeitrag-2027-kef-28-09-2026/) (seit August 2021 unverändert) | hoch |
| Beitrag muss vorerst weitergezahlt werden, ob die Pflicht danach endet, ist umstritten | [teltarif](https://www.teltarif.de/fernsehen-radio-entscheidung-landtag-sachsen-anhalt/news/108408.html), [Jüdische Allgemeine (dpa)](https://www.juedische-allgemeine.de/politik/was-passiert-wenn-die-afd-rundfunkvertraege-kuendigt/), [Correctiv](https://correctiv.org/faktencheck/2026/11/30/rundfunkbeitrag-in-sachsen-anhalt-was-die-stellungnahme-von-bsw-und-afd-bedeutet/) | hoch |
| MDR würde für Sachsen und Thüringen weitersenden, der Auftrag für Sachsen-Anhalt fiele weg | [teltarif](https://www.teltarif.de/fernsehen-radio-entscheidung-landtag-sachsen-anhalt/news/108408.html), [Jüdische Allgemeine (dpa)](https://www.juedische-allgemeine.de/politik/was-passiert-wenn-die-afd-rundfunkvertraege-kuendigt/) | hoch |

**Nicht im Video, aber wichtig für Beschreibung und Kommentare:**
- Der frühere Ministerpräsident Sven Schulze (CDU) hält eine Kündigung aller Verträge zu Ende 2029 für rechtlich unmöglich, weil einige erst zum Ende des Jahres 2030 kündbar seien ([onvista](https://www.onvista.de/news/2026/12-16-landtag-in-sachsen-anhalt-votiert-fuer-kuendigung-von-rundfunkvertraegen-0-20-26593315)). Das stützt den Satz „Ob die Pflicht nach 2029 wirklich endet, ist offen“. Der Sprechertext nennt das Datum deshalb nur als Ziel („und zwar zum Ende des Jahres 2029“), im Bild steht „Ziel des Antrags: Kündigung zum Jahresende“.
- Kulturstaatsminister Wolfram Weimer nannte den Schritt unverantwortlich, sieht aber Reformbedarf ([onvista](https://www.onvista.de/news/2026/12-16-landtag-in-sachsen-anhalt-votiert-fuer-kuendigung-von-rundfunkvertraegen-0-20-26593315)).
- Siegmund will die Kündigung noch 2026 aussprechen ([Euronews](https://de.euronews.com/2026/12/16/sachsen-anhalt-leitet-kundigung-rundfunkstaatsvertrage-ein)).
- Ein gleicher Antrag der AfD scheiterte am 17.12.2025 im Landtag ([news.de](https://www.news.de/politik/859376653/abstimmung-landtag-von-sachsen-anhalt-beschlossen-ergebnis-rundfunkstaatsvertraege-reform-vom-17-12-2025/1/)).
- AfD und BSW haben zusammen 44 Sitze, es gab 43 Ja-Stimmen. Anwesend waren 82 von 83 Abgeordneten, Enthaltungen nennt keine Quelle; die fehlende Stimme lag laut Berliner Zeitung beim BSW, wer es war, ist offen. Der Sprechertext sagt dazu nichts, im Bild bleibt ein Platz zwischen den beiden Seiten neutral grau. Die Plätze sind nicht einzelnen Fraktionen zugeordnet („Sitzordnung nicht original“ in der Quellenzeile).
