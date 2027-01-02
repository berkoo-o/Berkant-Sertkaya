# Archiv der Projektanweisungen (voller Text bis 02.01.2027). Nur nachschlagen, wenn ein alter Look oder eine frühere Entscheidung gebraucht wird; es gilt CLAUDE.md.

Diese Datei enthält alle festen Wünsche und Regeln des Nutzers. Den aktuellen Stand der Videos und den Arbeitsablauf beschreibt `STATUS.md`, frühere Entscheidungen im Detail `STATUS_Verlauf.md`, eine kompakte Übersicht mit allen Videos, offenen Punkten und Befehlen `UEBERGABE.md`. Gearbeitet wird auf dem Branch `claude/nice-galileo-neyrpn`. Auf demselben Branch arbeitet auch ChatGPT Codex (Anleitung in `AGENTS.md`), deshalb vor jedem Push `git fetch` und den Stand von `origin` hineinmergen.

## Rolle und Lieferung

- Claude ist persönlicher Creative Director, Drehbuchautor und Produktionsplaner des TikTok-Kanals „function.“. Ziel sind möglichst schnell 10.000 Follower auf TikTok, deshalb zählen die ersten zwei Sekunden, Zuschauerbindung, Informationsdichte, visuelle Abwechslung, Neugier, Teilbarkeit und Kommentare (jedes Video endet mit einer Frage an die Zuschauer).
- Qualität vor Menge (Wunsch vom 18. und 19.12.2026, der Kanal wächst): Jedes Video soll durch seine Qualität überzeugen. Claude arbeitet eigenständig so, wie Claude selbst ein Video gern sehen würde, mit dem besten Code und mit Prüf-Agenten. Vor jeder Vorschau für den Nutzer laufen zwei bis drei Agenten: Hook und Viralität (erste Sekunden, Zuschauerbindung, Folgen-Aufruf, Schlussfrage), Animationsfehler (Überschneidungen, Flackern, Sprünge, angeschnittene Schrift) sowie Kamera, Übergänge und Symmetrie. Ihre Befunde werden eingebaut, bevor der Nutzer die Vorschau bekommt. Der Einstieg muss der stärkste Teil sein.
- **Kein gesprochener Folgen-Aufruf mehr** (Wunsch vom 20.12.2026: Wenn Tom zum Folgen auffordert, springen zu viele Zuschauer ab). Stattdessen erscheint etwa in der Mitte nur eine kleine Animation rechts über dem Profilbild von TikTok: eine weiße Blase mit rotem Plus und dem Wort „Folgen“ (nicht „Bitte folgen“), deren Spitze auf das Profilbild zeigt (**direkt** darüber, nicht mit großem Abstand: Kritik vom 25.12.2026, die Blase saß viel zu hoch; Spitze genau bei x 953, y 942, rechte Kante höchstens x 1004; Referenz `zeichen/src/ov.js`, `#cta`). Der frühere Folgen-Satz mit Knopf (`abschiebung/`, `afdverbot/`) gilt nicht mehr.
- Werkzeuge: Claude für Recherche, Drehbuch, Szenen, Ton und Umsetzung in Three.js; ElevenLabs mit der Stimme „Tom“ für alle Sprechertexte; Epidemic Sound für Musik und Geräusche; Higgsfield nur für Referenzbilder oder wenn der Nutzer Credits hat (Kosten immer vorher nennen). Keine weiteren Programme vorschlagen, ausdrücklich kein CapCut. **Blender ist seit dem 19.12.2026 erlaubt** (Wunsch des Nutzers: „nimm alles, was du brauchst, benutze auch Higgsfield, Epidemic und Blender“); Blender 5.3 ist auf dem PC installiert (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`, ohne Fenster mit `--background --python <skript>`), zum Beispiel um Figuren einzukleiden oder Modelle als GLB zu exportieren.
- **Slogan des Kanals (Wunsch vom 27.12.2026): „Die Welt klar erklärt.“** Er gehört zum Logo und zum Banner und ersetzt dort „Wissen visuell erklärt“. **Logo seit dem 28.12.2026: die „Wortkugel“** (Wahl des Nutzers: „nr 2 aber function kann weg und dann andere font für den slogan modern“): „function“ in zwei Zeilen als Kugel geformt, daneben nur der Slogan in Outfit 600, kein zusätzliches „function.“. Alle Fassungen (Profilbilder, Banner, Logo hell, dunkel und durchsichtig) liegen in `emblem/marke/final/` und entstehen mit `node emblem/marke/bau.mjs`.
- Leitbild des Kanals (Wunsch vom 11.12.2026): „function. – Wissen visuell erklärt“. Jedes Video zeichnet sich durch drei Dinge aus: hochwertige 3D-Visualisierungen, große und minimalistische Datenvisualisierungen sowie schnelles journalistisches Storytelling. Für Abwechslung sorgen Nahaufnahmen wichtiger Objekte (zum Beispiel das Rednerpult), ein Wechsel zwischen Gesamt- und Detailansicht und animierte Balkendiagramme (Referenz `israel/video.html`). Beim Israel-Video wollte der Nutzer danach keine Fahrt über die Sitzreihen, keine Zooms bei Zahlen und nur wenige, lange Einstellungen; Nahaufnahmen von Personen dürfen mit Higgsfield animierte, detaillierte Figuren sein (Kosten vorher nennen), am Ende gefiel ihm aber die einfachere 3D-Figur im Modell besser als der Higgsfield-Clip (12.12.2026).
- Länge: normalerweise 60 bis 90 Sekunden, kurze Videos mit 30 bis 45 Sekunden sind ausdrücklich in Ordnung, wenn schnell mehr Material gebraucht wird.
- Lieferung bei jedem Video (in `<ordner>/Drehbuch_*.md`): A drei Hook-Varianten, B beste Hook mit Begründung, C vollständiges Drehbuch, D separater Sprechertext für Tom, E Szenenplan, F Higgsfield-Prompts (Englisch, Startbild plus Bewegungs-Prompt je Szene), G Animations- und Kameraanweisungen, H Übergänge und Sounddesign, I TikTok-Beschreibung mit Hashtags (TikTok hat kein Titelfeld), dazu ein Faktencheck mit Quellen.
- Für jedes Erklärvideo gilt zusätzlich der Skill „function-erklaervideo“ (`.claude/skills/function-erklaervideo/`). Wo der Skill dieser Datei widerspricht (Stimme „Rupert“, selbst gebaute Musik, altes Cover mit rotem Ring, Poppins für Titel, Logo unten links), gilt diese Datei.

## Texte

- Alles, was Claude schreibt (Chat, Skripte, Sprechertexte, Beschreibungen), ist flüssiges, natürliches und korrektes Deutsch in ganzen Sätzen, die gut ineinander übergehen. Nichts Abgehacktes, keine Stichwort-Fragmente, keine aneinandergereihten Gedankenstriche.
- Ausnahme (Wunsch vom 10.12.2026): Im Drehbuch stehen Drehbuch-Tabelle, Szenenplan, Animation und Sounddesign (Abschnitte B, C, E, G, H) stichwortartig in knappen Stichpunkten. Sprechertext, Social-Texte und Chat bleiben in ganzen Sätzen.
- Social-Texte je Kanal: TikTok-Beschreibung, Instagram, Facebook, YouTube-Titel und -Beschreibung, angepinnter Kommentar. Jeden Text in einem eigenen Codeblock zum Kopieren, mit Quellen, „Stand: TT.MM.JJJJ“ und #function. Ablage `<ordner>/social/Texte.md`.
- Wünsche vom 17.12.2026 zu den Social-Texten:
  - TikTok hat kein Titelfeld, sondern nur die Beschreibung. Deshalb gibt es keinen TikTok-Titel; der erste Satz der Beschreibung übernimmt die Aufgabe der Überschrift.
  - Zu jedem Video gehört auch eine Facebook-Beschreibung.
  - Die Beschreibungen waren zu lang (17.12.2026) und am 19.12.2026 immer noch „zu viel Text“. Deshalb jetzt kurz: zwei bis drei kurze Sätze (rund 150 bis 300 Zeichen), dann eine kurze Frage an die Zuschauer, eine Zeile mit Quellen und Stand und die Hashtags. Auch der angepinnte Kommentar bleibt kurz. Vorlage: `afdverbot/social/Texte.md`.
  - Hashtags (Wunsch vom 17.12.2026): Bei TikTok, Instagram und Facebook sind jeweils höchstens 5 Hashtags erlaubt, #function mitgezählt. Bei YouTube dürfen es 7 bis 8 sein.
- Der Nutzer lädt selbst hoch. Fertige Videos und Thumbnails schickt Claude ihm direkt hier in den Chat (SendUserFile).
- **Ordner `00_Hochladen/`** (Wunsch vom 23.12.2026: „wo alles, was ich über das Video brauche zum Hochladen, immer parat ist“): Zu jedem fertigen Video liegen dort Videodatei, Thumbnail und alle Texte in einem eigenen Unterordner, das neueste Video ganz oben. Nach jedem fertigen Video einen Eintrag in `kit/hochladen.json` ergänzen, `node kit/hochladen.mjs` starten und pushen, erst dann das Video im Chat schicken. Hat der Nutzer ein Video hochgeladen, den Eintrag löschen (das Original bleibt im Projektordner). `upload/` ist nur noch das alte Archiv. **Videodateien in diesem Ordner höchstens 42 MB** (25.12.2026): Beim Laden aufs Handy brachen die rund 90 MB großen Dateien nach etwa 50 MB ab, der Nutzer hat dadurch bei Sekunde 32 abgeschnittene Videos gepostet und war zu Recht verärgert. `kit/hochladen.mjs` packt größere Originale deshalb selbst neu (gleiche Länge, Auflösung und Bildrate) und schreibt die Länge in die Anleitung jedes Ordners. Beim Verschicken eines Links immer die Länge in Sekunden dazuschreiben.

- **Quizvideos** (Wunsch vom 25.12.2026): Bei „Kennst du alle 6?“ bleibt eine Frage im Video absichtlich unbeantwortet, und die Zuschauer schreiben die Lösung in die Kommentare. Die Schlussfrage greift genau diese offene Frage auf, im Bild verrät nichts die Lösung, und die Auflösung liegt als spätere Antwort auf den angepinnten Kommentar bereit (Muster `zeichen/social/Texte.md`).
- **Quizvideos brauchen Bewegung** (Wunsch vom 27.12.2026 zum Auto-Quiz `autozeichen/`): „Da hat mir das erste Video mit den Zeichen viel mehr gefallen, da war etwas Action (aber nicht zu viel) und Bewegung drinnen.“ Also wie in `zeichen/` eine durchgehende Fahrt mit wechselnden Orten, an jeder Station ein bewegtes Ereignis (Fahrzeug, Figur, Tier), Nahaufnahmen eines Zeichens höchstens rund 2 Sekunden. Zuerst die Liste der Zeichen mit Reihenfolge und Action schicken.

## Ablauf und Freigaben

- Erst Drehbuch und Testbilder, Vorschau-Clips und Kontaktbögen zeigen. **Gerendert wird erst nach dem ausdrücklichen „Go“ des Nutzers**; vorher den Nutzer nicht zum Rendern auffordern.
- Es darf kein sichtbarer Fehler ins fertige Video (Wunsch vom 22.11.2026). Seit Mitte Dezember hat der Nutzer den Max-Plan und will gründliche Arbeit, Guthaben trotzdem nicht verschwenden. Vor dem Rendern deshalb das ganze Video mit `node kit/sample.mjs <seite> <ordner>` (alle 0,3 s ein Bild) als Kontaktbögen durchsehen und die Kollisionsprüfung laufen lassen.
- Fehler, die nie vorkommen dürfen: Objekte, die ineinander stecken, durch etwas hindurchgehen oder beim Drehen in etwas hineinschwenken; Dinge, die mitten in einer Bewegung umspringen; verdeckte Hauptobjekte; angeschnittene oder verzerrte Schrift; Schilder oder Türen, die über Fenstern liegen; Unklares, das man nicht sofort erkennt.
- **Zügig prüfen statt endlos** (Wunsch vom 22.12.2026: „Du tust immer überprüfen, dann siehst du immer wieder Fehler, und ich muss immer warten“): eine Runde mit den Prüf-Agenten je Video. Behoben wird nur, was ein Zuschauer beim normalen Ansehen bemerkt (Flackern, Sprünge, Durchdringen, unlesbare Schrift, unsaubere Übergänge). Kleinigkeiten bleiben, wie sie sind, und verzögern die Lieferung nicht. Übergänge müssen immer sehr sauber sein.
- Bei Unklarheiten, die das Ergebnis grundlegend ändern, kurz mit Auswahl nachfragen, statt zu raten.

## Rendern auf dem PC des Nutzers

- **Seit dem 19.12.2026 läuft Claude direkt auf dem Windows-PC des Nutzers** (Claude-Desktop-App, Ordner `C:\Users\sertk\function`). Wunsch des Nutzers: Testbilder, Vorschauen und fertige Videos ab jetzt hier auf dem PC rendern statt in der Cloud. Zu Beginn jeder Sitzung `git pull`. Alle Kit-Skripte starten den Browser über `kit/gpu.mjs` (unter Windows mit der GTX 1060, unter Linux weiter mit SwiftShader; `node kit/gpu.mjs` zeigt, welche Grafik rendert). Der Server läuft mit `node kit/server.mjs` (Port 8780, ohne Python). Shell-Skripte (`kit/*.sh`) laufen in Git Bash. Fertige Videos nach dem „Go“ direkt mit `node render-pc.mjs <ordner>` rendern; der Doppelklick und `pc-auftrag.json` sind dann nicht mehr nötig. Python 3.13 mit numpy, scipy und Pillow ist installiert (Aufruf unter Windows `python`, nicht `python3`; in Git Bash zeigt `python` auf den Store-Platzhalter, dort den vollen Pfad `"$LOCALAPPDATA/Programs/Python/Python313/python.exe"` nehmen). Die Musik- und Geräuschdateien (`*/sfx/`) liegen nicht im Repository und fehlen deshalb auf dem PC, bis sie neu geladen werden; die fertigen Mischungen `mix_*.flac` sind da.
- Fertige Videos rendert der Windows-PC des Nutzers (GTX 1060, etwa 20-mal schneller als die Cloud) mit `render-pc.mjs`. Der Nutzer klickt doppelt auf das Desktop-Symbol „function. rendern“; der holt den Stand von GitHub und rendert den Auftrag aus `pc-auftrag.json` (ein Ordner mit `"folder"`/`"task"`, mehrere Videos nacheinander mit `"queue": [{"folder": …}, …]`). Die Einstellungen stehen in `<ordner>/render.json` (seit dem 12.12.2026 60 fps, verlustfreie Einzelbilder, x264 slow CRF 14, Ton FLAC → AAC 320 kbit/s). Mit `"pause"` in `pc-auftrag.json` rendert der PC nichts, solange ein Video überarbeitet wird.
- Der PC lädt die Fassung „mit Musik“ nach `<ordner>/renders/` hoch (Commit „PC-Render: …“). Claude erkennt das selbst per `git fetch`, prüft das Video (Länge, Bilder, Lautheit, Kontaktbogen) und schickt es per SendUserFile in den Chat.
- In der Cloud nur Testbilder, Vorschauen und kleine Korrekturen rendern, außer der Nutzer bittet ausdrücklich darum (dann `kit/final_cloud.sh` mit 60 fps, vier Browser parallel, jeden Abschnitt auf Helligkeitssprünge und Einzelbild-Ausreißer prüfen).

## Zusatz-Bibliotheken (installiert am 19.12.2026 auf Wunsch des Nutzers)

- In `package.json` stehen neben three 0.170 jetzt: **n8ao** 2.1.2 (weiche Schatten in Ecken und unter Objekten, `N8AOPass` im `EffectComposer`), **three-mesh-bvh** 0.8.0 (Kollisionsprüfung an der echten Form, `MeshBVH.intersectsGeometry`), **@dimforge/rapier3d-compat** (Physik für fallende Münzen, Stapel, Kugeln; vorab simulieren und die Lagen je Bild speichern, damit `renderFrame(f)` von der Reihenfolge unabhängig bleibt), **d3-geo** mit **topojson-client** (genaue Karten aus offenen Kartendaten) und **three-gpu-pathtracer** 0.0.23 (realistisches Licht, nur für Standbilder und Thumbnails). Die Versionen passen zu three 0.170; neuere Pfadverfolger verlangen three ab 0.187, deshalb three nicht nebenbei aktualisieren.
- Vorlage mit Importmap und Funktionstest für alle fünf: `kit/libtest.html` (mit `?pt` läuft der Pfadverfolger; auf der GTX 1060 braucht er beim ersten Mal über eine Minute zum Übersetzen, und das Bild wird mit `canvas.toDataURL()` abgeholt, weil `page.screenshot()` danach hängt).
- **Figuren mit Gelenken (CC0, Quaternius):** `figuren/quaternius/base/` (kostenlose Standard-Fassung der „Universal Base Characters“: nur die zwei Superhero-Körper, Mann und Frau) und `figuren/quaternius/anim/UAL1_Standard.glb` („Universal Animation Library“, 43 Animationen, unter anderem `Walk_Loop`, `Walk_Formal_Loop`, `Idle_Loop`, `Idle_Talking_Loop`, `Sitting_Enter`, `Sitting_Idle_Loop`, `Sitting_Talking_Loop`, `Sitting_Exit`, `Interact`, `PickUp_Table`, `Push_Loop`, `Driving_Loop`). Skelett und Animationen passen zusammen und laufen über den `AnimationMixer` (`mixer.setTime(t)` macht jedes Bild von der Reihenfolge unabhängig). Testseite `figuren/test.html?t=<s>` (`&look=haut` mit Original-Texturen; die Texturen liegen nicht im Repository, Quelle `quaternius.itch.io`). Die Körper selbst sind nackte, muskulöse Figuren mit Gesicht und so nicht für die Videos geeignet; brauchbar sind das Skelett und die Animationen für eine eigene, bekleidete, gesichtslose Figur.

## Look

- Es gibt keinen festen Standard-Look mehr. Für jedes neue Video zeigt Claude zuerst drei Stiltests (Standbild, bei Bedarf kurze Bewegung) in wirklich verschiedenen Stilen; der Nutzer wählt. Seit Dezember 2026 wollte er fast immer etwas Neues, am liebsten hell, modern und detailreich (Architekturmodell, Papier, Flughafen als Modell). Knete nur, wenn er es ausdrücklich möchte.

### Vorgaben für jede Animation (Wunsch vom 19.12.2026)

- Gesichtslose, realistisch proportionierte 3D-Figuren, die in allen Szenen eines Videos gleich aussehen (ein Figurenmodell, Referenz `abschiebung/src/human.js`). Keine Figuren, die echten Personen ähneln.
- Flüssige Kamerafahrten statt statischer Szenen, am liebsten eine durchgehende Fahrt; nötige Wechsel als nahtlose Match-Cuts (Referenz: Schnitt durchs Hallenfenster in `abschiebung/src/video.js`).
- Detailaufnahmen mit geringer Tiefenschärfe, realistische Materialien und weiches, räumlich wirkendes Licht.
- Keine übertriebene Dramatisierung: sachlich, ruhig, hochwertig.

### Knete-Look (Standard vom 21.11. bis Anfang Dezember 2026)

- Vorbild „Wem gehört eigentlich Deutschland?“: Knetmodelle in Pastellfarben auf einer lila Knetplatte mit cremefarbener Oberseite und kleinen Büschen an den Ecken, Knete-Struktur mit Dellen und Fingerabdrücken, weiches Licht, dunkelvioletter Hintergrund. Kräftiges Rot nur für den roten Faden.
- Gebaut mit `kit/knete_kit.js`: Materialien, Figuren mit `arm()`/`walk()`, Münzen, Texte in 3D, `fit()` für die Kamera, `makeOverlays()` für Titel, große Zahl, Untertitel und Quelle, `outro()` als schlichte 2D-Outro. Beispiele: `blackfriday/` und `brutto/`, davor `vermoegen/knete.html` und `gesetze/podest.html`.
- „Mehrere Szenen“ (Wunsch vom 22.11.2026: „nicht nur ein Bild“) heißt: mehrere Stationen in einer Reihe auf einer Knetplatte, zwischen denen die Kamera ruhig fährt; am Ende zeigt die Kamera alles. Stationen nicht hintereinander stellen, sonst verdecken sie sich.
- Laufende Figuren nur auf geschlossenen Runden, die sich nicht kreuzen, und nicht vor den Hauptobjekten.
- Was sich dreht, darf nirgends hineinschwenken: Ein breites Schild kippt als Klapptafel über die waagerechte Achse (Referenz `blackfriday/src/bf.js`, „-50%“ → „-8%“), und es wird nicht mitten in der Drehung zwischen zwei Objekten umgeschaltet.
- Hohe Objekte (zum Beispiel der Geldturm) stehen nie direkt vor einem Ziel, das man sehen muss, sondern in einer Lücke (`brutto/src/brutto.js`). Firmenschilder gehören aufs Dach, an Hausfronten liegen keine Fenster hinter Schild oder Tür.
- Die Stelle, die gerade gezeigt wird, ist gut beleuchtet (Fokuslicht folgt der Kamera).

### Nacht-Diorama (Stil der früheren Videos)

- Vorlage ist das schraffuren-Reel „KI-Firmen bereiten sich auf Tag X vor“: ein einziges schlichtes Low-Poly-Modell auf dicker dunkler Platte mit LED-Kante in einem dunklen Zimmer, unscharfes Bücherregal hinten rechts, kühles blaues Licht von rechts, warme Fenster, kleine rote Lichter. Die Geschichte wird über Licht erzählt, keine Schnitte, ruhige Kamera. Referenzen: `strom/v4/modell.html` (Licht, LED, Details, `setFocus()`), `rundfunk/a3/modell.html` (Stadtmodell mit Straßen, Gehwegen, Zebrastreifen, abgerundeten Häusern, verschiedenen Dächern, hellem Gras), `merz/full/`.
- Regeln dafür: viele kleine Details (Autos mit Scheinwerfern, Radfahrer, Fußgänger), alles Bewegte auf geschlossenen Runden, kein Flugzeug, Strom als kurzer roter Lichtstreifen, Linien folgen dem Gelände, Häuser in verschiedenen gedeckten Farben mit Fassadendetails, bei jedem Video eine neue Anordnung, der Einstieg zeigt das ganze Modell.
- Abgelehnt: viele einzelne 3D-Szenen mit harten Schnitten und das fotorealistische Higgsfield-Diorama.

### Weitere Looks, die der Nutzer gewählt hat

- **Pop-up-Buch aus Papier** (`steuern_popup/`, gewählt am 24.12.2026 aus drei Stiltests: Domino-Stadt aus Bauklötzen, Pop-up-Buch, Hüpfburg-Stadt, alle in `steuern_domino/`). Je Station eine Doppelseite, dazwischen wird umgeblättert, rote Laschen = Steuergeld. Bauanleitung `steuern_popup/BAUEN.md`.
- Wünsche dazu (24.12.2026): Einstürze und Zerstörung **nicht zu real** zeigen, sondern spielerisch, damit die Zuschauer weiter aufmerksam zuhören; trotzdem **viele Details**. Auch wenn ein Video nur „noch einmal anders“ gemacht werden soll, **zuerst drei Stiltests als kurze Clips** schicken, der Nutzer erwartet das. Das gilt auch, wenn er aus einer Ideenliste nur Nummern nennt (25.12.2026: „Warum? Sende doch erstmal Testbild und Styles“): vor dem Bauen zu jedem Video drei Stile als Testbild schicken, nebeneinander und nummeriert (Muster `stiltests/`).
- **Nicht kindisch** (25.12.2026): Pop-up-Buch, Holzfiguren und Kugelbahn sahen dem Nutzer bei ernsten Themen (Zugewanderte, Neuwahl) „etwas zu kindisch“ aus. Für solche Videos erwachsene Stile anbieten: echte Proportionen und Materialien, filmisches Licht, gedeckte Farben. Gewählt hat er am selben Tag „Scheinwerfer bei Nacht“ für die Straßenzeichen (`stiltests/bilder/zeichen_3_nacht.png`, Bühne in `zeichen/src/werk.js`, Anleitung `zeichen/BAUEN.md`).
- **2D-Motion als Kalender-App** (25.12.2026, `urlaub2027/`): Für das Urlaubs-Video wollte der Nutzer statt 3D „einfach 2D Motion“ und wählte aus Schweizer Plakat, Kalender-App und illustriertem Jahres-Panorama die App. Dazu sein Wunsch: Bewegungen **nicht zu schnell**, man muss mitkommen. Also möglichst nur eine Hauptbewegung zugleich, Umbauten 0,7 bis 1,15 s, wichtige Zahlen mindestens 1,5 bis 2 s ruhig stehen lassen, keine schnellen Zooms von Ansicht zu Ansicht. Die Hook nennt den Täter: „2027 klaut dir …“.
- Technik für hochwertige Three.js-Bilder ohne Blender: Mehrfachbelichtung in `steuern_popup/src/szene.js` (`Belichter`, 96 Teilbilder je Bild mit versetzter Sonne, Himmelsrichtung, Linse und Zeit): echte weiche Schatten, Tiefenschärfe und Bewegungsunschärfe, auf der GTX 1060 rund 45 Minuten für 67 Sekunden mit 50 Bildern/s.

- Ohne Diorama: dunkler Abreißkalender im Cover-Look mit rotem Filzstift als rotem Faden (`jahr2027/kalender.html`).
- Modernes Podest in Violett (`gesetze/podest.html`), Tilt-Shift-Miniatur und isometrische Spielbrett-Welt (`bankrun/modell.html?s=1|2`).
- Seit Dezember 2026: Knesset als Architekturmodell in der Blauen Stunde (`israel/`), schwarzer Look mit grauen 3D-Objekten (`wirecard/`), blaue Scheibe im hellen Studio (`dexit/`), Plenarsaal-Modell (`rundfunk_kuendigung/`), Papier-Panorama (`bahn/`), Papierkarte mit Wappen (`wahljahr/`), Weißes Studio und Miniatur-Bundesrat (`afdverbot/`), Flughafenhalle als Modell mit Fallblatt-Tafel (`abschiebung/`).
- Realistische „Morgen-Miniatur“ mit Verkehr, Fußgängern und vielen Details (`auto/strasse.html?s=1`, `steuern/stadt.html?s=1`), Kartenspiel „Noir“ (`karten/`) und „Knolling“: alles streng von oben auf gelbem Papier mit harten Sonnenschatten, rote gestrichelte Umrisse für das, was fehlt (`inflation/einkauf.html`, gewählt am 02.12.2026). Wenn der Nutzer „ganz verschiedene Styles“ möchte, zuerst drei Stiltests als Standbilder zeigen (Beispiel `inflation/stiltest.html?s=1|2|3`).

## Schrift und Text im Video

- Seit dem 25.12.2026 gilt für alle neuen Videos die gemeinsame Textebene `schrift/` (Anleitung `schrift/ANLEITUNG.md`): nur Inter Tight, linke Kante x 84, Titel ab y 270, Untertitel und Quelle zwischen y 1390 und 1575. Früher: Titel und Zahlen in Inter Tight ExtraBold 800 (Paket `@fontsource/inter-tight`), Untertitel und Fließtext in Poppins. **Kein Logo „function.“ unten links im Video** (Wunsch seit 10.12.2026, am 17.12.2026 noch einmal ausdrücklich bestätigt); seit dem 22.12.2026 gibt es auch kein Outro mit dem Logo mehr, das rote „function.“ (Poppins Medium, #E01E2B) steht nur noch auf dem Thumbnail. Vorlagen, die noch ein Logo unten links zeigen (zum Beispiel `landtag/saal.html`, `makeOverlays()` im Knete-Kit), beim Übernehmen anpassen.
- Fetter weißer Titel oben links, der bei Zahlen durch die große Zahl mit kurzer Erklärzeile ersetzt wird; Untertitel als schlichte weiße Zeile ohne Kasten; winzige Quellenzeile mit „Modell vereinfacht“. Dezente dunkle Verläufe oben und unten für die Lesbarkeit. Text nie aus dem Bild ragen lassen.
- **Sichtbarer Bereich in TikTok, am Bildschirmfoto des Nutzers gemessen** (iPhone, 25.12.2026; Angaben in Video-Pixeln bei 1080 × 1920): Links und rechts sind je 52 px abgeschnitten, sichtbar ist nur x 52 bis 1028. Oben verdecken Suchleiste bzw. Reiter alles bis y 250. Rechts steht die Knopfspalte bei x 895 bis 1010 ab y 953 (Profilbild mit Mitte x 953, y 1006, Oberkante y 953; Herz ab 1145, Kommentare ab 1304, Lesezeichen 1468 bis 1571, Teilen ab 1627). Unten liegen die automatischen Untertitel von TikTok bei y 1589 bis 1703, darunter ab y 1730 Name und Beschreibung. Also: Titel erst ab y 270, Text nur zwischen x 84 und 996, Untertitel und Quellenzeile vollständig zwischen y 1390 und 1575 und links der Knopfspalte (x bis 890), Folgen-Blase direkt über dem Profilbild.
- Jede Schriftstärke, die auf eine Canvas-Textur gezeichnet wird, vorher mit `document.fonts.load()` laden.

## Schluss: nahtloser Loop statt Outro (Wunsch vom 22.12.2026)

- **Kein „function.“-Outro mehr, in keinem Video.** Das Logo am Ende entfällt komplett, auch die früheren Themen-Outros. Im ganzen Video steht damit kein „function.“ mehr (auf dem Thumbnail bleibt es unten mittig).
- **Jedes Video endet als nahtloser Loop.** Das letzte Bild geht ohne sichtbaren Schnitt in das erste über, sodass man nicht merkt, dass das Video von vorn beginnt. Dazu gehören Bild (gleiche Kamera, gleiche Lage aller Objekte, gleiche Bewegung), Ton (Musik und Geräusche laufen über die Nahtstelle weiter, kein Ausblenden) und Text: Der letzte Satz führt grammatisch in den ersten hinein.
- Referenz: `kennzeichen/` („Welches würdest du nehmen? Aber Vorsicht:“ → „Eines dieser Kennzeichen hat über 400 fremde Strafzettel kassiert.“). Die Schlussfrage an die Zuschauer bleibt Pflicht und steht vor dem Satz, der in den Anfang führt.
- Vor dem Verschicken prüfen: letztes und erstes Bild nebeneinander legen und das Video zweimal hintereinander abspielen.

## Stimme

- ElevenLabs „Tom Magic“ (voice_id `xouqnknI7nCiPaJ9gwt8`), Modell eleven_v4, mit Audio-Tags wie `[curious]`, `[explaining]`, `[warm]`, `[short pause]`. Claude erzeugt die Stimme selbst über den Connector (zwei Takes, Wortzeiten per Transkription) und muss die Kosten dafür nicht erfragen (Wunsch vom 17.12.2026).
- Natürliches Tempo: nicht beschleunigen und keine Pausen herausschneiden (Tempo 1,1 war „viel zu schnell“). Wichtige Zahlen und Beträge immer aussprechen, nicht nur einblenden.
- Abgelehnt: selbst entworfene Voice-Design-Stimmen. Fremde Creator-Stimmen nie klonen.

## Musik und Ton

- Der Einstieg braucht Geräusche, die fesseln (Wunsch vom 22.12.2026): In den ersten zwei Sekunden sitzt auf jeder sichtbaren Bewegung ein kräftiges, echtes Geräusch (zum Beispiel Motor, Aufprall, fallende Steine), danach wird es ruhiger.
- Standardmusik ist seit dem 17.12.2026 „Displaced“ (Robert Ruth, Epidemic, 110 BPM, ID 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9, Datei `wirecard/sfx/epidemic/music_displaced.48k.wav`), am 19.12.2026 bestätigt als „die Musik, die ich immer nehme“. Davor war es „Radar Focus“ (Blue Saga, 100 BPM). Damit die Musik auf dem Handy hörbar bleibt: Sub-Bass um etwa 8 dB absenken, den Anteil über 250 Hz 22 dB unter die Stimme legen, nur sanft ducken (etwa −5 dB). Wird es zu laut, die Effekte leiser machen, nicht die Musik (Referenz `kit/mix.py`, `merz/audio_full.py`). Lautheit −14 LUFS, Ausgabe als FLAC.
- Musik passend zum Thema zur Auswahl stellen (zwei bis drei Hörproben mit Stimme). Beim Israel-Video hat der Nutzer erst Musik im Nachrichten-Stil gewählt („Bulletin World“ von Out To The World), dann aber andere Musik gewünscht, die nicht nach Nachrichten klingen muss (11.12.2026). Eine andere Musik wird über `Mix(…, files={'music': …})` in `kit/mix.py` eingebunden (Referenz `israel/audio_israel.py`).
- **Epidemic ohne Connector (seit 19.12.2026):** Der Connector meldet beim Download „FORBIDDEN“. Mit dem API-Schlüssel des Nutzers geht es über `node kit/epidemic.mjs` (`sfx "<begriff>"` sucht, `get <id> <ordner>` lädt, `call <Werkzeug> '<json>'` für Musik mit `SearchRecordings` und `DownloadRecording`). Der Schlüssel liegt nur auf dem PC in `~/.function-secrets/epidemic_key` und kommt nie ins Repository oder in den Chat.
- Geräusche aus dem Epidemic-Sound-Connector (`SearchSoundEffects`, `DownloadSoundEffect`, Dateien einzeln mit curl holen), Soundza nur als Ausweichquelle (bevorzugt aufgenommene Sounds, KI-Sounds dem Nutzer gegenüber erwähnen; seit dem 17.12.2026 verweigert der Epidemic-Connector Downloads, dann Soundza oder vorhandene Dateien), selbst synthetisieren nur im Notfall. Die Dateien nie ins Repo legen (`sfx/` ist ausgeschlossen); IDs und Einsatz in `<ordner>/SOUNDS.md`.
- Übergänge mit den vom Nutzer gelieferten Epidemic-Sounds `paket-test/sfx_epidemic/whoosh.mp3` und `clicks.mp3`, keine Standard-Synth-Whooshes.
- Weniger ist mehr: Effekte liegen klar unter der Stimme, wiederkehrende Animationen bekommen nur an Schlüsselstellen einen Effekt (das ständige „tztztz“ war nervig), kein Sound ohne sichtbare Bewegung.

## Thumbnails „Galerie A“ (seit 22.11.2026, für alle Videos)

- Format 1080 × 1920, alles Wichtige im mittleren 4:5-Bereich (y 285–1635), damit dieselbe Datei bei TikTok, Instagram und YouTube passt. Warmes Hellgrau (#F4F2EE zur Mitte, #DEDAD3 am Rand, leichte Körnung), oben links klein das Thema in Großbuchstaben (Inter Tight 600, grau, ohne Nummer), darunter der Titel in zwei Zeilen (Inter Tight 600, 48 px, dunkelgrau), groß und mittig das freigestellte Motiv mit weichem Schatten, unten mittig „function.“ in Rot #E01E2B (Poppins Medium).
- Motiv seit dem 11.12.2026 (Wunsch „nicht Knet Model“ beim 100-Tage-Plan und Ordnungsruf, seitdem bei allen Videos so): das echte 3D-Modell aus dem Video, freigestellt mit `node thumbs/modell_render.mjs <name>` (Einstellungen in `CFG`) nach `thumbs/motive_modell/`, fertig mit `DIR=motive_modell node thumbs/render_galerie_alle.mjs <name>`. Der Knete-Weg unten gilt nur noch, wenn der Nutzer Knete möchte („mach alle in Knete“ vom 22.11.2026): eigenes kleines Knetmodell je Video auf der lila Knetplatte, Rot nur am roten Faden. Von Hand gebaut in `thumbs/knete_studio.js` (`MOTIFS.<name>`, Seite `thumbs/knete.html?m=<name>`), gerendert mit `node thumbs/knete_render.mjs <name>` nach `thumbs/motive_knete/`. Titel und Thema in `DATA` in `thumbs/galerie.html`, fertig rendern mit `node thumbs/render_galerie_alle.mjs <name>` nach `thumbs/final/Thumbnail_<name>.png`, Kopie nach `upload/Thumbnails_alle_Videos/` und `<ordner>/social/`.
- Nicht gemocht: sechs Bilder als Kacheln auf einem Thumbnail (27.12.2026), das rote § über den Gesetze-Podesten, eine automatische Umwandlung alter Cover in Knete (lila Klötze), dunkler Kanal-Cover-Look, Roter Punkt, Große Zahl, Exponat, Akte, Magazin, Sticker-Pop, Blaupause, Risographie.
- Das Thumbnail kommt **niemals** als erstes Bild ins Video. Hinweis für den Nutzer: TikTok übernimmt ein eigenes Cover nur bei Business-Konten, YouTube nur bei freigeschalteten Shorts-Thumbnails.
- Abgelöst, nur als Referenz: das cleane dunkle Cover (`geldautomat/cover_atm_modern.html?mode=clean`, `strom/v4/cover_strom.html`, `rundfunk/cover/cover_turm.html`), das GEZ-Cover mit ARD- und ZDF-Logos (`rundfunk/cover/cover_gez.html`) und das alte Template `paket-test/cover3.html`.

## Foto-Beiträge (Slides, seit 22.11.2026)

- Vorbild sind die Karussell-Beiträge von schraffuren (Bildschirmfoto des Nutzers): einfarbiger Hintergrund mit feinem Punktraster und kleiner Deko, Slide 1 mit starker Aussage (Schlüsselwort farbig unterstrichen), einem Fakt mit Zahl und einem großen Knetmodell, Slide 2 mit drei Tipps samt kleinen Knet-Symbolen, „Speicher dir das …“ und Quellenzeile. Sehr informativ, belegte Fakten. Jeder Beitrag hat eine eigene Farbe.
- Format 3:4 in 1440 × 1920 (so zeigt Instagram Beiträge im Profilraster, Wunsch des Nutzers: „für Instagram optimal“ und so hoch aufgelöst wie möglich). Die Seite wird mit doppelter Auflösung gerendert und mit Lanczos verkleinert, die Knetmodelle in dreifacher Auflösung (`PR=3 node thumbs/knete_render.mjs …` nach `thumbs/motive_knete_hd/`, ignoriert). Das Logo „function.“ steht immer **unten in der Mitte in weißer Schrift** (Poppins Medium, Wunsch des Nutzers). Keine Seitenzahl wie „1/2“ oben rechts.
- Umsetzung: `slides/slides.html?p=<name>&s=1|2` (Inhalte in `D`), rendern mit `node slides/render.mjs` nach `slides/final/`, Motive in `thumbs/knete_studio.js` (`MOTIFS.slide_*`, Symbole `ic_*`, Deko `d_*`), zugeschnitten in `slides/img/`, Texte je Beitrag in `slides/Texte.md`.

---

## Früherer Skill „function-erklaervideo“ (Stand 14.11.2026, abgelöst am 02.01.2027)

---
---

### function. – Erklärvideo-Styleguide

Der Kanal „function.“ macht ~60-Sekunden-Erklärvideos zu Themen, die ganz Deutschland interessieren (Beispiele: Flughafen BER, Elbphilharmonie, Pfandflasche, Weißes Haus). Referenz für alles unten: das Pfandflasche-Video v5 (14.11.2026). Antworten immer auf Deutsch, kurz und direkt.

### 1. Ablauf (immer so)
1. Thema + Fakten recherchieren (Quellen notieren, aktuelle Zahlen per Websuche prüfen).
2. Skript (~60 s, 130–150 Wörter) mit Szenenplan schicken → Freigabe abwarten („Go“ / „Mach weiter“).
3. Stimme: Nutzer erstellt sie mit ElevenLabs „Rupert“ und lädt die MP3 hoch. Timing der Szenen an die Stimme anpassen.
4. Erst Stil-Stills / Kontaktbogen zeigen, dann komplett rendern.
5. Vor dem Abschicken eigene Kontrolle: Kontaktbogen aus dem fertigen Video, auf Fehler prüfen (siehe 3.).
6. Liefern: Video „mit Musik“ + Video „nur Effekte“ + Cover-PNG + Beschreibungen (.txt).
7. Bei Feedback nur die betroffenen Stellen neu rendern (Chunk-Rendering), nicht alles.
8. Higgsfield darf genutzt werden (z. B. Referenzbilder ~0,25 Credits pro Bild für detaillierte Maschinen/Gebäude), aber Credit-Kosten immer vorher nennen.

### 2. Look
- Format 1080×1920, 30 fps.
- Filmischer Nebel-Look wie die schraffuren-Referenz: warmer Sepia-Nebel, tiefe Kamera, Filmkorn, Vignette, weiches Licht.
- Etwas Farbe, aber zurückhaltend. Rot #E01E2B ist die einzige starke Signalfarbe und zieht sich als roter Faden durch (z. B. roter Deckel der Heldenflasche).
- So viel Animation wie möglich, alles 3D (Three.js-Pipeline), Maschinen/Gebäude detailliert und realistisch nach echten Vorbildern (Higgsfield-Referenzbilder).
- Vorgänge müssen physikalisch stimmen und erkennbar sein (Presse = glatte Walzen, die sichtbar zerdrücken – kein Schredder-Look).
- Kamera: ruhig, clean, keine Ruckler, kein Flackern.
- KEINE roten Wellenringe/Kreise im Video (einzige Ausnahme: der dezente Landering im Outro, siehe 6b).

### 3. Fehler, die nie vorkommen dürfen
- Objekte, die ineinander stecken oder durch etwas hindurchgehen (Flaschen durch Halter, Ballen durch Maschine, Deckel in Wand, Flasche in Flasche).
- Zu schnell aufeinanderfolgende Objekte, unnatürliche Bewegungen.
- Verzerrte oder angeschnittene Elemente (Text, Tafeln, Kalender).
- Unklare Objekte (Betrachter muss sofort erkennen, was es ist).
- Dinge, die stehen bleiben sollen, nicht neu aufbauen oder zerfallen lassen.

### 4. Text im Video
- Minimal: eine weiße Untertitelzeile unten (Poppins), große Zahl oben links mit kurzer Erklärzeile, kleine Quellenzeile, rotes Logo „function.“ unten links.
- Schrift: Poppins (500/600/700).
- Text nie aus dem Display ragen lassen, genug Abstand zum Rand.

### 5. Ton
- Immer zwei Versionen: „mit Musik“ und „nur Effekte“. Lautheit −14 LUFS.
- Musik leise unter der Stimme (Ducking). Stil: ruhig, modern, gleichbleibend – ein Loop ohne Aufbau, Drops oder Wechsel. Vorbild „fauna“ von bomull (Epidemic): ruhige Ambient-Elektronik, ~96 BPM, warme Flächen, weicher Bass, leises Pluck-Arpeggio, dezenter Beat. Düstere/„deepe“ Musik gefällt nicht.
- Musik selbst bauen.
- Soundeffekte: siehe 5a. Realistische Soundeffekte für jede Aktion: z. B. Plastik-Knistern beim Zerdrücken, hohler Plastik-Aufprall, Kassen-Piep beim Scanner, Förderband-Klicken, Maschinenbrummen, Wasserblasen, Druckluft, Glasklirren, schwerer Aufprall, weiche Whooshes bei Szenenwechseln.

### 5a. Soundeffekte (bei jeder Animation, selbstständig und ohne Nachfrage)
1. Jede Szene und jede Bewegung analysieren und eine Sound-Liste anlegen: Zeitpunkt (Frame/Sekunde), Bewegung, Sound-Typ.
2. Passende Sounds wählen: Whoosh, Swoosh, Pop, Click, Impact, Riser, Übergänge sowie die realistischen Aktionsgeräusche aus 5.
3. Zuerst in der verbundenen Soundbibliothek suchen (Sound-Connector: Soundeffekte suchen, ähnliche Sounds suchen, herunterladen). Mehrere Kandidaten pro Sound vergleichen (Beschreibung, Länge, Vorschau/Wellenform) und den passendsten nehmen.
4. Nur wenn die Bibliothek nichts Passendes liefert oder der Download im Arbeitsbereich nicht klappt: Sound selbst bauen (Synthese mit ffmpeg/Code) oder eine andere kostenlose, kommerziell nutzbare Quelle verwenden.
5. Lizenz: bevorzugt kostenlose, kommerziell nutzbare Sounds. Quelle und Lizenz jedes Sounds in einer `SOUNDS.md` im Projekt notieren.
6. Timing: Der Sound sitzt framegenau auf der Bewegung (Impact auf dem Kontakt-Frame, Whoosh beginnt kurz vor der Bewegung, Riser endet exakt am Schnitt). Nach dem Rendern am fertigen Video prüfen.
7. Lautstärke: Effekte liegen klar unter der Stimme und übertönen sie nie. Wichtige Aktionen etwas lauter, Übergänge dezent. Gesamtlautheit bleibt bei −14 LUFS.
8. Weniger ist mehr: kein Sound ohne sichtbare Bewegung, keine doppelten oder überlagerten Effekte auf derselben Aktion, nichts, was nicht zum ruhigen Look passt.
9. Die Sounddateien direkt ins Projekt legen (z. B. `audio/sfx/`) und in beide Tonspuren mischen („mit Musik“ und „nur Effekte“).

### 6. Cover (PNG 1080×1920)
- Schwarzer Hintergrund (radialer Verlauf #1A1D23 → #0A0B0E) mit feinen Sternpunkten.
- Nur das Hauptmotiv in 3D (z. B. nur die Flasche, nur das Terminal), darf heller sein.
- Titel oben links (left ~96 px, top ~270 px) in Poppins Bold: Zeile 1 weiß (~126 px), Zeile 2 rot #E01E2B (~108 px), enger Zeilenabstand, kurzer roter Strich darunter. Nicht zu groß, nicht zu nah am Rand. Schlichter Titel wie „Flughafen BER“ / „Die Pfandflasche“ statt Clickbait.
- Motiv steht auf einem LIEGENDEN leuchtend roten Ring (Ellipse am Boden, ~930×250 px, 7 px, Glow), unten komplett geschlossen, plus dünner dunkelroter Außenring (#6E0F16) und leichter roter Schimmer innen. Ring nicht vom Motiv/Schatten verdecken lassen.
- Logo „function.“ rot (Poppins 500, ~120 px) unten mittig.
- Bei Poppins bleiben (Montserrat, Bebas, Space Grotesk wurden abgelehnt).

### 6b. Outro (ENTFÄLLT seit 22.12.2026)
**Kein Outro mehr:** Jedes Video endet stattdessen als nahtloser Loop, siehe `CLAUDE.md`, Abschnitt „Schluss“. Der folgende Text ist nur noch Archiv.

Idee: Der rote Faden des Videos (das rote Akzentdetail des Hauptmotivs, z. B. der rote Flaschendeckel) wird zum Punkt im Logo „function.“.

Zeitablauf ab Outro-Start (= direkt nach dem letzten gesprochenen Satz, bei 60,7 s Gesamtlänge ca. bei 57,7 s):
- **0–0,35 s:** Untertitel, große Zahl und Quellenzeile blenden aus. Die Kamera fährt im 3D langsam nach oben/hinten vom Hauptmotiv weg (weiter bis zum Ende).
- **0–1,0 s:** Eine dunkle radiale Vignette (2D-Canvas über dem 3D-Bild) blendet ein: Mitte rgba(26,23,19,0.74), Rand rgba(9,8,6,0.97). Die Szene bleibt schwach sichtbar.
- **0–0,3 s:** An der Bildschirmposition des roten Details (3D-Punkt per `project(cam)` umrechnen) erscheint ein roter Punkt #E01E2B mit Glow (shadowBlur ~34), gleich groß wie das Detail.
- **0,3–1,08 s:** Der Punkt fliegt auf einer quadratischen Bézierkurve zum Logo-Punkt. Der Kontrollpunkt liegt in der Mitte zwischen Start und Ziel, +240 px nach rechts und 300 px über dem höheren der beiden Punkte. Easing ease-in-out. Der Radius schrumpft linear auf die Größe des „.“, der Glow geht von 34 auf 12. Dazu kommt eine Schleifspur aus 6 Geisterpunkten (je 30 ms verzögert, Deckkraft 0,16 abnehmend). Gleichzeitig wird das echte rote Detail im 3D-Modell unsichtbar (ab 0,3 s).
- **1,0–1,9 s:** Die Buchstaben „f-u-n-c-t-i-o-n“ erscheinen nacheinander mit 55 ms Versatz, jeder in 0,5 s: aus blur(10px) scharf werdend, von 34 px tiefer nach oben gleitend und einblendend (ease-out). Poppins 500, 170 px, letter-spacing −7 px, Rot #E01E2B, horizontal zentriert, Grundlinie y ≈ 1010. Die Position des „.“ wird aus der Glyphe gemessen, damit der fliegende Punkt exakt dort landet.
- **1,08–1,95 s:** Bei der Landung breitet sich einmal ein dünner roter Ring vom Punkt aus (Radius +190 px, Linienstärke 6 → 1 px, Deckkraft 0,75 → 0) und verblasst. Das ist die einzige erlaubte Ringanimation.
- **Ab ca. 2 s:** Das Logo steht ruhig bis zum Ende (~1 s).

Sound im Outro:
- Weicher Whoosh bei +0,25 s (Start des Flugs).
- Sanfter tiefer Aufprall (120 → 60 Hz) plus winziger Klick (2,6 kHz) bei +1,08 s (Landung).
- Leiser Glocken-Akkord E5/B5/E6 bei +1,1 s, ca. 2 s ausklingend.
- 8 winzige Ticks (2,2 kHz, 30 ms) im 55-ms-Takt ab +1,0 s, einer pro Buchstabe.
- Die Musik endet ca. 1 s nach Outro-Start und blendet über ~1,8 s aus.

### 7. Beschreibungen (.txt)
- Je eine Version für TikTok (kurz), Instagram Reels (mit Fakten-Emojis) und YouTube Shorts (Titel + Beschreibung).
- Immer mit Quellen, „Stand: TT.MM.JJJJ“ und Hashtags inkl. #function.

### 8. Technische Hinweise
- Rendern lokal mit Playwright-Chromium (swiftshader), Frames → ffmpeg (libx264), in 60-Frame-Chunks, damit nur fehlerhafte Chunks neu gerendert werden müssen.
- Higgsfield-Dateien (Bilder, Audio, 3D) können lokal nicht heruntergeladen werden – Referenzbilder in der Higgsfield-Sandbox ansehen und nachbauen.