# Bauanleitung „Dein Führerschein verpetzt dich“ (Quiz, 2D-Motion)

1080 × 1920, 50 Bilder/s, **L = 52,36 s, 2618 Bilder**, nahtlose Schleife. Stil vom Nutzer gewählt am 02.01.2027: Stil 3 „2D-Motion“ (`stiltests/bilder/fuehrerschein_3_vorschau.mp4`, Code `stiltests/fuehrerschein_3_motion*.js`). Wünsche dazu: passende Geräusche, **andere Musik** als bisher, **Einstieg, der fesselt**. Früher gesagt: „Action, aber die Leute müssen mitkommen“, „nicht zu schnell“, nicht kindisch, nicht billig.

Stimme: `voice/stimme.flac` (Schleife), Wortzeiten `voice/worte.json`, Sätze `voice/saetze.json`. Der letzte Satz „… schau auf deinen eigenen, denn“ führt in „Dein Führerschein verpetzt dich.“ hinein.

## Look

- Wie im gewählten Stil: tiefes, frisches Blau mit geschwungenen Flächen, echte weiche Schatten, Führerschein wie echt (`karte/karte.js`), gelber Textmarker und gelbe Kacheln (abgehobene Ziffern) als roter Faden. Rot nur für „ungültig“.
- Alles liegt in der Bildebene (flache Dinge mit Dicke, Schatten und Glanz), keine 3D-Kamera. Die Ansicht fährt und zoomt weich, eine durchgehende Bewegung ohne Schnitte und ohne Überblendungen. Umblättern der Karte als Drehung um die senkrechte Mittelachse (Breite geht durch null, leichte Trapezform erlaubt).
- **Nur eine Hauptbewegung zugleich**, Umbauten 0,7 bis 1,1 s, kurze Schläge (Hook, Landungen) dürfen schneller sein. Jede Zahl steht mindestens 1,2 s ruhig und groß (mindestens 200 px hoch). Nie länger als rund 1 s völliger Stillstand: eine sehr langsame Weiterfahrt oder ein Lichtzug hält das Bild lebendig.
- Keine Gesichter, keine echten Personen. Karten tragen immer „MUSTER“.

## Karten

| Karte | Wofür | Daten |
|---|---|---|
| A Erika | Zahlen 1, 3, 5, 6 | wie `DATEN` in `karte.js` (Nummer endet auf 5, hinten C1 „171“, L „174,175“, unten „01.06“) |
| A1 bis A4 | frühere Karten von Erika | Nummer endet auf 1 bis 4, 4a 14.06.99, 03.05.06, 11.09.13, 08.03.19, vor 2013 ohne 4b |
| C | Zahl 2 | andere erfundene Person, 4a **14.05.03**, 4b leer, Nummer endet auf 1, zweites gesichtsloses Foto mit kurzen Haaren |
| B | Zahl 4 | dritte erfundene Person, jung, Rückseite mit „78“ in Zeile B, Foto wie C erlaubt (die Vorderseite sieht man nicht) |

## Ablauf (Zeiten in Sekunden, Wortzeiten genau aus `voice/worte.json`)

Quizleiste mit 1 bis 6 oben (Textebene `schrift/`, Klasse `quiz`), das aktive Feld ist weiß. Titel stehen oben links, sie wiederholen den Untertitel nicht wörtlich. Untertitel folgen Tom genau und verraten nichts, bevor er es sagt.

