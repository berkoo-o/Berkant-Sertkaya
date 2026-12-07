# STATUS – function. (Stand 04.12.2026)

> **Für jede neue Sitzung:** Zuerst diese Datei und `CLAUDE.md` lesen. Dort stehen alle festen Regeln (Stimme, Musik, Look, Thumbnails, Outro, Texte, Rendern). Nichts davon neu erfragen. Gearbeitet wird auf dem Branch `claude/nice-galileo-neyrpn`. Das ausführliche Protokoll aller früheren Schritte steht in `STATUS_Verlauf.md`, die Checkliste für einen neuen Claude-Account in `UEBERGABE.md`.

## Neustart hier (Übergabe vom 03.12.2026)

Der Nutzer hat am 03.12.2026 einen neuen Chat begonnen, damit weniger Nutzungsguthaben verbraucht wird. Der alte Chat hat zuletzt das Inflationsvideo fertig gemacht, alles ist auf dem Branch `claude/nice-galileo-neyrpn` gepusht, und es läuft kein Auftrag mehr.

- **Zuletzt fertig:** „So viel ist dein Geld in 10 Jahren noch wert“ (`inflation/`), vom PC gerendert, geprüft und mit Thumbnail und Texten geschickt. Upload-Paket `upload/Inflation/`. Der Nutzer lädt selbst hoch.
- **Davor fertig:** Steuergeld (`steuern/`, Upload-Paket `upload/Steuergeld/`) und Autokosten (`auto/`).
- **Wartet auf den Nutzer:** Feld-Video „Gleiche Farbe“ (`schatten/`) braucht noch ein „Go“ zum Rendern; alles andere unter „Offene Punkte“.
- **Fertig gerendert (03.12.2026): Glühwein-Video** (`gluehwein/`), Thema „Wie viel von deinen 5 € für den Glühwein bleibt beim Standbetreiber?“ (Preis zerlegt in Wein, Gewürze, Becher, Standmiete, Personal, Steuer). Der Nutzer wollte ausdrücklich **keinen Knete-Look**. Gezeigt wurden fünf Stiltests (`gluehwein/stiltest.html?s=1…5`, Übersicht `gluehwein/stiltest_uebersicht.jpg`). Gewählt hat er **Stil 1 (nächtlicher Weihnachtsmarkt als Miniatur) in einer Schneekugel**, umgesetzt als `?s=6` (`gluehwein/src/s6.js`, Standbild `gluehwein/stiltest_6_kugel.jpg`; Wunsch danach: Schnee und Goldflitter in der Kugel, Schneefall auch draußen, viel warmes Leuchten). Licht danach auf Wunsch weicher gemacht („leichter, nicht so starkes Licht“), Drehbuch am 03.12.2026 freigegeben. Drehbuch mit Faktencheck und Beispielrechnung liegt in `gluehwein/Drehbuch_Gluehwein.md` (03.12.2026). Stimme fertig (Tom Magic, Take 2 in `gluehwein/voice/voice.mp3`, Wortzeiten `voice/words.json`). Videoseite `gluehwein/kugel.html` mit `src/kugel.js` (Kamera bleibt immer außerhalb des Glases, Nahaufnahmen mit Teleobjektiv, roter Kostenbalken oben, Klapptafeln „19 %“/„7 %“, Kanister, Kelle, Becherstapel, Spülschüssel, Kartenterminal, gestrichelte Linie um die Bude, schlichte 2D-Outro). Ton mit `cd gluehwein && python3 audio_gluehwein.py` (Sounds in `SOUNDS.md`, Dateien in `gluehwein/sfx/`, ausgeschlossen). Prüfen mit `window.CHECK()` und `window.PLAQ()` (Plakette fährt beim Hinein- und Herausfahren je etwa 0,35 s durch die Untertitelzeile). Nach dem „Go“ auf dem PC gerendert: `gluehwein/renders/Gluehwein_mit_Musik.mp4` (58,4 s, 2630 Bilder bei 45 fps, −14,6 LUFS, Spitze −1,5 dBFS), geprüft und an den Nutzer geschickt. Texte in `gluehwein/social/Texte.md`. Thumbnail im Knete-Look (`MOTIFS.gluehwein`, `thumbs/final/Thumbnail_gluehwein.png`). Server: `npm install --no-save three@0.170.0 @fontsource/poppins@5.3.0 @fontsource/inter-tight@5.3.0`, Symlink `gluehwein/node_modules → ../node_modules`, Standbild mit `cd gluehwein && node shot.mjs "s=6" out.jpg`.

