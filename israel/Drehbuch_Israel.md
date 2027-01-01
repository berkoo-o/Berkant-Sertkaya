# Israels neuer Ministerpräsident: Gadi Eisenkot regiert ohne eigene Mehrheit (Stand 11.12.2026)

Arbeitstitel: „Israels neuer Regierungschef hat keine Mehrheit“. Länge etwa 88 Sekunden (rund 205 Wörter bei Toms natürlichem Tempo, dazu 3 Sekunden Outro). Politisches Thema, deshalb neutral: nur belegte Zahlen und Aussagen, keine Bewertung von Parteien oder Personen, keine Figuren, die echten Menschen ähneln, keine Parteilogos, keine Nationalflaggen als Wertung.

## A Drei Hook-Varianten

1. „Israel hat einen neuen Ministerpräsidenten, und er hat nicht einmal eine eigene Mehrheit.“
2. „Mehr als neunzehn Jahre hat Benjamin Netanjahu Israel regiert. Jetzt hat ihn ein früherer Armeechef abgelöst.“
3. „Hundertzwanzig Sitze hat Israels Parlament, einundsechzig braucht man für eine Mehrheit. Der neue Regierungschef hat vierundfünfzig und regiert trotzdem.“

## B Beste Hook

- Variante 1: Thema gleich im ersten Wort („Israel“, wie beim Ordnungsruf gewünscht), dann der Widerspruch „ohne eigene Mehrheit“ → Neugier, wie das geht.
- Netanjahu-Rekord aus Variante 2 kommt nach 15 s als zweiter Haken, die Sitzrechnung aus Variante 3 ist der Hauptteil.
- Kein „diese Woche“, damit das Video auch in ein paar Tagen noch stimmt.

## C Drehbuch

| Zeit | Bild | Ton |
|---|---|---|
| 0–4 s | Ganzes Knesset-Modell, Titel „Israel: neuer Ministerpräsident“, 120 Sitze im Saal, rote Linie bei 61 | Hook |
| 4–15 s | Station Armee: Helm und Schild „Generalstabschef 2015–2019“, kleine Kerze, drei Schilder „Rabin, Barak, Eisenkot“ | Wer er ist |
| 15–27 s | Knesset-Saal: Abstimmungstafel zählt „58 : 50“; daneben Zeitleiste Netanjahu mit drei Abschnitten, Summe „19+ Jahre“ | Wahl, Ende der Ära Netanjahu |
| 27–45 s | Saal von oben: 54 Sitze in fünf Koalitionsfarben, rote Linie bei 61 bleibt unerreicht, 8 Sitze Ra'am leuchten als „Ja“, 11 grau „Enthaltung“ | Sitzrechnung |
| 45–62 s | Station Deal: Gesetzesblatt „Wehrdienst-Ausnahme“ mit Stempel, Zähler „+10.000 Soldaten in 2 Jahren?“ | UTJ-Deal, Kritik, Eisenkots Antwort |
| 62–76 s | Station Versprechen: Akte „Untersuchung 7. Oktober“, Karte mit Iran; Regierungstisch wackelt | Vorhaben, Netanjahu will stürzen |
| 76–85 s | Ganzes Modell, Frage-Karte „Was ist eure Meinung?“, schlichte 2D-Outro | Schlussfrage |

## D Sprechertext für Tom (ElevenLabs „Tom Magic“, eleven_v4)

Alle Zahlen werden ausgesprochen. „Raam“ steht ohne Apostroph im Text, damit Tom den Namen sauber spricht.