| Szene | Zeit | Tom | Bild und Action |
|---|---|---|---|
| **1 Hook** | 0,00 bis 2,70 | Dein Führerschein verpetzt dich. | **Bild 0:** Karte A groß (rund 980 px breit), sofort als Führerschein erkennbar, die letzte 5 gelb markiert und schon leicht abgehoben, Titel „Dein Führerschein\|verpetzt dich“ steht. Sofort Bewegung: Schwarze Balken wie in einer Akte schießen von links nacheinander über Name, Vorname, Geburtsdatum, Ort, Ausstellung, Behörde, Augenpartie des Fotos und die ersten zehn Stellen (0,05 bis 0,95, kräftig, mit kleinem Nachfedern). Alles ist geschwärzt, nur die letzte 5 nicht. Auf „verpetzt“ (1,02) reißt sich die 5 los und knallt dem Zuschauer entgegen (rund 620 px hoch, kurzer Stoß der Ansicht, Lichtring, gelber Schein) und federt auf ihre Ruhegröße zurück |
| | 2,70 bis 5,96 | Die letzte Ziffer verrät, wie viele du schon hattest. | Ansicht öffnet sich, unter der Karte schnellen die früheren Karten hervor: 1, 2, 3, 4 auf „wie viele du schon hattest“ (4,2 / 4,55 / 4,9 / 5,2), jede mit gelbem Reiter und ihrer Endziffer, Treppe wie im Stiltest |
| | 5,96 bis 8,98 | Steht da eine Fünf, ist das schon deine fünfte Karte. | 5 leuchtet auf „Fünf“ (6,56), auf „fünfte“ (7,80) setzt sie sich als letzte Stufe auf die Treppe. Titel ab 7,2 „Deine fünfte\|Karte“ |
| | 8,98 bis 12,89 | Verloren, geklaut oder umgetauscht: Jede neue zählt mit. | Drei frühere Karten verschwinden, jede auf ihre Art: „Verloren“ (8,98) rutscht und trudelt nach unten aus dem Bild, „geklaut“ (9,54) wird blitzschnell seitlich weggezogen, „umgetauscht“ (10,34) dreht sich um und ist beim Zurückdrehen die neue. Ihre gelben Reiter bleiben stehen und rücken zur Zählreihe 1 2 3 4 5 zusammen („Jede neue zählt mit“, 11,2 bis 12,3) |
| | 12,89 bis 15,63 | Und kennst du auch die anderen fünf Zahlen? | Die Reiter klappen um: fünf Kacheln mit Fragezeichen, die Felder 2 bis 6 der Quizleiste blinken nacheinander auf, Übergang zu Karte C |
| **2 Datum** | 15,63 bis 26,86 | Nummer zwei: das Datum in Feld vier a … bis zum neunzehnten Januar umgetauscht sein. Danach ist sie ungültig. | Karte C gleitet heran, Ansicht fährt auf Feld 4a, Marker zieht über „14.05.03“ (16,8 bis 17,8), „03“ hebt sich als Kachel ab. Auf „zweitausendzwei, drei oder vier“ rollen 2002 (19,2) 2003 (20,35) 2004 (21,0) in der Kachel durch und stehen dann untereinander. Auf „neunzehnten Januar“ (22,6) fällt ein Kalenderblatt „19 JANUAR 2027“ auf die Karte. Auf „ungültig“ (25,7) knallt ein roter Stempel „UNGÜLTIG“ auf die Karte, sie verliert Farbe. Kleine Zeile unter dem Titel: „Vor 1953 geboren: Zeit bis 2033“. Titel „Umtauschen bis\|19. Januar 2027“ erst ab 22,6, vorher „Was heißt\|dieses Datum?“ |
| **3 Brille** | 26,86 bis 35,83 | Jetzt dreh ihn um. Null eins Punkt null sechs: Du darfst nur mit Brille oder Kontaktlinsen fahren. Ohne kostet es fünfundzwanzig Euro. | Karte A schiebt sich über C und dreht sich auf „dreh ihn um“ (27,26 bis 28,1) auf die Rückseite. Ansicht fährt zur untersten Zeile, „01.06“ wird markiert und groß (28,6 bis 30,1). Auf „nur mit Brille“ (30,9) wird das ganze Bild hinter der Schrift unscharf, eine Brille gleitet heran und setzt sich auf: in den Gläsern ist alles gestochen scharf, auf „fahren“ wird alles scharf. Auf „fünfundzwanzig Euro“ (34,2) hebt die Brille kurz ab, es wird wieder unscharf, große „25 €“ |
| **4 Automatik** | 35,83 bis 38,67 | Achtundsiebzig: nur Automatik. | Karte B (Rückseite) gleitet quer darüber, „78“ hebt sich groß ab; auf „nur Automatik“ (37,03) wird aus einer Schaltkulisse 1 bis 6 mit R die gerade Gasse P R N D, der Knauf rastet auf D ein. Kurze Szene, also klar und ohne Nebensachen |
| **5 Bus** | 38,67 bis 44,28 | Hunderteinundsiebzig: Damit darfst du sogar einen Bus fahren. Aber nur ohne Fahrgäste. | Zurück auf Karte A, Zeile C1, „171“ hebt sich ab und wird zur Liniennummer an einem Bus: Er fährt auf „Bus“ (41,35) groß ins Bild. An der Haltestelle warten gesichtslose Leute und heben den Arm. Auf „Aber nur ohne“ (42,23) fährt der Bus leer an ihnen vorbei, die Anzeige springt auf „LEERFAHRT“, die Arme sinken |
| **6 offen** | 44,28 bis 50,35 | Und die Hundertvierundsiebzig? Die verrate ich dir nicht. Schreib es in die Kommentare, wenn du es weißt. | Rückseite Karte A, „174“ hebt sich ab und wird größer als alle vorher. Auf „verrate ich dir nicht“ (46,66 bis 47,3) fährt ein schwarzer Balken wie im Hook darüber, nur der Rand leuchtet, dahinter „?“. **Nichts verrät die Lösung: das kleine Fahrzeugbild der Zeile L darf nicht zu sehen sein, das „175“ daneben auch nicht hervorheben.** Auf „Kommentare“ (48,7) springt ein Kommentarfeld auf, „174 = “ wird getippt, der Strich blinkt |
| **Schluss** | 50,35 bis 52,36 | Und dann schau auf deinen eigenen, denn | Karte A dreht sich nach vorn und landet genau in der Haltung von Bild 0, gleiche Ansicht, gleiches Licht, gleicher Titel. Die Bewegung läuft über die Naht weiter (kein Stillstand, kein Sprung) |