- **Fertig (04.12.2026): Kurzvideo „Dein Gutschein läuft ab“** (`gutschein/`, 30 s, Wunsch: nur 30–35 s). Drehbuch freigegeben (`gutschein/Drehbuch_Gutschein.md`), Stimme Take 1 in `gutschein/voice/voice.mp3`. Abgelehnt: Knete („andere Animationsstil“), drei erste Stiltests, vier dunkle „Wow“-Tests (`gutschein/wow.html`, „wirkt billig“). Gewählt aus drei hellen Tests (`gutschein/hell.html?s=1|2|3`): **Stil A, Knolling auf Mint-Papier**. Videoseite `gutschein/knolling.html` mit `src/knolling.js` (Geschenktisch, 37 Monatsblätter mit rotem Stift und Umdreh-Welle, Gutschein „1 Jahr“ mit Richterhammer, Stempel „ABGELAUFEN“, 17 vergessene Gutscheine, schlichte 2D-Outro). Ton mit `cd gutschein && python3 audio_gutschein.py` (Sounds in `SOUNDS.md`). Prüfen mit `window.CHECK(t)` (gewollt: Hammer auf Klangholz, Stiftspitze auf dem Blatt). PC-Einstellungen in `gutschein/render.json` (45 fps, 1350 Bilder). Texte in `gutschein/social/Texte.md`. „Go“ am 04.12.2026, vorher Kontaktbögen alle 0,3 s und ein Vorwärts-/Rückwärts-Vergleich (der Stempelabdruck hing vom zuvor gerenderten Bild ab, behoben). `pc-auftrag.json` zeigt auf `gutschein`. Thumbnail fertig (`MOTIFS.gutschein`: Gutschein mit rotem Abdruck „ABGELAUFEN“, Umschlag, Holzstempel, Kalender „31“, Geschenk; `thumbs/final/Thumbnail_gutschein.png`). PC-Render am 04.12.2026 geprüft (30,0 s, 1350 Bilder, −14,3 LUFS, Kontaktbogen ohne Fehler), Handy-Fassung und „nur Effekte“ mit CRF 19, Upload-Paket `upload/Gutschein/`. Der Nutzer lädt selbst hoch.

### Ideenliste (vorgeschlagen am 02.12.2026, noch offen)

Nummer 8 (Inflation) ist gemacht. Offen sind:

1. **Rente:** „Deine Rentenbeiträge werden gar nicht gespart.“ Umlageverfahren, früher etwa sechs Beitragszahler pro Rentner, heute etwa zwei. Frage: „Glaubst du, dass du später noch Rente bekommst?“ (Empfehlung des alten Chats, knüpft ans Steuergeld-Video an.)
2. **Kartenzahlung:** Was in den zwei Sekunden passiert, wenn du mit Karte zahlst (Terminal, Netzwerk, Bank, Freigabe, Gebühr für den Laden). Frage: „Bar oder Karte?“
3. **GPS:** „In deinem Handy steckt Einstein.“ Ohne Relativitätstheorie läge die Position nach einem Tag rund zehn Kilometer daneben. Gut zum Teilen.
4. **Blitzer:** Wie Laser und Radar messen, Toleranz bis 100 km/h 3 km/h, darüber 3 Prozent. Die Straße aus Auto- und Steuer-Video lässt sich wiederverwenden (günstig).
5. **Ampel:** Grüne Welle, Kontaktschleifen, warum man immer Rot hat. Miniatur-Stadt wiederverwendbar (günstig).
6. **Kühlschrank:** „Dein Kühlschrank macht gar nicht kalt“, er pumpt Wärme nach hinten raus. Zeitlos, gut in Knete.
7. **Steuerzahlergedenktag:** „Ab welchem Tag arbeitest du für dich selbst?“ (Bund der Steuerzahler, meist Mitte Juli), passt zum Abreißkalender aus `jahr2027/`.

