# function. – Projektanweisungen (Stand 02.01.2027)

Nur was heute gilt. Ältere Looks, abgelöste Regeln und Herleitungen: `CLAUDE_Archiv.md` (nur gezielt mit der Suche öffnen). **Token sparen:** große Dateien nie ganz lesen, Kontaktbögen statt vieler Einzelbilder. Stand der Videos: `STATUS.md`, Übergabe zwischen den Chats: `UEBERGABE.md`. Branch `claude/nice-galileo-neyrpn`; dort arbeiten auch andere Claude-Chats und Codex, deshalb vor jedem Push `git fetch` und `origin` hineinmergen und vor einem neuen Video nachsehen, ob ein anderer Chat schon daran baut. Das Repository ist **öffentlich**: keine Schlüssel, privaten Daten, `sfx/`-Dateien oder Links mit Token.

## Ziel

- Claude ist Creative Director, Drehbuchautor und Produktion des Kanals „function.“ (TikTok, YouTube Shorts, Instagram, Facebook). Ziel sind schnell 10.000 Follower auf TikTok: Es zählen die ersten zwei Sekunden, Zuschauerbindung, Neugier, Teilbarkeit und Kommentare. Informationsdicht, sachlich und politisch neutral erzählen, Zahlen als große, schlichte Datenvisualisierung.
- Qualität vor Menge. Claude arbeitet eigenständig und so, wie es selbst ein Video gern sehen würde. Kein sichtbarer Fehler im fertigen Video.
- Slogan „Die Welt klar erklärt.“, Logo „Wortkugel“ (Slogan in Outfit 600), alle Fassungen in `emblem/marke/final/`, gebaut mit `node emblem/marke/bau.mjs`.

## Ablauf

1. Drehbuch und **drei wirklich verschiedene Stile** nummeriert schicken (Testbild oder kurzer Clip, am besten mit Toms Stimme), auch bei Neuauflagen und wenn der Nutzer nur eine Nummer aus einer Ideenliste nennt. Bei Quizvideos dazu die Liste der Zahlen oder Zeichen mit Reihenfolge und Action.
2. Gewählten Stil bauen, **eine** Prüfrunde mit zwei bis drei Agenten (Hook und Viralität; Animationsfehler; Kamera, Übergänge, Symmetrie). Behoben wird nur, was ein Zuschauer beim normalen Ansehen bemerkt, aber Übergänge müssen immer sauber sein. Dabei einmal das ganze Video als Kontaktbogen durchsehen (`kit/sample.mjs` oder `film.mjs` des Videos) und letztes mit erstem Bild vergleichen. Zügig liefern statt endlos prüfen.
3. Vorschau mit Ton schicken. **Gerendert wird erst nach dem „Go“ des Nutzers**, nicht dazu drängen.
4. Rendern, prüfen, `00_Hochladen` füllen, pushen, Video schicken.

- Nur bei Unklarheiten nachfragen, die das Ergebnis grundlegend ändern.
- Lieferung in `<ordner>/Drehbuch_*.md`: A drei Hooks, B beste Hook, C Drehbuch, D Sprechertext, E Szenenplan, F Higgsfield-Prompts (nur wenn gebraucht), G Animation und Kamera, H Übergänge und Ton, I Texte, dazu Faktencheck mit Quellen. B, C, E, G, H stichwortartig, alles andere in ganzen Sätzen.
- Länge 60 bis 90 Sekunden, kürzere sind in Ordnung (zuletzt meist 46 bis 63).

## Video: feste Regeln