Kleine Blase „Folgen“ rechts über dem Profilbild (Textebene `FOLGEN`) von etwa 24,3 bis 27,0, sonst nirgends.

## Technik

- Ordner `fuehrerschein/`: `video.html`, `src/zeit.js` (alle Zeiten, `L`, `T`), `src/buehne.js` (WebGL-Ausgabe, Flächen, Schatten, Ansicht), `src/karten.js` (alle Karten und herausgehobene Stellen), `src/requisiten.js` (Brille, Schaltung, Bus, Haltestelle, Kalenderblatt, Stempel, Kommentarfeld), `src/s1_hook.js` bis `src/s6_offen.js` (Szenen), `src/ov.js` (Texte), `src/video.js` (Ablauf), `film.mjs` (Bildbögen), `render.json`.
- `window.ready`, `window.TOTAL = 2618` (bei `?fps=50`), `window.renderFrame(f)`, `window.setT(t)`; `?fps=`, `?n=` Teilbilder (Vorgabe 24), `?ohne` ohne Text, `?nur=2` baut nur, was Szene 2 braucht. Jedes Bild hängt nur von t ab, Reihenfolge egal. Am Rand gilt t modulo L.
- Jede Szene liefert Zustand und Zeichnen über die Bühne; sie ist auch kurz vor und nach ihrer Zeit zeichenbar, damit Übergänge ineinandergreifen. Die Übergabe zwischen zwei Szenen ist immer eine gemeinsame Kartenhaltung, die in `src/zeit.js` steht.
- Grafikkarte: nur ein Browser zugleich. `film.mjs` wartet auf dieselbe Sperre wie `fuehrerschein/test.mjs` (Ordner `function_gpu_sperre` im Temp-Verzeichnis). Einzelne Aufrufe unter zwei Minuten.
- Ereignisse für den Ton: `window.EREIGNISSE` als Liste `{t, was, dauer, x}` (x = Lage im Bild von -1 bis 1), jede Szene exportiert ihre eigenen aus denselben Zeiten, mit denen sie zeichnet.
- Nur eigene Dateien ändern, nichts committen oder pushen, keine fremden Programme beenden.