Zeitlich gebunden: **„So viel gibt eine Familie für Weihnachten aus“** (bis Mitte Dezember online) und **„So viel Geld verballert Deutschland an Silvester“** (zwischen 27. und 30. Dezember).

### Kurzvideo-Ideen (30–35 s, vorgeschlagen am 07.12.2026, noch offen)

1. **Frühester Sonnenuntergang** nicht am kürzesten Tag (21.12.), sondern um den 12.–15.12., spätester Sonnenaufgang erst um Silvester (selbst berechnet: Berlin 14.12. 15:52 Uhr, München 12.12. 16:20 Uhr, Aufgang Berlin 31.12. 8:17 Uhr). Spätestens am 11.12. online.
2. **Thermostat:** Stufe 5 heizt nicht schneller, Stufe 3 entspricht etwa 20 Grad, ein Grad weniger spart rund 6 Prozent Heizenergie.
3. **Weihnachtsbaum:** Eine Nordmanntanne wächst rund zehn Jahre, bis sie im Wohnzimmer steht (Zahlen im Faktencheck prüfen). Frage „Echter Baum oder Plastik?“
4. **Handwerker-Rechnung noch 2026 bezahlen:** § 35a EStG, 20 Prozent der Arbeitskosten, höchstens 1.200 Euro im Jahr, zählt im Jahr der Überweisung (vor Veröffentlichung auf Änderungen prüfen).
5. **Umtausch ist kein Recht:** im Laden nur Kulanz, online 14 Tage Widerruf, bei Mängeln zwei Jahre Gewährleistung. Am 26./27.12. online.

Rätsel-Ideen (07.12.2026, Lösungen geprüft): Wichteln (mindestens eine Person zieht sich selbst: etwa 63 Prozent, fast egal wie groß die Gruppe), Glühwein und Pfand kosten 5,50 €, der Glühwein 5 € mehr (Pfand 25 Cent, nicht 50), drei Geschenke mit Wechseln (Ziegenproblem, Wechseln gewinnt zu zwei Dritteln), Papier 42-mal falten bis zum Mond (0,1 mm · 2^42 ≈ 440.000 km), Seil um die Erde 1 m länger (überall knapp 16 cm Abstand), Geburtstage (23 Personen: über 50 Prozent, 30 Personen: rund 70 Prozent).

Aus der Liste vom 04.12.2026 noch offen: Heiligabend ist kein Feiertag, Böller nur drei Tage im Jahr, 1-Cent-Stück, Lichterkette, Pfandbons.

### Sparsam arbeiten (Wunsch des Nutzers)

- Zuerst nur `CLAUDE.md` und diese Datei lesen, große Dateien (Szenen-Code, Drehbücher alter Videos) nur gezielt mit `grep` oder Zeilenbereichen öffnen.
- Neue Szene: als Vorlage den Code des ähnlichsten Videos nehmen (Knolling `inflation/src/einkauf.js`, Miniatur-Stadt `steuern/src/` und `auto/src/`, Knete `brutto/src/brutto.js`), nicht neu erfinden.
- Prüfen mit wenigen Standbildern (`node kit/shot.mjs <seite> <prefix> t…`), erst am Ende das ganze Video mit `node kit/sample.mjs <seite> <ordner> 0.3 4` und `bash kit/kontaktbogen.sh <ordner> <präfix>` (8 × 3 Bilder je Bogen).
- Vorschau für den Nutzer: `STEP=2 node kit/preview.mjs <seite> <datei.mp4> 4` (15 fps), danach mit ffmpeg die Mischung `mix_*_music.flac` dazulegen und auf 720 × 1280 verkleinern.
- Server vorher starten: `bash kit/server.sh` (Port 8780).
- Fertige Videos rendert der PC des Nutzers, nicht die Cloud. Die letzten drei Videos liefen mit 45 Bildern pro Sekunde (`"fps": 45`, `"query": "?fps=45"`, die Seite muss `&fps=` auswerten, siehe `inflation/src/einkauf.js` → `FPSQ`).
- Nach dem Render: `git fetch`, Commit „PC-Render: …“ abwarten (Warte-Schleife im Hintergrund), dann Länge, Bildzahl, Lautheit (`ffmpeg -af ebur128`) und Kontaktbogen prüfen, Handy-Fassung mit CRF 19 und „nur Effekte“ bauen, Upload-Paket `upload/<Name>/` mit Video, Thumbnail und `Texte.md`.