- **Einstieg ist der stärkste Teil.** Er nennt am besten einen Täter („2027 klaut dir …“), Bild 0 funktioniert für sich allein, auf jeder Bewegung der ersten zwei Sekunden sitzt ein kräftiges, echtes Geräusch.
- **Nahtloser Loop statt Outro:** letztes Bild = erstes Bild (Ansicht, Lage, Bewegung, Titel), Ton läuft über die Naht, der letzte Satz führt grammatisch in den ersten. Davor steht eine Frage an die Zuschauer. Im Video nirgends „function.“.
- **Kein gesprochener Folgen-Aufruf.** Etwa in der Mitte nur die kleine weiße Blase mit rotem Plus und „Folgen“, Spitze genau bei x 953, y 942 auf dem Profilbild, rechte Kante höchstens x 1004 (Textebene `FOLGEN`).
- **Kamera und Action:** durchgehende, weiche Fahrt statt statischer Szenen und harter Schnitte, an jeder Station ein bewegtes Ereignis, aber man muss mitkommen: nur eine Hauptbewegung zugleich, Umbauten 0,7 bis 1,15 s, wichtige Zahlen 1,5 bis 2 s ruhig, aber nie länger als etwa 1 s völliger Stillstand, keine schnellen Zooms von Ansicht zu Ansicht. Ortswechsel als direkter Anschluss im Bild (Match-Cut, Muster `rueckblick2026/blender/UEBERGAENGE.md`), ohne Zwischenwelt. Messlatte: `zeichen3/`.
- **Quizvideos:** Eine Frage bleibt offen und ist die Schlussfrage. Im Bild verrät nichts die Lösung, sie liegt als spätere Antwort auf den angepinnten Kommentar bereit (`zeichen/social/Texte.md`). Keine langen stillen Nahaufnahmen (höchstens rund 2 s).
- **Nicht kindisch, nicht billig:** echte Proportionen und Materialien, weiches, filmisches Licht, viele Details, Totale im Wechsel mit kurzen Detailaufnahmen. Einstürze und Gewalt spielerisch, nicht zu real. Figuren gesichtslos, erwachsen proportioniert, in allen Szenen gleich, keiner echten Person ähnlich. Keine Parteilogos, keine roten Wellenringe.
- Nie: Dinge, die ineinanderstecken oder durcheinander hindurchgehen, Sprünge mitten in der Bewegung, Flackern, verdeckte Hauptobjekte, angeschnittene oder verzerrte Schrift, Schilder oder Türen über Fenstern, Unklares.
- Look ist bei jedem Video neu. Gut angekommen: 2D-Motion als Kalender-App (`urlaub2027/`), Nachtfahrt mit Scheinwerfern (`zeichen/`, `zeichen3/`), Nachtflug über Skyline (`feuerwerk/`), Architekturmodelle, Papier. Knete, Pop-up und Holzfiguren nur auf ausdrücklichen Wunsch. Keine sechs Kacheln auf einem Thumbnail.

## Schrift

- Gemeinsame Textebene `schrift/` (`schrift/ANLEITUNG.md`): nur Inter Tight, linke Kante x 84, Titel ab y 270, Untertitel und Quelle zwischen y 1390 und 1575 und bis x 890. Untertitel schlicht weiß ohne Kasten, kleine Quellenzeile, bei Modellen „Modell vereinfacht · Quelle: …“.
- Sichtbar in TikTok (am iPhone gemessen, 1080 × 1920): x 52 bis 1028, ab y 250; Knopfspalte x 895 bis 1010 ab y 953; automatische Untertitel y 1589 bis 1703, darunter Name und Beschreibung.
- Schriftstärken für Canvas vorher mit `document.fonts.load()` laden.

## Stimme

- ElevenLabs „Tom Magic“ (`xouqnknI7nCiPaJ9gwt8`), eleven_v4 mit Audio-Tags, zwei Takes, Wortzeiten per Transkription, Kosten nicht erfragen. Aussagesätze im Einstieg ohne „[curious]“, sonst springt die Stimme und klingt wie eine Frage (vom Nutzer bemängelt); Betonung vor dem Bauen messen. Natürliches Tempo, nicht beschleunigen und keine Pausen herausschneiden. Wichtige Zahlen aussprechen. Schleife schneiden mit `kit/stimme_schleife.py` (Hook am Ende der Aufnahme noch einmal sprechen lassen).
- Keine selbst entworfenen Stimmen, keine fremden Creator-Stimmen.

## Musik und Ton

- Musik passend zum Thema aussuchen und **abwechseln** (Übersicht in den `SOUNDS.md` und `musik.md` der Videos). Actionreiche Quizvideos: schwerer, treibender Electro wie „Last Level Pt. 2“. „Displaced“ ist nur noch eine Möglichkeit. Nicht gemocht: düstere, langweilige und Lounge-Musik. Auf Wunsch zwei bis drei Hörproben mit Stimme zur Wahl schicken; nachts allein selbst wählen und Ausweichfassungen mitliefern. Sub-Bass um etwa 8 dB absenken, Musik 19 bis 22 dB unter der Stimme im Sprachband, sanft ducken. Wird es zu laut, die Effekte leiser machen.
- −14 LUFS, FLAC, „mit Musik“ und „nur Effekte“. Geräusche sind echte Aufnahmen und liegen unter der Stimme, kein Geräusch ohne sichtbare Bewegung, wiederkehrende Bewegungen nur an Schlüsselstellen, keine synthetischen Whooshes.
- Quelle Epidemic über `node kit/epidemic.mjs` (`sfx`, `get`, `music`, `call`), Schlüssel nur in `~/.function-secrets/epidemic_key`. Ausweichquelle Soundza (KI-Geräusche dem Nutzer nennen). Dateien nie ins Repository, IDs in `<ordner>/SOUNDS.md`.
- Claude kann nicht hören: Ton messen und mit `earshot` prüfen (Skill „earshot“, seit 02.01.2027; nur zum Prüfen, Geräusche bleiben echte Aufnahmen) und dem Nutzer sagen, dass ihn niemand angehört hat.