```
[calm] Israel hat einen neuen Ministerpräsidenten, [short pause] und er hat nicht einmal eine eigene Mehrheit.
[explaining] Er heißt Gadi Eisenkot und war von zweitausendfünfzehn bis zweitausendneunzehn Chef der israelischen Armee. Im Gazakrieg hat er seinen Sohn verloren. Nach Jitzchak Rabin und Ehud Barak ist er der dritte frühere Armeechef an der Spitze des Landes.
Am zehnten Dezember hat ihn das Parlament, die Knesset, mit achtundfünfzig zu fünfzig Stimmen gewählt. Damit endet die Ära Netanjahu, der Israel insgesamt mehr als neunzehn Jahre regiert hat, länger als jeder andere.
[curious] Aber wie geht das ohne Mehrheit? [explaining] Für eine Mehrheit braucht man einundsechzig von hundertzwanzig Sitzen. Eisenkots Koalition aus fünf Parteien hat nur vierundfünfzig. Geschafft hat er es, weil die arabische Partei Raam mit Ja gestimmt hat, obwohl sie nicht mitregiert, und weil sich elf Abgeordnete enthalten haben.
Dazu kommt ein umstrittener Deal: Die ultraorthodoxe Partei Vereinigtes Tora-Judentum bekommt Ausnahmen vom Wehrdienst für Religionsstudenten. Genau so ein Gesetz hatte Eisenkot früher scharf kritisiert. Er sagt, so kämen trotzdem rund zehntausend ultraorthodoxe Soldaten in zwei Jahren dazu.
Versprochen hat er eine staatliche Untersuchung zum siebten Oktober und einen harten Kurs gegen den Iran. Netanjahu will die Regierung möglichst schnell stürzen.
[curious] Was ist eure Meinung? Kann eine Regierung ohne eigene Mehrheit lange halten? Schreibt es in die Kommentare.
```

## E Szenenplan (gewählt: Architekturmodell Stil 1, Kontrast dunkel, Himmel „Blaue Stunde“; Umsetzung `video.html`, `src/video.js`, Modell `src/knesset.js`)

- **Leitbild:** hochwertige 3D-Visualisierung, große minimalistische Datenvisualisierungen, schnelles journalistisches Storytelling.
- **Wunsch vom 11.12.2026 (zweite Runde):** wenige, lange Einstellungen, keine Fahrt über die Sitzreihen, keine Zooms bei Zahlen, Himmel „Blaue Stunde“, Musik im Nachrichten-Stil mit Geräuschen.
- **Wunsch vom 11.12.2026 (dritte Runde):** Redner an den drei Pult-Stellen als detaillierte, mit Higgsfield animierte Figur, die Eisenkot ähnelt; Rednerpult mit mehr Details; bei 53–60 s keine Sitze; kein Kippeln des Tisches; andere Musik, nicht im Nachrichten-Stil.
- **Wunsch vom 12.12.2026 (vierte Runde):** statt des Higgsfield-Clips wieder die 3D-Ansicht des Premierministers am Pult; bei 51–60 s die Perspektive mit der Menora und dem Parlament im Hintergrund.
- **Modell:** Knesset als Architekturmodell in Sand und Navy, Glasfassade mit warm beleuchteten Fenstern, Laternen, Pfeiler, Kiesdach, offener Plenarsaal mit 120 Sitzen, Vorplatz mit Wasserbecken, Menora, Bäumen, Straße mit Autos und Bus; warmes Saallicht von der Präsidiumsseite.
- **Roter Faden:** rote Linie und Fähnchen bei 61 Sitzen, sonst kein kräftiges Rot.
- **Acht Einstellungen (sieben harte Schnitte):**