## Kanal in Kürze

„function.“ macht kurze Erklärvideos für TikTok, Instagram Reels und YouTube Shorts zu Themen, die ganz Deutschland interessieren. Ziel sind möglichst schnell 10.000 Follower auf TikTok. Der Nutzer lädt alles selbst hoch; Claude liefert Video, Thumbnail und die Texte je Kanal. Aktueller Look der neuen Videos ist der **Knete-Look** (Baukasten `kit/`), die Thumbnails folgen für alle Videos dem System **„Galerie A“** mit Knete-Motiven.

## Alle Videos und wo die fertigen Dateien liegen

| Video | Ordner | Fertiges Video | Stand |
|---|---|---|---|
| Dein Gutschein läuft ab (Kurzvideo, 30 s) | `gutschein/` | `gutschein/renders/Gutschein_mit_Musik.mp4` (30 s, 1350 Bilder, 45 fps, CRF 14 vom PC), Handy-Fassung `…_mit_Musik_Handy.mp4` und `…_nur_Effekte.mp4` (CRF 19), Upload-Paket `upload/Gutschein/` | Look Knolling auf Mint-Papier (gewählt am 04.12.2026), Thumbnail Galerie A mit Knete-Motiv |
| So viel ist dein Geld in 10 Jahren noch wert (Inflation) | `inflation/` | `inflation/renders/Inflation_mit_Musik.mp4` (61 s, 2745 Bilder, 45 fps, CRF 14 vom PC), Handy-Fassung `…_mit_Musik_Handy.mp4` und `…_nur_Effekte.mp4` (CRF 19), Upload-Paket `upload/Inflation/` | Neuer Look „Knolling“ (Stil 2 der Stiltests, `inflation/stiltest.html?s=2`, gewählt am 02.12.2026 mit „Mach styl 2“): alles streng von oben auf gelbem Papier mit harten Sonnenschatten, Seite `inflation/einkauf.html`. Ein Einkauf für 100 €, aus dem Wein, Kaffee und Käse verschwinden (rote gestrichelte Umrisse), der Kassenbon zählt 2026 bis 2036 auf 121,90 €, dann drei dunkelblaue Zählbretter mit je 100 Münzen: 2 % pro Jahr (82 €), Deutschland 2015 bis 2025 Jahr für Jahr (77 €) und 6,9 % wie 2022 (51 €); am Ende der ganze Tisch und eine warm-dunkle Outro. Stimme Tom (Take 1, 56,6 s), Ton `audio_inflation.py`, Drehbuch mit Faktencheck und Fehlerprüfung, Kontaktbogen alle 0,3 s sauber. PC-Auftrag `inflation/render.json` (45 fps über `?fps=45`, 2745 Bilder, 61 s). **PC-Render am 02.12.2026 geprüft** (Kontaktbogen alle 0,3 s, keine Farbblitze, 2745 Bilder, 61,0 s, −14,4 LUFS mit Musik, −14,1 LUFS nur Effekte). Thumbnail (Knete-Motiv `MOTIFS.inflation`: Einkaufstüte und Zählbrett mit roter Reihe) und Texte in `inflation/social/`. |
| Wohin geht eigentlich dein Steuergeld? (Bundeshaushalt 2027 auf 100 €) | `steuern/` | noch nicht gerendert | Realistische Miniatur-Stadt (Look Morgen-Miniatur, `steuern/stadt.html?s=1`, gewählt am 01.12.2026, Knete abgelehnt) mit acht Stationen und der Ukraine-Hilfe als neunter Station (Wunsch vom 01.12.2026: zwei der 25 Münzen von „alles andere“ fliegen hinüber, 11,6 Mrd. € 2027 und rund 101 Mrd. € seit Kriegsbeginn laut Bundesregierung), Münzregen pro Station, Schuldschein mit rotem Stempel, Länge jetzt 62 s. Viele Details: Verkehr in geschlossener Runde durch zwei Tunnel, Fußgänger mit Zebrastreifen (Autos halten), Bushaltestelle, Spielplatz, Baustelle. Stimme Tom (Take 2), Ton `audio_steuern.py` (−14,3 LUFS), Drehbuch mit Faktencheck. Ein Prüf-Agent hat das ganze Video auf Fehler geprüft, alle Befunde sind behoben (Abschnitt „Fehlerprüfung“ im Drehbuch); **PC-Render am 01.12.2026 geprüft** (Kontaktbogen alle 0,3 s, 2808 Bilder, 62,4 s, −14,3 LUFS): `steuern/renders/Steuergeld_mit_Musik.mp4.part01/.part02` (CRF 14 vom PC, über 100 MB, deshalb in zwei Teilen; zusammensetzen mit `cat`), Handy-Fassungen CRF 19 `…_mit_Musik_Handy.mp4` und `…_nur_Effekte.mp4`. Upload-Paket in `upload/Steuergeld/`. |
| Was kostet dein Auto wirklich im Monat? (ADAC, VW Golf) | `auto/` | Fertig gerendert (Cloud, 30.11.2026): `auto/renders/Autokosten_Morgen_45fps_mit_Musik.mp4` (50,1 s, 2253 Bilder, 45 Bilder pro Sekunde, Fassung „nur Effekte“ daneben), Kopie in `upload/Autokosten/` | Straße mit vier Stationen (Tankstelle, Versicherung, Werkstatt, Autohaus), das Auto zieht die rote Navi-Route hinter sich her. Der Nutzer hat am 29.11.2026 Look 1 „Morgen-Miniatur“ (`auto/strasse.html?s=1`) mit 45 Bildern pro Sekunde gewählt und in der Cloud rendern lassen (Einzelbilder verlustfrei, Handy-Fassung CRF 19). Beim Prüfen behoben und neu gerendert: übernommene Bilder aus dem Testvideo (hätten geflackert), Wertkarten und Jahreskarte nutzten die Kameradrehung des vorigen Bildes (`setT` setzt jetzt zuerst die Kamera), und in den weiten Ansichten blitzten einzelne Dreiecke der Plattenoberseite durch das Gras (Z-Fighting, Oberseite jetzt unsichtbar; Prüfmodus `?diag=1`). Ab Bild 1000 (22,2 s) alles mit dem korrigierten Code. Endkontrolle: Kontaktbogen alle 0,3 s, Farb-Blitzprüfung, Nähte, Lautheit −15,0/−14,8 LUFS. Hinweis an den Nutzer: 45 fps ist unüblich, vorher privat hochladen und auf dem Handy prüfen. Am 30.11.2026 wollte der Nutzer zusätzlich eine Fassung **ohne rote Route** (`strasse.html?s=1&route=0`, sonst alles gleich, Ton unverändert): Kontaktbogen alle 0,3 s und Kollisionsprüfung sauber, PC-Auftrag `auto/render.json` (45 fps über `&fps=45`, 2253 Bilder). **PC-Render am 30.11.2026 geprüft** (Kontaktbogen alle 0,3 s, Farb-Blitzprüfung nur Bewegung, 2253 Bilder, 50,07 s, −15,0 LUFS): `auto/renders/Autokosten_ohne_Route_mit_Musik.mp4` (CRF 14 vom PC), Handy-Fassungen CRF 19 `…_mit_Musik_Handy.mp4` und `…_nur_Effekte.mp4`. Im Upload-Paket `upload/Autokosten/` liegt jetzt nur noch die Fassung ohne Route. Thumbnail (Knete-Motiv `MOTIFS.auto`, seit 30.11.2026 ebenfalls ohne rote Route) und Texte in `auto/social/`. |
| Was kostet ein Kind, bis es 18 ist? | `kind/` | `kind/renders/Kind_bis_18_Abendlicht_mit_Musik.mp4` und `kind/renders/Kind_bis_18_Morgen_mit_Musik.mp4` (je 42,7 s, Fassungen „nur Effekte“ daneben) | Kinderzimmer, das mit dem Kind mitwächst (kein Knete-Look, Wunsch vom 27.11.2026), in zwei Looks: Look 2 „Abendlicht“ und Look 3 „Morgen“. Auf Wunsch des Nutzers am 28.11.2026 in der Cloud gerendert (Einzelbilder verlustfrei, Handy-Fassung CRF 19), Kontaktbogen alle 0,3 s geprüft. Upload-Paket in `upload/Kind_bis_18/`, Thumbnail und Texte in `kind/social/`. |
| A und B haben dieselbe Farbe (Schachbrett-Schatten) | `schatten/` | noch nicht gerendert | Szene, Stimme, Ton, Thumbnail und Texte fertig, Vorschau `schatten/Vorschau_Gleiche_Farbe_mit_Ton.mp4`. **Wartet auf das „Go“ des Nutzers** (PC-Auftrag über `schatten/render.json`). |
| Diese Reihenfolge gab es noch nie (Kartenspiel, 52!) | `karten/` | `karten/renders/Kartenspiel_Noir_mit_Musik_Upload.mp4` (44,1 s, 37 MB zum Hochladen); volle PC-Qualität in drei Teilen `Kartenspiel_Noir_mit_Musik.mp4.part01–03` (zusammen 269 MB) | Look „Spieltisch Noir“ (modern, dunkel, sehr detailreich, vom Nutzer am 27.11.2026 aus drei Stiltests gewählt). Stimme, Szene, Ton, Thumbnail und Texte fertig, Kollisionsprüfung 0 Treffer. Am 27.11.2026 auf dem PC gerendert, geprüft (1.323 Bilder, −14,8 LUFS, Kontaktbogen `karten/Kontaktbogen_Render.jpg`) und geschickt. Thumbnail und Texte in `karten/social/`. |
| Weihnachtsgeld: Warum bleibt so wenig? | `weihnachtsgeld/` | `weihnachtsgeld/renders/Weihnachtsgeld_Knete_mit_Musik.mp4` (43,2 s) | Fertig, auf dem PC gerendert, geprüft und am 26.11.2026 geschickt. Thumbnail und Texte in `weihnachtsgeld/social/`. Passt bis Anfang Dezember. |
| Black Friday: Sind die Rabatte echt? | `blackfriday/` | `blackfriday/renders/Black_Friday_Knete_mit_Musik.mp4` (40,6 s) | Fertig, geprüft, geschickt. **Vor Freitag, 27.11.2026 hochladen.** |
| 3.000 € brutto: So viel bleibt dir | `brutto/` | `brutto/renders/Brutto_Netto_Knete_mit_Musik.mp4` (42,7 s) | Fertig, geprüft, geschickt. Läuft jederzeit. |
| Diese 5 Gesetze haben Deutschland richtig wütend gemacht | `gesetze/` | `gesetze/renders/Diese_5_Gesetze_Podest_mit_Musik.mp4` (58,6 s) | Fertig, mit schlichter 2D-Outro. Upload-Paket in `upload/Diese_5_Gesetze/`. |
| Wem gehört eigentlich Deutschland? (Knete) | `vermoegen/` | `vermoegen/renders/Wem_gehoert_Deutschland_Knete_mit_Musik.mp4` (77,4 s) | Fertig mit abgestuft ausgestatteten Figuren. Upload-Paket in `upload/Wem_gehoert_Deutschland/`. Die ältere Fassung „Stadt aus Geld“ (`Wem_gehoert_Deutschland_mit_Musik.mp4`) ist verworfen. |
| Was wäre, wenn alle gleichzeitig ihr Geld abheben? (Bankrun) | `bankrun/` | `bankrun/renders/Bankrun_Stil1_TiltShift_mit_Musik.mp4` (71,3 s) | Fertig, Stil 1 ist die Fassung zum Hochladen. |
| Was ändert sich 2027 für dich? | `jahr2027/` | `jahr2027/Was_aendert_sich_2027_mit_Musik.mp4` | Fertig (Kalender-Look ohne Diorama, schlichte Logo-Outro). |
| Ist Friedrich Merz Deutschlands unbeliebtester Bundeskanzler? | `merz/` | `merz/Merz_unbeliebtester_Kanzler_v6_mit_Musik.mp4` | Am 19.11.2026 auf allen drei Kanälen veröffentlicht. |
| Wohin geht dein Rundfunkbeitrag? | `rundfunk/` | `rundfunk/Rundfunk_Diorama_A3_36s_mit_Musik.mp4` | Fertig (Fassung A3). |
| Wie kommt der Strom in deine Steckdose? | `strom/` | `strom/Der_Strom_mit_Musik.mp4` | Fertig (v4), am 17.11.2026 veröffentlicht. |
| Der Geldautomat | `geldautomat/` | `geldautomat/Der_Geldautomat_mit_Musik.mp4` | Fertig. |
| Das Paket | `paket-test/` | `paket-test/Das_Paket_mit_Musik.mp4` | Fertig (v4). |