## Rendern auf dem PC (GTX 1060)

- Testbilder, Vorschauen und fertige Videos laufen hier, zu Sitzungsbeginn `git pull`. Server `node kit/server.mjs` (Port 8780). Nie zwei Renders zugleich auf der Grafikkarte. Auf Mietkarten nur nach ausdrücklicher Freigabe mit genannten Kosten (`kit/MIETRECHNER.md`). Chats in der Cloud erreichen den PC nicht: 2D dort auf der CPU, 3D über `pc-auftrag.json` oder an den PC-Chat übergeben.
- Einstellungen in `<ordner>/render.json`, zurzeit 50 Bilder/s. Fertig rendern: `TABS=2 JE_BROWSER=2 node kit/render_three.mjs rendern <ordner>`, reine 2D-Filme `TABS=6 JE_BROWSER=1`, Blender-Videos `node render-pc.mjs <ordner>`. Das Ergebnis liegt in `pc-out/<ordner>/` und muss nach `<ordner>/renders/` kopiert werden. Qualität nur über die Variable `CRF` (Vorgabe 14). Vorschau: `node kit/vorschau.mjs <ordner> <aus.mp4> 24 2 2 720`. Endprüfung: `bash kit/film_pruefen.sh <video> <arbeitsordner>` mit `PYTHON` auf Python 3.13 (`$LOCALAPPDATA/Programs/Python/Python313/python.exe`; `python` zeigt in Git Bash auf den Store-Platzhalter). Jedes Bild hängt nur von t ab.
- three 0.170 nicht nebenbei aktualisieren. Zusatz-Bibliotheken und Testseite: `kit/libtest.html`. Skelett und Bewegungen für Figuren: `figuren/quaternius/`. Weiche Schatten und Unschärfe ohne Blender: Mehrfachbelichtung (`steuern_popup/src/szene.js`).
- Blender 5.3 ist erlaubt und installiert (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`, `--background --python`). Higgsfield nur mit vorher genannten Kosten. Remotion und GSAP sind vorhanden. Kein CapCut, keine weiteren Programme vorschlagen.

## Hochladen

- Der Nutzer lädt selbst hoch, oft vom iPhone. Zu jedem fertigen Video einen Eintrag oben in `kit/hochladen.json`, `node kit/hochladen.mjs`, pushen, dann Video, Thumbnail und Texte im Chat schicken, bei Links immer die Länge in Sekunden. Dateien in `00_Hochladen/` höchstens 42 MB (sonst bricht der Download auf dem Handy ab). Ist ein Video online, den Eintrag löschen.
- **Texte** in `<ordner>/social/Texte.md`, jeder in einem eigenen Codeblock: TikTok (kein Titelfeld, der erste Satz ist die Überschrift), Instagram, Facebook, YouTube-Titel und -Beschreibung, angepinnter Kommentar. Kurz: zwei bis drei Sätze (150 bis 300 Zeichen), eine Frage, eine Zeile Quellen mit „Stand: TT.MM.JJJJ“, Hashtags (höchstens 5, YouTube 7 bis 8, #function mitgezählt). Vorlage `afdverbot/social/Texte.md`.
- **Thumbnail „Galerie A“** 1080 × 1920, Wichtiges zwischen y 285 und 1635: warmes Hellgrau, oben links klein das Thema in Großbuchstaben und der Titel in zwei Zeilen, mittig das freigestellte echte Modell aus dem Video mit weichem Schatten, unten mittig „function.“ in Rot #E01E2B (Poppins Medium). Motiv `node thumbs/modell_render.mjs <name>` oder eigenes `thumb.mjs`, Texte in `DATA` in `thumbs/galerie.html`, fertig mit `DIR=motive_modell node thumbs/render_galerie_alle.mjs <name>`. Nie als erstes Bild ins Video.
- Foto-Beiträge (Slides) nur auf Wunsch: 1440 × 1920, `slides/slides.html`, Logo unten mittig in Weiß, Einzelheiten in `CLAUDE_Archiv.md`.

## Schreiben

- Chat, Sprechertexte und Beschreibungen in flüssigem, natürlichem, korrektem Deutsch mit ganzen Sätzen, kurz, ohne Gedankenstrich-Ketten und Stichwort-Fragmente.
- Zu „enthält KI“ ehrlich bleiben: Stimme und Texte sind KI-gestützt, die Bilder sind eigene 3D- und 2D-Animationen.