| Stimme (s) | Einstellung | Bildinhalt |
|---|---|---|
| 0–5,7 | Gesamtansicht, Fahrt heran | Hook, Titel, „54 von 120“ |
| 5,7–14,4 | Nahaufnahme Rednerpult von vorn im 3D-Modell (Higgsfield-Clip verworfen, die 3D-Figur gefällt dem Nutzer besser) | Name, Armeechef, Sohn im Gazakrieg verloren |
| 14,4–32,9 | lange, ruhige Kreisfahrt um das ganze Modell | Liste Rabin, Barak, Eisenkot; Balken 58 : 50; Amtszeiten Netanjahu 19,2 und Ben-Gurion 13,3 Jahre |
| 32,9–51,2 | Saal von oben | Sitzbalken 120, Sitze werden weiß, Koalition füllt sich bis 54, Ra'am 8 Ja, 11 Enthaltungen |
| 51,2–59,9 | draußen: Menora vorn, Säulenfassade der Knesset vor dem Himmel dahinter, langsame Fahrt heran | „Umstrittener Deal“, Ausnahmen vom Wehrdienst |
| 59,9–69,0 | Rednerpult von der Seite (3D, detailliertes Pult) | früher scharf kritisiert, Zähler 10.000 |
| 69,0–78,2 | hinter dem Redner über den Kopf in den Saal (3D) | Karte mit zwei Versprechen |
| 78,2–84,6 | zurück zur Gesamtansicht | Frage-Karte an die Zuschauer |
| 84,6–87,6 | – | schlichte 2D-Outro |

- Redner als detaillierte Modellfigur (Glatze mit grauem Haarkranz nur an Hinterkopf und Seiten, kleine gemalte Augen, dunkler Anzug, weißes Hemd, Krawatte), auf Wunsch des Nutzers Eisenkot ähnlich, aber klar als Miniaturfigur erkennbar: kein fotorealistisches Porträt, keine Lippensynchronisation, kein erfundener O-Ton. Keine Flaggen, Waffen oder Kriegsbilder.
- Rednerpult: Podest mit Teppich, Holzkorpus mit Kanneluren, Emblem mit Menora, Mappe und Manuskript, Leselampe, zwei Schwanenhals-Mikrofone, Wasserglas.

## F Higgsfield-Prompts (Kosten vorher nennen)

Der Nutzer hat am 11.12.2026 nur den Einstieg (5,7–14,4 s) gewählt, die beiden anderen Pult-Stellen bleiben im 3D-Modell. Am 12.12.2026 hat er sich auch beim Einstieg für die 3D-Figur entschieden; der Clip liegt noch in `clips/` und lässt sich mit `video.html?clip=1` zeigen. Ablauf: Startbild aus dem 3D-Modell ohne Schrift (`video.html?clean=1`, Zeiten 5,75 / 59,93 / 69,05 s) → GPT Image 2.6 macht daraus ein Foto des Modells mit detaillierter Figur → Minimax Hailuo 2.3 Fast animiert es (Startbild, 10 s, ohne Ton).

- Bild (für alle drei gleich): „Turn this 3D render into a macro photograph of a highly detailed physical architectural scale model. Keep the exact composition, camera angle, lectern, microphones, papers, emblem and hall. The speaker is a finely detailed painted miniature figurine of a man in his sixties: bald head with a short grey fringe of hair at the sides and back, clean-shaven, calm serious expression, dark navy suit, white shirt, slate-blue tie. Soft warm interior light, shallow depth of field, blue-hour mood. No text, no logos, no flags, no red.“
- Bewegung von vorn (5,7–14,4 s): „The miniature figurine at the lectern speaks calmly to the parliament, small natural head movements and one calm hand gesture, then both hands rest on the lectern again. Very slow camera push-in. Macro photography of a scale model, steady, no cuts, no text.“
- Bewegung von der Seite (59,9–69,0 s): „Side view: the figurine leans slightly forward and speaks with a firm, serious expression, a small gesture with the right hand above the lectern. Slow, steady camera drift. No cuts, no text.“
- Bewegung von hinten (69,0–78,2 s): „View from behind the figurine over his head into the semicircular plenary hall; he turns his head slightly left and right while speaking, the papers stay on the lectern. Very slow push forward. No cuts, no text.“

Frühere Referenzbild-Prompts:

- Startbild: „Architectural scale model of the Knesset building in Jerusalem, white plaster and light sandstone, tall square columns around a flat rectangular building, roof cut open to show the semicircular plenary hall with 120 small seats, birch wood base, soft warm daylight, light grey background, tilt-shift, highly detailed, no people faces, no logos, no flags“
- Bewegung: „slow camera push-in from high three-quarter view towards the open plenary hall, gentle and steady, no cuts“