Ältere Videos ohne Dateien im Repo: Elbphilharmonie, Flughafen BER, Weißes Haus, Pfandflasche sowie TÜV-Plakette, Umweltplakette, Autobahn-Nummer, Benzinpreis, Kennzeichen und Wasserscheide (nur Thumbnails).

Zu jedem Video gehören im Ordner: Drehbuch mit Paket A–I und Faktencheck (`Drehbuch_*.md`), Stimme in `voice/`, Tonmischungen, `SOUNDS.md` mit den Sound-IDs und die Texte je Kanal in `social/` (`Texte.md` oder `Beschreibungen_*.txt`).

## Thumbnails

Alle Thumbnails im System „Galerie A“ mit Knete-Motiv liegen in `thumbs/final/Thumbnail_<name>.png` und als Sammlung in `upload/Thumbnails_alle_Videos/`. Neue Motive entstehen in `thumbs/knete_studio.js` (Ablauf siehe `CLAUDE.md`).

## Offene Punkte

- **Inflation hochladen** (Upload-Paket `upload/Inflation/`, 45 fps wie Autokosten und Steuergeld), Texte in `inflation/social/Texte.md`. Läuft jederzeit.
- **Kinderkosten hochladen** (Look 2 oder Look 3 wählen), Texte in `kind/social/Texte.md`. Läuft jederzeit.
- **Feld-Video „Gleiche Farbe“** wartet auf das „Go“ zum Rendern.
- **Autokosten hochladen** (Fassung ohne rote Route, Look 1, 45 fps; zuerst privat testen, ob die Bewegung auf dem Handy flüssig bleibt), Texte in `auto/social/Texte.md`.
- **Kartenspiel hochladen**, Texte in `karten/social/Texte.md`. Läuft jederzeit (kein Datum).
- Hinweis: Der Filmkorn-Look macht die PC-Datei sehr groß (269 MB, in drei Teilen). Für den Upload gibt es eine Kopie mit CRF 20 (37 MB), die sich sichtbar nicht unterscheidet. Die Teile setzt man mit `cat …part01 …part02 …part03 > datei.mp4` zusammen.
- **Weihnachtsgeld hochladen**, solange das Thema läuft (Ende November bis Anfang Dezember), Texte in `weihnachtsgeld/social/Texte.md`.
- **Black Friday hochladen** vor dem 27.11.2026, Texte in `blackfriday/social/Texte.md`.
- **Gen-Z-Proteste:** Es gibt kein Video dazu. Ein Entwurfs-Thumbnail mit Arbeitstitel liegt in `thumbs/final/Thumbnail_genz.png` (`upload/Thumbnails_alle_Videos/Thumbnail_genz_Entwurf.png`). Offen ist der echte Titel oder das Thema vom Nutzer.
- Das Black-Friday-Thumbnail zeigt das „-50%“-Schild noch frei stehend, im Video ist es inzwischen eine Klapptafel. Nur anpassen, wenn der Nutzer es möchte.
- Die Vorschau-Clips `blackfriday/Test_BF_Einstieg.mp4`, `brutto/Test_Brutto_Einstieg.mp4` und die beiden Kontaktbögen zeigen noch den Stand vor den letzten Korrekturen; maßgeblich sind die Videos in `renders/`.
- Higgsfield-Guthaben war zuletzt leer; Higgsfield nur nutzen, wenn der Nutzer Credits auflädt, und die Kosten vorher nennen.