## G Animation und Kamera

- Acht lange Einstellungen, in jeder eine langsame, gleichmäßige Kamerafahrt; keine Zooms bei Zahlen.
- Nahaufnahmen mit leichtem Tilt-Shift (oben und unten unscharf).
- Sitze: alle weiß, dann füllt sich die Koalition farbig bis 54, Ra'am in Sand am anderen Ende, Enthaltungen grau.
- Balkendiagramme wachsen von links, Zahlen zählen mit, rote gestrichelte Linie bei 61; Zähler läuft bis 10.000 und landet bei „zehntausend“.
- Autos und Bus fahren, Wolken ziehen, Sterne am Himmel.

## H Übergänge und Sounddesign

- Musik „Fragment“ (Lennon Hutton, Epidemic Sound, gewählt am 11.12.2026 statt Nachrichten-Musik), −14 LUFS, Effekte klar unter der Stimme; Alternativen `audio_israel.py radar|aero`.
- Whoosh (Epidemic, vom Nutzer) nur bei den drei Schnitten mit großer Bewegung (14,4 s, 32,9 s, 78,2 s).
- Leise Klicks bei Zeilen und Balken der Diagramme, beim Sitzbalken und beim Zähler; Pop bei Ra'am, den Karten und in der Outro.
- Kein Sound ohne sichtbare Bewegung, Liste in `SOUNDS.md`.

## I TikTok-Titel, Beschreibung und Hashtags

Siehe `israel/social/Texte.md`.

## Faktencheck mit Quellen

- **Wahl am 10.12.2026, 58 zu 50 Stimmen, 11 Enthaltungen:** ZDFheute, dpa (onvista), Times of Israel, ABC News, Al Jazeera, alle 10./11.12.2026. Ein Abgeordneter fehlte (58 + 50 + 11 + 1 = 120).
- **15. Regierungschef Israels, Ende der Ära Netanjahu:** Times of Israel, 10.12.2026.
- **Koalition aus fünf Parteien mit 54 von 120 Sitzen (Jaschar, Jesch Atid, Demokraten, Israel Beitenu, Vereinigtes Tora-Judentum):** dpa (ZDFheute, onvista), Times of Israel (Jaschar 27 nach dem Übertritt von Abgeordneten aus Bennetts Lager, Jesch Atid 5, Demokraten 8, Israel Beitenu 7 = 47, dazu Tora-Judentum 7 = 54). Abweichend: ABC nennt 48 Sitze für den Block vor dem Beitritt des Tora-Judentums; zwei Abgeordnete der Belzer Chassiden im Tora-Judentum haben den Koalitionsvertrag nicht unterschrieben. Im Video deshalb „vierundfünfzig“ wie bei dpa.
- **Ra'am stimmt mit Ja, sitzt aber nicht in der Regierung; Gemeinsame Liste (11) enthält sich:** TRT World, anews, JFeed (Mansour Abbas: keine schriftliche oder mündliche Vereinbarung), 09./10.12.2026.
- **Mehrheit 61 von 120:** Knesset-Grundgesetz, in allen Berichten genannt.
- **Eisenkot:** geboren 19.05.1960 in Tiberias, Generalstabschef 2015–2019, nach dem 7. Oktober 2023 im Kriegskabinett, Sohn Gal Meir Eisenkot im Dezember 2023 in Gaza gefallen, Partei Jaschar 2025 gegründet: Wikipedia „Gadi Eisenkot“, CNN (24.10.2026).
- **Dritter früherer Generalstabschef als Regierungschef:** Jitzchak Rabin (Generalstabschef 1964–1968, Regierungschef 1974–1977 und 1992–1995) und Ehud Barak (Generalstabschef 1991–1995, Regierungschef 1999–2001); Liste der Regierungschefs Israels (Wikipedia).
- **Netanjahu insgesamt mehr als 19 Jahre im Amt, länger als jeder andere:** Amtszeiten 18.06.1996–06.07.1999, 31.03.2009–13.06.2021, 29.12.2022–10.12.2026 ergeben zusammen gut 19 Jahre und 2 Monate (eigene Rechnung nach der Liste der Regierungschefs); Rekord vor Ben-Gurion seit 2019 (Israel Democracy Institute). Im Diagramm: 3,05 + 12,2 + 3,95 = 19,2 Jahre.
- **Ben-Gurion 13,3 Jahre:** Amtszeiten 17.05.1948–26.01.1954 und 03.11.1955–26.06.1963 ergeben zusammen gut 13 Jahre und 3 Monate (eigene Rechnung nach der Liste der Regierungschefs Israels).
- **Deal mit dem Vereinigten Tora-Judentum (09.12.2026):** Wehrdienst-Ausnahme für Jeschiwa-Studenten, geplant als Grundgesetz; Eisenkot hatte eine ähnliche Initiative früher als „schändliches Drückebergergesetz“ bezeichnet; Eisenkot verteidigt den Deal und erwartet rund 10.000 neue ultraorthodoxe Soldaten in zwei Jahren: Times of Israel, Ynet, All Israel News. Einzelheiten aus einem durchgesickerten Entwurf sind nicht bestätigt und kommen deshalb nicht ins Video.
- **Versprechen:** staatliche Untersuchungskommission zum 7. Oktober „innerhalb von Wochen“, Iran an Atomwaffen hindern, Trumps Gaza-Plan umsetzen, mehr Rekruten: Times of Israel (Liveblog 10.12.2026), dpa (Yahoo Nachrichten).
- **Netanjahu will die Regierung stürzen und ruft zu Protesten auf:** dpa, Yahoo News (AFP), 10./11.12.2026.
- **Minister:** Avigdor Lieberman Verteidigung, Jair Lapid Außen, Eisenkot vorerst auch Inneres und Religion (Al Jazeera 09.12.2026, ZDFheute). Nicht im Sprechertext, nur als Hintergrund.