## So entsteht ein neues Video (aktueller Ablauf)

1. Thema recherchieren, Paket A–I mit Faktencheck schreiben (`Drehbuch_*.md`), Freigabe abwarten.
2. Stimme „Tom Magic“ über den ElevenLabs-Connector erzeugen (zwei Takes), besten Take wählen, Wortzeiten per Transkription in `voice/words.json`.
3. Szene im Knete-Look mit `kit/knete_kit.js` bauen (Seite `<ordner>/<name>.html`, Code `<ordner>/src/`), Kollisionsprüfung `node kit/shot.mjs <seite> check`, Standbilder mit `node kit/shot.mjs <seite> <prefix> t…`.
4. Ton mit `kit/mix.py` (Skript `<ordner>/audio_*.py`), Sounds aus Epidemic, IDs in `SOUNDS.md`.
5. Ganzes Video mit `node kit/sample.mjs <seite> <ordner>` prüfen (alle 0,3 s ein Bild, als Kontaktbögen durchsehen), Vorschau des Einstiegs mit `node kit/preview.mjs`. Testbilder und Vorschau schicken.
6. Rendern erst nach dem „Go“ des Nutzers: `<ordner>/render.json` anlegen und `pc-auftrag.json` darauf zeigen lassen (mehrere Videos nacheinander mit `"queue"`). Der Nutzer klickt doppelt auf „function. rendern“, der PC lädt das Video hoch (Commit „PC-Render: …“). Claude holt es mit `git fetch`, prüft es und schickt es per SendUserFile.
7. Thumbnail im System „Galerie A“ (eigenes Knete-Motiv) und Texte je Kanal liefern, jeden Text in einem eigenen Codeblock.

Lokaler Server für alle Seiten: `bash kit/server.sh` (startet `python3 -m http.server 8780` im Hauptordner, falls er noch nicht läuft). Kontaktbögen: `bash kit/kontaktbogen.sh <bilderordner> <präfix>`.

## Letzte Änderungen (22.11.2026)

- Black Friday und Brutto gebaut, korrigiert und auf dem PC gerendert. Korrekturen nach Rückmeldung des Nutzers: Das Rabatt-Schild ist eine Klapptafel, die von „-50%“ auf „-8%“ kippt; „FIRMA“ steht als Dachschild über den Fenstern; Türen und Schilder liegen nicht mehr auf Fenstern; der Geldturm hält in einer Lücke zwischen den Häusern, damit jedes Haus zu sehen ist.
- `render-pc.mjs` kann mehrere Videos nacheinander rendern (`"queue"` in `pc-auftrag.json`).
- Der Kanal-Skill liegt jetzt auch im Repository (`.claude/skills/function-erklaervideo/`), damit er in jedem Account mitlädt.