Quellen-Links:
- https://www.zdfheute.de/politik/ausland/israel-machtwechsel-eisenkot-netanjahu-100.html
- https://www.onvista.de/news/2026/12-10-roundup-eisenkot-loest-netanjahu-ab-israels-neue-regierung-startet-0-10-26590448
- https://www.timesofisrael.com/gadi-eisenkot-sworn-in-as-israels-15th-prime-minister-ending-netanyahu-era
- https://www.timesofisrael.com/liveblog_entry/eisenkot-vows-to-establish-oct-7-state-commission-of-inquiry-increase-idf-enlistment-amid-heckling-from-outgoing-coalition/
- https://www.timesofisrael.com/eisenkots-yashar-inks-coalition-deal-with-utj-breaking-its-longtime-alliance-with-netanyahu/
- https://www.timesofisrael.com/eisenkot-seeks-to-defend-haredi-draft-deal-in-tense-meeting-with-idf-service-activists/
- https://www.abc.net.au/news/2026-12-11/who-is-in-gadi-eisenkot-new-israeli-government/107488512
- https://www.aljazeera.com/news/2026/12/9/israels-knesset-to-hold-confidence-vote-on-new-eisenkot-government
- https://www.trtworld.com/article/26666c259381
- https://www.jfeed.com/news-israel/mansour-abbas-raam-eisenkot-government-2
- https://de.nachrichten.yahoo.com/eisenkot-k%C3%BCndigt-politischen-kurswechsel-israel-161235253.html
- https://en.wikipedia.org/wiki/Gadi_Eisenkot
- https://en.wikipedia.org/wiki/2026_Israeli_legislative_election
- https://www.cnn.com/2026/10/24/middleeast/gadi-eisenkot-israel-election-netanyahu-intl
