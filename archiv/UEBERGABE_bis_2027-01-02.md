# Übergabe: function. (Stand 27.12.2026)

Diese Datei fasst auf einen Blick zusammen, was du für deine Videos brauchst: wo alles liegt, wie ein Video entsteht, welche Regeln gelten, welche Videos fertig sind und was als Nächstes ansteht. Sie ist für dich gedacht und für jede neue Claude-Sitzung, die ohne Vorwissen weitermachen soll.

**Die Rangfolge der Dateien:**
- **`CLAUDE.md`:** die festen Regeln. Sie gelten immer und gehen allem anderen vor.
- **Diese Datei:** die kompakte Übersicht.
- **`STATUS.md`:** die ausführlichen Notizen zu jedem Video.
- **`STATUS_Verlauf.md`:** das Protokoll früherer Entscheidungen.

---

## Kurzfassung für den nächsten Chat (25.12.2026)

**Zuerst**
- Branch `claude/nice-galileo-neyrpn`. `CLAUDE.md` lesen (feste Regeln, geht allem vor), dann diese Kurzfassung. `STATUS.md` nur für Einzelheiten zu einem Video.
- Auf dem Branch arbeiten auch der PC und Codex: vor jedem Push `git fetch` und den Stand von `origin` hineinmergen. Das Repository ist **öffentlich**: keine Schlüssel, keine privaten Daten, keine Musik- und Geräuschdateien (`sfx/`).

**Wo der Chat läuft**
- **Am besten auf dem PC** (Claude-App, neuer Chat im Ordner `C:\Users\sertk\function`, vor der ersten Nachricht den PC statt der Cloud auswählen). Dort rendert Claude selbst mit `node render-pc.mjs <ordner>`.
- Ein Cloud-Chat erreicht den PC nicht (am 21. und 22.12.2026 versucht). Dann den Auftrag in `pc-auftrag.json` eintragen und pushen, der Nutzer klickt doppelt auf „function. rendern“. Bleibt das Fenster offen, startet es neue Aufträge von selbst.
- **Bilddienst anhalten, bevor etwas Großes rendert:** `touch kit/.bilddienst_pause` lässt Testbilder warten; dann den Dienst (Port 8781) beenden, rendern, danach `node kit/bilddienst.mjs` neu starten und die Datei löschen. So streiten sich Testbilder und Render nicht um die Grafikkarte.
- **Logo „Wortkugel“ (28.12.2026, vom Nutzer gewählt):** „function“ als Kugel, daneben nur der Slogan „Die Welt klar erklärt.“ in Outfit 600. Profilbilder, Banner für TikTok und YouTube und alle Logo-Fassungen liegen in `emblem/marke/final/`, neu bauen mit `node emblem/marke/bau.mjs`. Das Kachel-Thumbnail vom 27.12. gefiel dem Nutzer nicht, das alte Banner in `banner/` ist damit abgelöst.
- **In Arbeit auf dem PC seit 02.01.2027: Führerschein-Quiz „Dein Führerschein verpetzt dich“ (`fuehrerschein/`).** Der Nutzer hat im PC-Chat den Stil 2D-Motion gewählt, dazu neuer Einstieg, andere Musik, 52,36 s. Bauanleitung `fuehrerschein/BAUEN.md`, Text und Fakten `fuehrerschein/Drehbuch_Fuehrerschein.md`. **Im Cloud-Chat bitte nicht parallel bauen.**
- **Fertig am 02.01.2027: „Das ändert sich 2027“ `aendert2027/` (56,72 s, 2836 Bilder bei 50 Bildern/s, 2D-Motion im Look einer Banking-App, nahtloser Loop), liegt in `00_Hochladen/0000000000_Das_aendert_sich_2027/`.** Am besten vor dem 6. Januar hochladen.
- **Fertig am 01.01.2027: Silvester-Bilanz `silvester_bilanz/` („1 Böller = 1 verletzte Einsatzkraft“, 52,36 s, 2618 Bilder bei 50 Bildern/s, Blender, nahtloser Loop), liegt in `00_Hochladen/000000000_Silvester_1_Boeller_1_Verletzter/`.** Stil 4 „Der Morgen danach“ (Wahl des Nutzers: „Nimm das mit den Böllern“): eine Straße im Morgennebel, 77 Böller fallen und stapeln sich nach Orten, danach Feuerwehr, 409 Handschellen, zwei Grablichter, zwei Kinderhandschuhe und der Vergleich mit dem Vorjahr. Zeitplan `blender/plan.py`, Szene `blender/film.py`, Text `ov.html`, Ton `ton.py` (Musik „Displaced“), Ablauf für den Mietrechner `miete.sh`. Die Zahl 77 ist selbst aus fünf Orten zusammengezählt und vorläufig.
- **Fertig am 01.01.2027: Jahresrückblick `rueckblick2026/` mit direkten Übergängen (87,28 s, 50 Bilder/s, 4364 Bilder), Datei `renders/Rueckblick_2026_direkte_Uebergaenge.mp4`, liegt in `00_Hochladen/00000000_Das_ist_2026_alles_passiert/`.** Die Hochhauswand mit den zwölf Fenstern gefiel dem Nutzer nicht („dieser Kalender am Anfang, das Animierte, diesen Stil“), auch keine andere Zwischenwelt: „kannst du nicht eine direkte Übergabe machen … Einfach so von einem zu den anderen, aber ein schöner Übergang“. Jeder Monatswechsel hat jetzt einen eigenen Anschluss im Bild (Kerze → Sonne, Sonne → Pokal, Kuppel → Kuppel usw.), Einstieg und Schluss sind ein Flug durch das Jahr als nahtlose Schleife. Monatsszenen, Fotos, Stimme, Timmy-Zeile, Musik „Aero“ und Texte sind geblieben. Liste, Maßstab und Technik in `blender/UEBERGAENGE.md` (`blender/ue01.py` bis `ue13.py`, `direkt.py`, `ueb.py`), Rechnen mit `ue_rechnen.py` bzw. `ue_miete.sh`, Einsetzen mit `zusammen.py`. Neues Thumbnail aus `blender/thumb_gruppe.py` (Pokal, Wal, Kapitol, Thermometer).
- **Frühere Fassung mit der Hochhauswand (abgelöst, nicht hochladen): „Das ist 2026 alles passiert“ (`rueckblick2026/`, 31.12.2026, 85,1 s, 50 Bilder/s, Blender).** Stil 1 „Nachtfassade“: ein Hochhaus mit zwölf Fenstern, jeder Monat ein bewegtes Modell, eine durchgehende Kamerafahrt, vier echte Fotos (US-Luftwaffe, Roy Zuo CC BY-SA 4.0, NASA, NASA/Bill Ingalls). Zeitplan in `blender/filmplan.py`, Szene in `blender/film.py`, Fotos und Blenden in `blender/montage.py`, Text in `ov.html`, Ton in `ton.py`, Auftrag schreiben mit `python3 auftrag.py`. Fertiges Video in `rueckblick2026/renders/` und mit Thumbnail und Texten in `00_Hochladen/00000000_Das_ist_2026_alles_passiert/`. Gerechnet auf einer gemieteten Grafikkarte, die Freigabe galt nur für dieses Video (Einzelheiten in `kit/MIETRECHNER.md`). Zum Hochladen liegt seit dem Abend des 31.12. auf Wunsch des Nutzers die Fassung mit der Liedzeile „Er hat sich das nicht ausgesucht“ bei Timmy bereit (`renders/Rueckblick_2026_neue_Musik.mp4`, 87,3 s, eine Taktpause nach „Ostsee.“, siehe `SOUNDS.md`); ohne Song: `renders/Rueckblick_2026_mit_Musik.mp4`. **Musik seit dem späten Abend „Aero“ (Trevor Kowalski, 107 BPM) statt „Displaced“**, an ausgewählten Stellen lauter (Wunsch des Nutzers); Datei zum Hochladen `renders/Rueckblick_2026_neue_Musik.mp4` (87,28 s), Einzelheiten in `rueckblick2026/SOUNDS.md`. Andere Musik nur neu mischen (`ton.py --musik=…`) und mit dem Bild zusammensetzen, das Bild wird dafür nicht neu gerechnet.
- **Fertig: „Kennst du alle 6 Zeichen auf deinem Feuerwerk?“ (`feuerwerk/`, Quiz Teil 3, 28.12.2026, 58,9 s, 50 Bilder/s, −14 LUFS, nahtlose Schleife).** Nachtflug durch eine verschneite Stadt mit Hochhäusern und Turm, NEM bleibt offen, Musik „Last Level Pt. 2“. Muss am 29.12.2026 online sein, am 30.12. folgt die Auflösung im angepinnten Kommentar. Render mit `TABS=2 JE_BROWSER=2 node kit/render_three.mjs rendern feuerwerk` in rund 65 Minuten, Thumbnail-Motiv mit `node feuerwerk/thumb.mjs`. Anleitung `feuerwerk/BAUEN.md`.
- **In Arbeit: Kuba-Video in hochwertigem 3D (`kuba2/`, 28.12.2026).** Der erste 3D-Versuch `kuba3d/` sah dem Nutzer „zu billig“ aus. Die neue Fassung steht auf der Technik von „32 Fahnen“: `kuba2/bauen.py` erzeugt `src/kern.js`, `src/wolken.js` und `src/feuer.js` aus den Originalen (Nacht, Mond, Blitze unter der Wolkendecke), diese drei nie von Hand ändern. Eigene Szenen: `luft.js` (F-35 über den Wolken, Abwurf, Verband), `kai.js` (Hafen, Einschläge, Hologramme, Startfahrzeuge), `tisch.js` (Karten), `haus.js` (Wohnhaus), `f35.js`, `boden.js` (nasser Kai mit Spiegelung). Stimme, Zeiten und Textebene wie in `kuba/`. Bildbogen: `node kuba2/film.mjs <aus.jpg> "t1,t2,…" 6 300 5`. Gerendert wird erst nach dem „Go“.
- **Fertig: „Die USA haben Kuba bombardiert“ (`kuba/`, 28.12.2026, 45,8 s, 2D-Lagekarte aus `world-atlas`, −14 LUFS, nahtlose Schleife).** Nachricht vom selben Tag, deshalb ohne Stiltests, Faktencheck im Drehbuch. Die Karte in `kuba/src/karte.js` ist für weitere Nachrichten-Videos wiederverwendbar. Render mit `TABS=6 JE_BROWSER=1` in rund 20 Minuten.
- **Fertig: „Kennst du alle 6 Zeichen?“, Teil 2 (`zeichen3/`, 27.12.2026, 56,7 s, 50 Bilder/s, −14 LUFS, nahtlose Schleife).** Nachtfahrt mit viel Bewegung (Panzer, Nebel, Laster mit A, Reh, Baustelle, Hubschrauber), Modelle aus Blender in `zeichen3/modelle/`. Die erste Vorschau fand der Nutzer „ok aber auch nicht so geil die Kameraführung und wenig Action“, danach wurden Kamera und Action komplett umgebaut (`zeichen3/UMBAU.md`), dazu sagte er „Perfekt kannst du rendern“. Das A bleibt im Video offen, die Auflösung für die Kommentare steht in `zeichen3/social/Texte.md`. Upload-Ordner `00_Hochladen/0000_Sechs_Zeichen_Teil_2`. Testbilder: erst `node kit/bilddienst.mjs`, dann `node zeichen3/film.mjs` (Anleitung `zeichen3/BAUEN.md`). **Musik seit dem 28.12.2026:** Der Nutzer wollte „mehr Action“ und hat aus drei Fassungen „Last Level Pt. 2“ (Heyson, 115 BPM) gewählt; nur die Tonspur wurde getauscht (`python zeichen3/audio_zeichen3.py --musik=lastlevel`).
- **Fertig: „Kennst du alle 6 Zeichen an deinem Auto?“ (`autozeichen/`, 27.12.2026).** Teil 2 des viralen Zeichen-Quiz, Nachtfahrt an einer verschneiten Tankstelle in Three.js, rotes Auto in Blender gebaut (`blender/wagen.py` → `modelle/wagen.glb`), 61,1 s, 50 Bilder/s, −14 LUFS, nahtloser Loop. Zeichen 6 (Pfeil neben der Zapfsäule) bleibt offen, die Auflösung liegt in `social/Texte.md`. Endrender auf dem PC in 53 Minuten.
- **Fertig: „Silvester will dir deinen Resturlaub klauen“ (`resturlaub/`, 28.12.2026, 48,0 s).** Kalender-App wie beim Urlaubs-Video, liegt in `00_Hochladen/00000_Resturlaub`. Muss vor Silvester online sein.
- **Fertig: „2027 klaut dir vier Feiertage“ (`urlaub2027/`, 25.12.2026, PC-Chat).** Reine 2D-Animation als Kalender-App, 63,3 s, −14 LUFS, nahtloser Loop. Der Nutzer hat drei 3D-Stile (Strand, Tresor, Ermittlerwand) zugunsten von „einfach 2D Motion“ abgelehnt und aus drei 2D-Stilen die Kalender-App gewählt, mit anderem Einstieg und ruhigeren Bewegungen. Aufbau und Befehle in `urlaub2027/Drehbuch_Urlaub_2027.md` (Abschnitt E bis H). Der Ordner in `00_Hochladen` heißt `0_Urlaub_2027`, damit die übrigen Nummern und Links gleich bleiben. **Schneller rendern auf dem PC:** `TABS=6 JE_BROWSER=1 node kit/render_three.mjs rendern <ordner>` schafft bei 2D rund 10- bis 14-mal so viele Bilder wie `render-pc.mjs` (getrennte Browser, das PNG-Packen läuft sonst nur auf einem Kern).
- **Vier Videos fertig am 25.12.2026 (PC-Chat), alle in Three.js, mit der gemeinsamen Textebene `schrift/`, −14 LUFS, nahtloser Loop:**
  - `zeichen/` „Geheime Zeichen auf der Straße“ (Scheinwerfer bei Nacht, 63,3 s). Quiz: Zeichen 3 bleibt offen, die Auflösung steht in `zeichen/social/Texte.md` und gehört etwa einen Tag nach dem Hochladen unter den angepinnten Kommentar. Die Stimme hat der Nutzer beanstandet („passt manchmal nicht“, Grund: einzeln nachgesprochene Sätze klangen anders), sie wurde komplett in einem Stück neu aufgenommen und mit `zeichen/stimme_neu.py` ohne neuen Render auf die Bildzeiten gesetzt.
  - `neuwahl/` „Wenn heute Bundestagswahl wäre“ (Plenarsaal, 63,3 s) und `neuwahl_studio/` dieselbe Geschichte im schwarzen Studio. Beide nicht am selben Tag auf demselben Kanal hochladen.
  - `zugewandert/` „Deutschland ohne Zugewanderte“ (Leere Garderobe, 61,1 s).
  - Lehre für neue Aufnahmen: Einzelne Sätze nicht nachsprechen lassen, sondern immer den ganzen Text neu aufnehmen. Erfahrungen mit dem Mietrechner (zwei Videos für 0,77 $) in `kit/MIETRECHNER.md`, Prüfrunde als Vorlage in `kit/film_pruefen.workflow.js`.
- **Fertig: „Deutschland ohne Steuern“ als Pop-up-Buch (`steuern_popup/`, 24.12.2026, PC-Chat).** Zweite Fassung desselben Videos ohne Blender (Three.js), gleicher Text, gleiche Stimme. Neun Doppelseiten mit Umblättern, am Schluss blättert das Buch zurück (nahtloser Loop). Bauanleitung `BAUEN.md`, Drehbuch `Drehbuch_popup.md`, Ton `ereignisse.mjs` → `audio_popup.py`, Render `node render-pc.mjs steuern_popup`. Die beiden nicht gewählten Stiltests (Domino-Stadt, Hüpfburg-Stadt) liegen lauffähig in `steuern_domino/`.
- **Fertig: „Was wäre, wenn Deutschland keine Steuern mehr hätte?“ (`ohnesteuern/`, 24.12.2026, PC-Chat).** Blender-Miniaturstadt, in der sechs Gebäude einstürzen (Theater, Feuerwehr, Schule, Polizei, Rathaus; das Krankenhaus bleibt stehen). 67,6 s, 50 Bilder pro Sekunde, 1080 × 1920 (3D in 810 × 1440), −14 LUFS, Loop passt, `kit/bildpruefung.py` ohne Ausreißer. Gerendert auf einem Mietrechner in 62 Minuten, geschickt um 19:10 Uhr. Datei in `ohnesteuern/renders/` und `00_Hochladen/1_Deutschland_ohne_Steuern/`, Drehbuch mit Quellen in `Drehbuch_ohnesteuern.md`, Bauanleitung und Erfahrungen in `blender/BAUEN.md` und `blender/STADT.md`. Die Gebäude und Einstürze lassen sich für andere Videos wiederverwenden.
- **Der Nutzer nimmt das Kassenband, mit der Musik „fauna“ (24.12.2026).** Er hat „fauna“ (bomull) nach Hörproben selbst gewählt; den Lounge-Titel „Hanso“ hat er abgelehnt, die Musik wollte er etwas leiser. IDs und Mischung in `symbole/SOUNDS.md`. Bildspur, Stimme und Geräusche sind unverändert, nur der Ton wurde getauscht (kein neuer Render). Datei in `symbole/renders/` und `00_Hochladen/4_Symbole_auf_Verpackungen/`. Die Kühlschrank-Fassung wird nicht gebraucht.
- **Kassenband fertig und geschickt (23.12.2026, 13:30 Uhr, im Cloud-Chat).** Der PC-Render hatte drei Einzelbilder, in denen das Licht auf den Produkten ausging (Bilder 489, 779 und 1069, also 9,78, 15,58 und 21,38 s, jeweils 0,03 s nach Stationsbeginn). Der Fehler steckt in der Szene `V1` (in der Cloud mit Bild 779 nachgestellt, Ursache noch nicht gefunden). Repariert mit `kit/bildfix.py`; die Datei in `symbole/renders/` ist die reparierte Fassung. **Den Kühlschrank vor dem Verschicken genauso prüfen:** `python kit/bildpruefung.py <video>`, Ausreißer über 1 mit `python kit/bildfix.py <ein> <aus> <Bilder>` ersetzen. Kassenband nicht noch einmal rendern.
- **Kühlschrank fertig und geschickt (23.12.2026, 21:15 Uhr, im PC-Chat).** Alle 2.836 Bilder geprüft, kein Lichtaussetzer, `kit/bildpruefung.py` ohne Ausreißer über 1, 56,7 s, −14,1 LUFS, Loop passt. Datei in `symbole_kuehlschrank/renders/`. Nicht noch einmal rendern. Einzige Auffälligkeit: Tom sagt am Schluss „Küchenschrank“, zu sehen ist ein Kühlschrank (derselbe Sprechertext wie beim Kassenband).
- **Nie zwei Render gleichzeitig.** Beide Symbole-Videos sind fertig, die Grafikkarte des PCs ist seit dem 23.12.2026, 21:10 Uhr wieder frei. Vor jedem neuen Render trotzdem prüfen, ob schon einer läuft.

**So arbeitet der Nutzer**
- Er schreibt kurz, oft vom Handy, und will nicht lange warten: früh etwas zeigen, ehrliche Zeiten nennen, eine Prüfrunde statt vieler.
- Ablauf: Idee → drei wirklich verschiedene, animierte Stiltests → Auswahl → ganzes Video mit Ton → eine Runde mit zwei bis drei Prüf-Agenten → Vorschau → „Go“ → Render → Video, Thumbnail und Texte in den Chat.
- Ihm fallen Flackern, Rauschen, unsaubere Übergänge und Schiefes sofort auf. Der Einstieg muss der stärkste Teil sein und kräftige, echte Geräusche haben.

**Was oft vergessen wird**
- Kein „function.“ im Video, kein Outro, sondern ein nahtloser Loop, dessen letzter Satz in den ersten führt. „function.“ steht nur auf dem Thumbnail.
- Kein gesprochener Folgen-Aufruf, nur die kleine „Folgen“-Blase rechts über dem Profilbild.
- Texte kurz, höchstens 5 Hashtags (YouTube 7 bis 8), TikTok ohne Titel, Facebook nicht vergessen, jeder Text in einem eigenen Codeblock.

**Aktuelle Technik: Blender (Cycles) mit 50 Bildern/s**
- **Schnell rendern auf einem gemieteten Rechner** (erprobt am 23.12.2026 mit `krieg/`, gut drei Stunden statt vieler Stunden auf dem PC): `kit/MIETRECHNER.md`. Nur private Anbieter, höchstens 0,34 pro Stunde, nie ein Rechenzentrum, vor jedem Mieten Preis nennen und auf das „Go“ warten. Den Rechner danach löschen (braucht ein „Ja“).
- Vorlagen: `kennzeichen/` (bunte Spielzeugwelt) und `konto/` (Tresorgang). Aufbau: `blender/voll.py` (Szene, Bild nur von der Zeit abhängig), `blender/kzlib.py` (Bausteine), `blender/run.py` (Start), `ov.html` mit `ov.mjs` (Titel, Untertitel, Quelle, Folgen-Blase), `audio_*.py` (Ton), `render.json` mit dem Block `"blender"` (`kit/blender_pc.mjs`).
- Loop: 24 Takte „Displaced“ bei 110 BPM ergeben genau 52,36 s, also 2.618 Bilder.
- **Rechenzeit vor dem Ausbauen messen**, sie unterscheidet sich stark: Kennzeichen rund 3 Stunden auf dem PC (Cloud 6 s je Bild), Konto rund 9 Stunden (Cloud 59 s je Bild, also dort nicht machbar). Innenräume mit viel Metall und vielen Lampen sind teuer. Der Rauschfilter läuft auf dem Prozessor: `denoising_prefilter = 'FAST'` statt `'ACCURATE'` sieht gleich aus und halbiert die Zeit je Bild (gemessen am 23.12.2026: 13,1 s → 6,3 s, eingebaut in `symbole/blender/run.py`). Der OptiX-Filter lässt Körnung in der Unschärfe stehen.
- **Rauschen:** 16 Strahlen je Pixel und der Zeitfilter (`"filter": 2` oder `3` in `render.json`, `kit/zeitfilter.py`). Vorschauen mit 4 Strahlen rauschen, das dem Nutzer dazusagen.
- **Windows-Fallen:** Pillow ohne libraqm (keine `features`, `language` oder `direction` beim Text, arabische Zeichen fertig geformt), keine symbolischen Verknüpfungen, alle Schriften müssen im Repository liegen. Vor einem PC-Auftrag die Kette mit wenigen Bildern in einem frischen Klon testen (`FUNCTION_EINMAL=1`, `"upload": []`).
- Three.js bleibt für schnellere Videos erlaubt (beste Vorlage seit 24.12.2026: `steuern_popup/`, davor `afdregierung/`, `gruene/`, `abschiebung/`).

**Stimme, Musik, Geräusche**
- ElevenLabs „Tom Magic“ (`xouqnknI7nCiPaJ9gwt8`, eleven_v4), zwei Takes, Kosten nicht erfragen. Musik „Displaced“, −14 LUFS.
- Der Epidemic-Connector verweigert Downloads. Auf dem PC geht es mit `node kit/epidemic.mjs`, in der Cloud mit Soundza (KI-Geräusche dem Nutzer nennen). Die Geräuschdateien fehlen in jedem neuen Chat, die fertigen Mischungen `mix_*.flac` sind da.

---

## 1. Schnellstart für eine neue Sitzung

- **Repository:** `berkoo-o/Berkant-Sertkaya`, Branch **`claude/nice-galileo-neyrpn`**. Hier liegt alles: Drehbücher, Stimmen, Tonmischungen, Szenen-Code, fertige Videos, Thumbnails und Texte.
- **Diesen Satz in eine neue Sitzung kopieren:**
  > Arbeite auf dem Branch `claude/nice-galileo-neyrpn` weiter. Lies zuerst `CLAUDE.md` und `UEBERGABE.md`, für Einzelheiten zu einem Video dann `STATUS.md`.
- **Kanal-Skill:** Der Styleguide liegt in `.claude/skills/function-erklaervideo/` und lädt automatisch. Wo er `CLAUDE.md` widerspricht (Stimme „Rupert“, selbst gebaute Musik, altes Cover), gilt `CLAUDE.md`.

## 2. Einrichtung in einem neuen Claude-Account

**Mit ChatGPT Codex weiterarbeiten:** Die vollständige Übergabe für Codex steht in `AGENTS.md`. Codex liest sie automatisch, wenn es im Projektordner gestartet wird. Teil A dort erklärt die Einrichtung: Codex CLI auf deinem PC, ElevenLabs-Schlüssel und welche Musik- und Sounddateien du selbst herunterladen musst.

**Für Claude:**

1. **GitHub verbinden:** claude.ai → Einstellungen → Connectors → GitHub. Dann der Claude-GitHub-App Zugriff auf `berkoo-o/Berkant-Sertkaya` geben.
2. **Connectors verbinden.** Die Logins bei den Diensten bleiben gleich.
   - **ElevenLabs:** für Toms Stimme. Die Stimme „Tom Magic“ (voice_id `xouqnknI7nCiPaJ9gwt8`) muss im ElevenLabs-Konto verfügbar sein.
   - **Epidemic Sound** (heißt in Claude „Sound“): Musik und Geräusche.
   - **Higgsfield:** nur für Referenzbilder.
   - **Soundza:** Ausweichquelle für Geräusche.
   - **Metricool:** Auswertung deiner Zahlen auf TikTok, Instagram und YouTube. Verbunden, aber noch nicht genutzt.
   - **„Sounds“ (SFXMint):** ist getrennt und wird nicht gebraucht.
3. **Cloud-Umgebung:** Netzwerk „eingeschränkt“, Paketmanager und MCP-Server erlaubt, zusätzlich diese Hosts freigeben:
   - `elevenlabsusercontent.com` für die Stimmen
   - `audiocdn.epidemicsound.com` für die Epidemic-Sounds
   - `d8j0ntlcm91z4.cloudfront.net`
4. **PC zum Rendern:** Bleibt, wie er ist. Das Desktop-Symbol „function. rendern“ holt den Stand direkt von GitHub und hängt nicht am Claude-Account.
5. **Was nicht mitkommt:** Chatverläufe, geplante Aufgaben und Artefakte. Der Inhalt der Chats steckt in diesen Dateien.

## 3. Was du zu jedem Video bekommst

| Was | Wo |
|---|---|
| Drehbuch mit den Teilen A bis I und Faktencheck mit Quellen | `<ordner>/Drehbuch_*.md` |
| Stimme von Tom mit Wortzeiten | `<ordner>/voice/` |
| Fertiges Video „mit Musik“ (zum Hochladen) und „nur Effekte“ | `<ordner>/renders/` |
| Thumbnail 1080 × 1920 | `<ordner>/social/Thumbnail_*.png` und `thumbs/final/` |
| Texte für TikTok (nur Beschreibung, TikTok hat kein Titelfeld), Instagram, Facebook, YouTube (Titel und Beschreibung) und den angepinnten Kommentar, jeder in einem eigenen Block; alle Beschreibungen kurz (seit 19.12.2026: zwei bis drei kurze Sätze, rund 150 bis 300 Zeichen, dann Frage, eine Zeile Quellen und Stand, Hashtags; Vorlage `afdverbot/social/Texte.md`); höchstens 5 Hashtags bei TikTok, Instagram und Facebook (#function mitgezählt), 7 bis 8 bei YouTube | `<ordner>/social/Texte.md` |
| Liste der verwendeten Geräusche | `<ordner>/SOUNDS.md` |

Fertige Videos und Thumbnails schickt Claude dir direkt in den Chat. Hochladen machst du selbst.

**Große Videos in Teilen:** Manche Videos liegen wegen der Dateigröße in Teilen vor (`.part01`, `.part02` …). So setzt du sie unter Windows zusammen:
```
copy /b Datei.mp4.part01 + Datei.mp4.part02 Datei.mp4
```

## 4. So entsteht ein Video

1. **Thema und Fakten:** Claude recherchiert, prüft jede Zahl mit Quellen und schreibt das Drehbuch. Du gibst Text und Hook frei.
2. **Stimme:** Claude erzeugt Toms Stimme mit ElevenLabs in zwei Takes, nimmt den besseren und legt die Wortzeiten fest.
3. **Stiltests:** Du bekommst drei Standbilder (bei Bedarf mit kurzer Bewegung) in wirklich verschiedenen Stilen, mit verschiedener Anordnung und nicht nur anderem Material. Du wählst einen aus, auch Mischungen gehen.
4. **Szene bauen:** Claude baut die Szene in 3D (Three.js) mit Kamerafahrt, Animationen, Titeln, Untertiteln und nahtlosem Loop (kein Outro mehr).
5. **Ton:** Musik „Displaced“ (seit 17.12.2026, davor „Radar Focus“) und Geräusche von Epidemic (zurzeit gesperrt, dann Soundza), gemischt auf −14 LUFS.
6. **Prüfung:** Claude sieht das ganze Video alle 0,3 Sekunden als Kontaktbogen durch, prüft Bild für Bild auf Sprünge und lässt zwei bis drei Prüf-Agenten laufen (Hook und Viralität, Animationsfehler, Kamera, Übergänge und Symmetrie). Fehler werden behoben, bevor du die Vorschau bekommst.
7. **Rendern:** Erst nach deinem „Go“. Claude trägt den Auftrag in `pc-auftrag.json` ein (60 fps). Du klickst doppelt auf „function. rendern“. Dein PC rendert und lädt das Video hoch, Claude merkt das, prüft das fertige Video und schickt es dir. Bleibt das Fenster danach offen, schaut es alle zwei Minuten nach einem neuen Auftrag und startet ihn von selbst (seit 22.12.2026, `render-pc.mjs`; ein Auftrag gilt als neu, sobald sich `pc-auftrag.json` ändert, auch nach einem Fehler).
8. **Thumbnail und Texte:** Beides bekommst du in den Chat.

**Bei Korrekturen** wird nur die betroffene Stelle neu gerendert und eingesetzt, nicht das ganze Video.

## 5. Die wichtigsten Regeln in Kurzform (vollständig in `CLAUDE.md`)

### Inhalt und Texte
- **Ziel:** möglichst schnell 10.000 Follower auf TikTok. Die ersten zwei Sekunden müssen packen, das Thema steht ganz vorn (zum Beispiel „Ordnungsruf im Bundestag.“).
- **Qualität vor Menge** (seit 18.12.2026, dein Kanal wächst): lieber ein überzeugendes Video als mehrere schnelle. Claude arbeitet eigenständig, mit Prüf-Agenten, und der Einstieg muss der stärkste Teil sein.
- **Länge:** normalerweise 60 bis 90 Sekunden. Kurze Videos mit 30 bis 45 Sekunden sind in Ordnung.
- **Folgen-Aufruf (seit 20.12.2026):** Tom sagt nichts mehr zum Folgen, weil dann zu viele Zuschauer abspringen. Etwa in der Mitte erscheint nur eine kleine „Folgen“-Blase rechts über dem TikTok-Profilbild (weiß, rotes Plus, Spitze zum Profilbild; Referenz `afdregierung/`).
- **Schlussfrage:** Jedes Video endet mit einer Frage an die Zuschauer.
  - Bisher war das oft eine A/B-Frage (A Abzocke, B Sicherheit).
  - Beim Ordnungsruf und beim Israel-Video wolltest du stattdessen offen fragen: „Was ist eure Meinung? Schreibt es in die Kommentare.“
- **Sprache:** Alle Texte in flüssigem Deutsch und ganzen Sätzen. Nur Drehbuch-Tabelle, Szenenplan, Animation und Sounddesign (Teile B, C, E, G, H) stehen stichwortartig.
- **Politik neutral:**
  - Fraktionen in ihren Farben, die AfD in Blau.
  - Rot nur für den roten Faden.
  - Keine Parteilogos, keine Flaggen und keine Figuren, die echten Personen ähneln.
  - Nicht belegte Zahlen werden nicht genannt, Hochrechnungen sind gekennzeichnet.

### Stimme und Ton
- **Stimme:** „Tom Magic“, Modell eleven_v4, natürliches Tempo, nichts beschleunigen. Wichtige Zahlen spricht Tom immer aus, und im Bild stehen keine Zahlen, die er nicht sagt. Die Kosten für neue Takes muss Claude nicht erfragen.
- **Neu einsprechen:** Einen einzelnen Satz nachträglich einzusetzen hat beim Ordnungsruf hörbar anders geklungen und dir nicht gefallen. Wenn sich der Ton eines Satzes ändern soll, lieber die ganze Stimme in einem Stück neu erzeugen.
- **Musik:** „Displaced“ (Robert Ruth, Epidemic), „die Musik, die ich immer nehme“; davor „Radar Focus“. Leise unter der Stimme. Geräusche nur, wenn sich sichtbar etwas bewegt, und klar leiser als die Stimme.

### Bild
- **Schrift:** Titel und Zahlen in Inter Tight ExtraBold, Untertitel als schlichte weiße oder dunkle Zeile in Poppins, darunter eine winzige Quellenzeile mit „Modell vereinfacht“.
- **Kein Logo unten links:** Seit dem 10.12.2026 steht im Video kein „function.“ mehr unten links, am 17.12.2026 noch einmal ausdrücklich bestätigt. Seit dem 22.12.2026 gibt es auch kein Outro mit Logo mehr. Vorsicht bei Vorlagen: `landtag/saal.html` zeigt das Logo noch, deshalb hatte das Rundfunk-Video es zuerst auch und wurde am 17.12.2026 ohne Logo neu gerendert.
- **Kein Outro mehr, dafür nahtloser Loop (Wunsch vom 22.12.2026):** Das „function.“ am Ende entfällt in allen Videos. Das letzte Bild geht ohne sichtbaren Schnitt in das erste über, Musik und Geräusche laufen durch, und der letzte Satz führt in den ersten hinein. Referenz: `kennzeichen/`.
- **Zügig prüfen (Wunsch vom 22.12.2026):** Eine Runde mit Prüf-Agenten je Video. Behoben wird nur, was man beim normalen Ansehen bemerkt, Kleinigkeiten verzögern die Lieferung nicht.
- **Look:**
  - Es gibt keinen festen Look mehr. Für jedes Video gibt es drei Stiltests, Knete nur noch auf Wunsch (seit 19.12.2026 auch so in `CLAUDE.md`).
  - Gut angekommen sind das helle Architekturmodell (100-Tage-Plan, Reichstag in Sand und Navy) und das helle Cockpit (Blitzer).
  - Wünsche dazu: hell statt dunkel, viele Details, moderne Gebäude statt einfacher Kästen und eher wenig Bewegung, dafür flüssig.
  - **Vorgaben für jede Animation (19.12.2026):** gesichtslose, realistisch proportionierte Figuren, die im ganzen Video gleich aussehen; flüssige Kamerafahrten statt stehender Bilder; Detailaufnahmen mit geringer Tiefenschärfe; nahtlose Match-Cuts; realistische Materialien und räumliches Licht; keine übertriebene Dramatisierung.
- **Bildrate:** 60 Bilder pro Sekunde (seit 12.12.2026), 1080 × 1920, gerendert auf deinem PC oder auf ausdrücklichen Wunsch in der Cloud.

### Fehler, die nie ins Video dürfen
- Objekte, die ineinanderstecken, durch etwas hindurchgehen oder etwas verdecken, das man sehen muss.
- Angeschnittene oder verzerrte Schrift, flackernde Flächen, Dinge, die mitten in einer Bewegung umspringen.
- Untertitel, die kurz unter einer Karte aufblitzen.
- Erkenntnisse gegen Flackern:
  - Flächen, die genau aufeinanderliegen, gegeneinander versetzen.
  - Die Sichtweite der Kamera nicht so knapp einstellen, dass das Modell in weiten Einstellungen verschwindet.
  - Der PC rechnet in doppelter Auflösung, damit feine Kanten nicht flimmern.

## 6. Thumbnails

- **Layout „Galerie A“:** 1080 × 1920 auf warmem Hellgrau. Oben links das Thema klein in Großbuchstaben, darunter der Titel in zwei Zeilen, mittig das freigestellte Motiv und unten mittig „function.“ in Rot. Alles Wichtige steht im mittleren 4:5-Bereich, damit dieselbe Datei auf TikTok, Instagram und YouTube passt.
- **Motiv:**
  - Früher ein Knetmodell (`thumbs/knete_studio.js`, `node thumbs/knete_render.mjs <name>`).
  - Seit dem 11.12.2026 (100-Tage-Plan und Ordnungsruf) ist es auf deinen Wunsch das echte 3D-Modell aus dem Video, gerendert mit `node thumbs/modell_render.mjs <name>`. Seitdem ist jedes Thumbnail so entstanden; am 19.12.2026 als Standard in `CLAUDE.md` eingetragen. Knete nur noch, wenn du es möchtest.
- **Fertig rendern:** `DIR=motive_modell node thumbs/render_galerie_alle.mjs <name>` (oder ohne `DIR` für Knete). Danach liegt das Bild in `thumbs/final/`, in `upload/Thumbnails_alle_Videos/` und in `<ordner>/social/`.
- **Hinweise:**
  - Das Thumbnail kommt nie als erstes Bild ins Video.
  - TikTok übernimmt ein eigenes Titelbild nur bei Business-Konten, YouTube nur bei freigeschalteten Shorts-Thumbnails. Bei Instagram wählst du es beim Hochladen.

## 7. Alle Videos auf einen Blick

### Die neuesten Videos (Dezember 2026)

| Video | Ordner | Stand | Datei zum Hochladen |
|---|---|---|---|
| **Was wäre, wenn die Grünen allein regieren?** (Modellland, 97,6 s) | `gruene/` | **Fertig** (20.12.2026), gebaut und gerendert von der PC-Sitzung, in der Cloud geprüft. Thumbnail `gruene` und Texte (beides von der PC-Sitzung) `gruene/social/Texte.md`. Vor dem Hochladen nur noch prüfen, ob sich in Berlin bis dahin eine Regierung mit den Grünen gebildet hat (dann wären es 8 Länder und 35 Stimmen). | `gruene/renders/Was_waere_wenn_die_Gruenen_allein_regieren_mit_Musik.mp4` |
| **Warum scheitern so viele Abschiebungen?** (Flughafenhalle als Modell, 92,8 s) | `abschiebung/` | **Fertig** (19.12.2026). Fallblatt-Tafel „59 %“, eine durchgehende Kamerafahrt durch die Halle (Spielsteine, Tore, 232.067 Koffer, Schreibtisch mit Stempel „AUSGESETZT“, Balken), Match-Cut durchs Fenster auf den Sammelflug (518.000 €, 33 + 75). Hook 1, Take 1, Musik „Displaced“, 60 fps. Nach deinem Feedback komplett überarbeitet (Kamera, Umriss, Karten, Figuren mit Uniform, Schreibtisch, Flugzeug, Ton); danach von drei Prüf-Agenten durchgesehen, auf dem PC mit 60 fps gerendert, geprüft und geschickt. Thumbnail und Texte fertig. | `abschiebung/renders/Warum_scheitern_so_viele_Abschiebungen_mit_Musik.mp4` (zwei Teile, mit `cat` zusammensetzen) |
| **Was wäre, wenn die AfD regiert?** | `afdregierung/` | **„Go“ gegeben, der PC rendert** (21.12.2026): Das Video beginnt mit „Die AfD.“ als Bild (630 Sitze bilden das Mosaik „AfD“), danach fährt die Kamera durch ein dunkles Modellland bei Nacht (Plenarsaal, Programm, EU-Ring, Grundgesetz, Bundesrat, Sachsen-Anhalt). Stimme Take 1 ohne Folgen-Satz, dafür die kleine „Folgen“-Blase; Musik „Displaced“. Die erste Vorschau (91,3 s) haben drei Prüf-Agenten geprüft; ihre Befunde sind eingebaut (ruhigere Kamera, Nahaufnahmen, Amt neben dem Landtag, rote Plakette „Stopp“ am Werkstor). Die überarbeitete Vorschau ist geschickt; drei Kleinigkeiten daraus (ein Titel kurz über einem Schild, ein Windrad vor dem EU-Ring, ein Titel kurz über der hellen Karte) sind behoben und mit Standbildern geprüft. Der Auftrag für den PC steht in `pc-auftrag.json` (60 fps). Die früheren Looks stecken noch als `?look=hell` und `?look=studio` in `src/land.js`. | Vorschau im Chat, fertiges Video folgt nach dem PC-Render |
| **Ordnungsruf im Bundestag** (96,3 s) | `ordnungsruf/` | Fertig, Fassung 4 mit ganz neu gesprochener, ruhiger Stimme. Am 11.12. vom PC gerendert, geprüft und geschickt. | `ordnungsruf/renders/Ordnungsruf_im_Bundestag_mit_Musik.mp4`, für Facebook (88,3 s) `ordnungsruf/renders/Ordnungsruf_im_Bundestag_Facebook_mit_Musik.mp4` |
| **Siegmunds 100-Tage-Plan** (93,6 s) | `hunderttage/` | Fertig, Fassung 3 mit neuem Einstieg und Flugzeug bei „Abschiebungen“. Geprüft und geschickt. Die 100 Tage enden um den 18.03.2027. | `hunderttage/renders/Siegmunds_100_Tage_Plan_mit_Musik.mp4` |
| **Feueralarm beim Amtseid** (Landtag Sachsen-Anhalt, 66,6 s) | `landtag/` | Fertig und geschickt. Die Ursache des Alarms war am 09.12. noch ungeklärt; meldet das LKA etwas, die Texte anpassen. | `landtag/renders/Feueralarm_Amtseid_mit_Musik.mp4` |
| **Teurer als der Blitzer?** (Blitzer-App, 78,4 s) | `blitzer/` | **Noch nicht freigegeben.** Der PC-Render hat bei etwa 60 Sekunden einen Fehler: Während der Kamerafahrt schiebt sich kurz eine Ampel vor den Polizisten. Diese Stelle muss noch korrigiert werden. | Erst nach der Korrektur, im Moment in zwei Teilen in `blitzer/renders/` |
| **Israels neuer Regierungschef** (Eisenkot, 87,8 s) | `israel/` | Fertig (12.12.2026): Knesset als Architekturmodell in der Blauen Stunde, 3D-Rednerpult, Menora vor dem Parlament, Balkendiagramme, Musik „Fragment“. Vom PC mit 60 fps gerendert, alle 0,3 s geprüft (−14,1 LUFS) und geschickt. Thumbnail mit dem Modell aus dem Video. | `israel/renders/Israels_neuer_Regierungschef_mit_Musik.mp4` (und `_nur_Effekte.mp4`) |
| **Sachsen-Anhalt will die Rundfunkverträge kündigen** (Nachricht vom 16.12.2026, 65,0 s) | `rundfunk_kuendigung/` | **Fertig in der Cloud gerendert** (17.12.2026, auf ausdrücklichen Wunsch des Nutzers, 60 fps, `rundfunk_kuendigung/renders/…_mit_Musik.mp4`). Neuer viraler Einstieg: Hook 4 „Sachsen-Anhalt will die Verträge für ARD und ZDF kündigen …“ neu gesprochen (`voice/hook_take2.mp3`, danach Take 1 um 2,475 s früher), Kamera fährt nah an Stempel und Mappen, Lichtwelle, ARD und ZDF leuchten auf ihrem Wort, Stempelschlag bei „kündigen“, Schlussfrage mit A und B. Der Landtag hat mit 43 zu 39 Stimmen (AfD und BSW dafür) die Regierung aufgefordert, alle sieben Rundfunkstaatsverträge zum 31.12.2029 zu kündigen; gekündigt ist noch nichts, der Beitrag von 18,36 € bleibt vorerst. Der Nutzer hat **Hook 3** gewählt („AfD und BSW haben … gemeinsam dafür gestimmt … Was heißt das für deine 18,36 €?“) und nach drei abgelehnten anderen Bildideen (Stecker, Wohnzimmer, schwarzer Look: „sieht alles beschissen aus“) den **Plenarsaal** verlangt. Umsetzung: helles Architekturmodell des Plenarsaals aus `landtag/` (die Dateien dort bleiben unverändert), Seite `rundfunk_kuendigung/saal.html` mit `src/saal.js`. 43 Plätze gold, 39 dunkelblau, einer grau; auf dem Tisch davor sieben Vertragsmappen, über denen der Stempel „GEKÜNDIGT“ schwebt und nie aufsetzt (roter Faden: rot gestrichelter Umriss); Datentafeln für die Zeitleiste bis 2029, die drei MDR-Länder und die Schlussfrage. Vier ruhige Kamerafahrten, schlichte 2D-Outro. Stimme Take 1 (63,76 s, Take 2 liegt in `voice/take2.mp3`), Musik „Fragment“, −14,1 LUFS. Alle 0,3 s durchgesehen, Abstandsprüfung `window.CHECK()` bestanden. Danach haben neun Prüf-Agenten (Viralität, Design, Fakten, Endkontrolle, Farbe, Ton, Symmetrie, Flackern, Kollision; Berichte nur im Scratchpad) das Video geprüft; eingebaut sind unter anderem die richtig herum hängende Landesflagge (Gelb über Schwarz), ein Stempel mit sichtbarem Abstand (mindestens 0,10), MDR-Kacheln passend zur Stimme, Kamera ohne Z-Fighting (`near` 1), nahtlose Untertitel, Zähler im 60-fps-Takt, Social-Texte mit Reuters als Quelle und ein Limiter für −1,5 dBTP. `render.json` ist vorbereitet (60 fps, 4.047 Bilder), `pc-auftrag.json` erst nach dem Go. **Zwei Punkte sind nicht direkt belegt:** dass CDU, SPD, Grüne und Linke geschlossen dagegen stimmten (aus 15 + 8 + 8 + 8 = 39 Sitzen abgeleitet), und der Termin 2029 (laut Sven Schulze sind einige Verträge erst zum Ende des Jahres 2030 kündbar; im Video nur als Ziel des Antrags). Thumbnail fehlt noch. | Vorschau `rundfunk_kuendigung/Vorschau_Rundfunk.mp4`, Übersicht `rundfunk_kuendigung/Vorschau_Rundfunk_Einstellungen.jpg`, fertiges Video erst nach dem Go |
| **Warum ist die Bahn so oft zu spät?** (Papier-Panorama, 58,6 s) | `bahn/` | Neuer eigener Stil „Papier“ (Stiltest 3 von 3, 17.12.2026): Landschaft aus Papierschichten, Papier-ICE fährt durch fünf Stationen (Bahnhof mit „5:59“ und „55 %“, Weichenstörung, Stellwerk mit Hebel und Signalarm, Baustelle „28.000“, drei Züge auf drei Ebenen mit „+5/+12/+19“, Sonne „2029“). Hook 1, Stimme Take 1 (55,0 s), Ton mit Musik „Displaced“ (Nr. 5 aus 17 Hörproben), Texte und Thumbnail `bahn` fertig. Vorschau am 17.12.2026 alle 0,3 s geprüft und korrigiert (Untertitel geteilt, Karte „55 %“ ohne Überschneidung, Tunnelhügel aus der Baustellen-Szene), Kollisionsprüfung ohne Fehler. **Fertig** (17.12.2026): auf Wunsch des Nutzers in der Cloud gerendert (`kit/final_cloud.sh`, 60 fps, 3.518 Bilder, 58,6 s, −14,2 LUFS, Spitze −1,4 dB), geprüft (Übersicht, Abschnittsgrenzen ohne Sprung) und geschickt: `bahn/renders/Warum_ist_die_Bahn_so_oft_zu_spaet_mit_Musik.mp4`. |
| **Superwahljahr 2027: Wohnst du in einem dieser fünf Länder?** (helle Karte in Blender, 78,5 s, Loop) | `superwahljahr/` | **Fertig** (24.12.2026, `renders/Superwahljahr_2027_mit_Musik.mp4`, geprüft und verschickt). Ersetzt das Papierkarten-Video `wahljahr/`. Szene `blender/sz.py`, Zeiten und Orte `blender/plan.py`, Text `ov.html`, Ton `audio_superwahljahr.py`, Auftrag `render.json`, Texte `social/Texte.md`. Nach jeder Änderung an der Kamera `sz.namen()` laufen lassen (schreibt `namen.json` für die Ländernamen). |
| **Superwahljahr 2027: Fünf Länder wählen neu** (Papierkarte mit Wappen, 64,7 s) | `wahljahr/` | **Fertig in der Cloud gerendert** (18.12.2026, auf ausdrücklichen Wunsch „Ja render es“): `wahljahr/renders/Superwahljahr_2027_Fuenf_Laender_waehlen_neu_mit_Musik.mp4` (60 fps, 3883 Bilder, −14,1 LUFS, Spitze −1,3 dBFS, Musik „Displaced“). Stil 2 „Stimmzettel“ mit Landeswappen (`wahljahr/wappen/`), Länder als feste Blöcke ohne Papierlagen (Wunsch vom 18.12.2026: „die Papierlagen irritieren“), Hook „mehr als ein Drittel“, Pointe 22 von 69 Bundesratsstimmen. Seite `wahljahr/video.html`, Stimme Take 2, Thumbnail `thumbs/final/Thumbnail_wahljahr.png`, Texte `wahljahr/social/Texte.md` (je 5 Hashtags, YouTube 8). |
| **Kann die AfD verboten werden? Bundesrat lässt prüfen** (Nachricht vom 18.12.2026, 83,1 s) | `afdverbot/` | **Zwei Fassungen, beide in der Cloud mit 60 fps gerendert** (Wunsch des Nutzers am 18.12.2026: „beide Versionen komplett auf 60 fps fertig rendern mit thumbnails“): Stil 2 „Weißes Studio“ (`?s=2`) und Stil 3 „Miniatur-Bundesrat“ (`?s=3`), Dateien `afdverbot/renders/Kann_die_AfD_verboten_werden_Stil2_Weisses_Studio_mit_Musik.mp4` und `…_Stil3_Miniatur_mit_Musik.mp4`. Grafik oben „Zielring“ (symmetrisch, 50 von 69), schwarz-rot-goldener Ring um die Karte, Hook „Kann die AfD verboten werden?“ (Stimme Take 2), danach Akte „Prüfauftrag“ mit Lupe, Paragraf, Kalender bis 1. November 2027 und Stempel, Rednerkarten Siegmund und Bovenschulte, Folgen-Platz, drei Gebäude mit rotem Faden nach Karlsruhe, 8 Richter (6 heben die Hand), Zeitstrahl 1952 bis „?“, Schlussfrage „Ja oder Nein?“. Musik „Displaced“ (`audio_afd.py`, `SOUNDS.md`), Thumbnails `thumbs/final/Thumbnail_afd_s2.png` und `…_afd_s3.png` (Abstimmungskarte mit Flaggenring, Titel „Kann die AfD verboten werden?“), Texte in `afdverbot/social/Texte.md`. Cloud-Render parallel in mehreren Browsern (jeder Browser rechnet nur auf einem Kern, deshalb drei bis vier gleichzeitig), Skript-Vorlage siehe `kit/final_cloud.sh`. |
| **Was wäre, wenn Deutschland aus der EU austritt?** (Dexit, Fassung 1: 94,5 s, Fassung 3: 76,3 s) | `dexit/` | **Fassung 1 fertig** (14.12.2026): vom PC mit 60 fps gerendert, geprüft (−14,4 LUFS) und geschickt. **Fassung 2 in Arbeit** (15.12.2026, Wunsch „Verbessere einfach alles“): Pointe schon im Hook (13 Mrd. € sparen, gut zehnmal so viel verlieren), Recht auf einen Satz gekürzt, neuer Text und neue Stimme (Take 1, 72,6 s), Karte mit Flüssen, Autobahnen, Städten und Wahrzeichen (`src/detail.js`), Kamera näher, Karten-Texte größer, alle Zeiten hängen an den Wörtern der Stimme. `dexit/render.json` ist für Fassung 2 vorbereitet (60 fps, 4.576 Bilder, Dateiname mit `_v2`), `pc-auftrag.json` erst nach dem Go. | **`dexit/renders/Was_waere_wenn_Deutschland_aus_der_EU_austritt_v3_mit_Musik.mp4` (Fassung 3, fertig am 16.12.2026)**, Übersicht der Einstellungen `dexit/Dexit_v3_Einstellungen.jpg`, `dexit/renders/Was_waere_wenn_Deutschland_aus_der_EU_austritt_mit_Musik.mp4` (Fassung 1), Vorschau Fassung 2 `dexit/Vorschau_Dexit_v2.mp4` **Stand 15.12.2026 abends:** Die Vorschau der Fassung 2 ist geschickt, dem Nutzer gefällt aber der Karten-Look selbst nicht („Mir gefällt die Animationen an sich nicht“). Er wollte drei neue Stiltests: `stiltest.html?s=A` (Runder Tisch im hellen Studio, 27 Stühle mit Flaggen), `s=B` (Pop-up-Buch auf dem Schreibtisch) und `s=C` (schwarzer Look wie Wirecard, Ring aus 27 Segmenten), je 5 s als `dexit/Stiltest_[ABC]_*.mp4`. Der Nutzer hat **Stil A gewählt, aber „mit was anderem als Stühle“**: drei Fassungen in `stiltest.html?s=A2&v=1|2|3` (Fahnenständer, Spielfiguren, runde Scheibe aus 27 Teilen), Clips `dexit/Stiltest_A[123]_*.mp4`. **Gewählt: A3** (runde Scheibe aus 27 Teilen, „Nimm styl Test 3 aber was ist der Plan für die anderen Animationen?“). **Fassung 3 als Schlüsselbilder gebaut** (`dexit/video3.html`, `dexit/src/video3.js`, Stimme und Text der Fassung 2 bleiben, Standbild mit `?t=<Sekunde>`): sechs lange Einstellungen an einem Modell, die Stationen stehen auf dem hellen Boden rund um die Scheibe. Alle Zahlen sind zählbare Objekte: 1 Goldbarren = 1 Mrd. € (13 und 65 gold, 138 und 690 als rote durchsichtige Barren), 1 Würfel = 1 % Wirtschaftsleistung (100 Würfel, 5,6 werden rot), 1 Figur = 100.000 Jobs (25 Figuren werden zu roten Umrissen), Münzen fliegen für den Nettobeitrag zwischen Deutschlands Teil und der Mitte. Rot durchsichtig mit gestricheltem Umriss heißt immer „fehlt“. Je Einstellung ist nur sichtbar, was dazugehört (harte Schnitte), am Schluss zeigt die Kamera alles. Schlüsselbilder: `dexit/Schluesselbilder_Fassung3_Uebersicht.jpg` und `dexit/Schluesselbild_F3_[1-6]_*.jpg`. Der Nutzer wollte danach aber **nicht alles an einem Modell** („Kannst du keine eigenen Animationen machen für die Stellen …? Muss das alles in einer Animation sein? Beziehungsweise auf ein Bild?“). **Fassung 4 (15.12.2026 nachts): eigene Szene mit eigener Animation für jede Stelle**, groß im Bild, 14 Einstellungen mit harten Schnitten wie bei Wirecard (`dexit/video4.html`, `dexit/src/video4.js`, jede Szene ist eine eigene „Bühne“ im Ursprung, sichtbar ist nur die laufende): Scheibe (Deutschlands Teil fährt heraus), Waage (13 Goldbarren gegen 138 fehlende), Vertrag mit Marker über Artikel 50, zwei Scheiben für Bundestag und Bundesrat (2/3 werden gold), Grenze mit Schranke, Handy (Roaming „0 €“ wird zur Lücke), Spanien (Figur vor der Schranke, Antrag mit Stempel), zehn Container (fünf fahren zur EU), 100 Würfel (5,6 werden rot), roter Stapel bis 690 mit 25 Figuren, Münzen zwischen Deutschland und EU mit 13 Barren, Figur mit „157 €“, Vergleich 65 gegen 690 Barren, Scheibe mit Frage-Karte und Outro. Look, Einheiten, Stimme und Text wie Fassung 3 (Stimme der Fassung 2, Take 1). Ton neu gesetzt in `dexit/audio_dexit4.py` → `mix_dexit4_music.flac`/`mix_dexit4_fx.flac` (Musik „Fragment“, −14 LUFS). Vorschau `dexit/Vorschau_Dexit_v4.mp4` (15 Bilder/s), Übersicht `dexit/Vorschau_Dexit_v4_Einstellungen.jpg`. Der Nutzer wollte danach **beide Fassungen als bewegte Vorschau vergleichen** („Kannst du dann von beiden die Vorschau machen“): Fassung 3 (alles an einem Modell, `video3.html`) hat deshalb jetzt auch Ton (`dexit/audio_dexit3.py` → `mix_dexit3_music.flac`/`mix_dexit3_fx.flac`, −14 LUFS) und bekam eine Vorschau mit 15 Bildern/s (die Datei ist inzwischen durch das fertige Video ersetzt). Dabei korrigiert: Von Sekunde 43 bis 60 waren Figuren und roter Stapel am Bildrand angeschnitten, jetzt zeigt eine weitere Einstellung Ersparnis, Jobs und Schaden zusammen (`PO.s4c`, `PO.s4d`, `PO.s5a`). **Gewählt: Fassung 3** (16.12.2026 nachts: „Nehmen wir V3“), mit dem Auftrag, Übergänge, Kameraführung, Flackern und Symmetrie von Agenten prüfen zu lassen und das Video danach gleich fertig zu rendern. **Umbau:** Die Kamera fliegt jetzt in einer einzigen durchgehenden Fahrt ohne Schnitt im Uhrzeigersinn um das Modell (Posen `PO`, Fahrten `MV` und `TRACK` in `src/video3.js`), die Stationen stehen spiegelbildlich im 40°-Raster auf einem Ring um die Scheibe, das Hauptlicht dreht mit der Kamera, und `fitDepth()` setzt die Nah-Ebene der Kamera für jedes Bild (kein Flimmern übereinanderliegender Flächen). **Prüfung:** Zwei Agenten (Flackern und Kamera, Symmetrie) haben in drei Runden geprüft, alle Befunde sind eingebaut: Untertitel ohne Lücke von ein oder zwei Bildern, die Quellenzeile blendet aus, die roten Würfel blenden weich ein, der rote Umriss der Lücke zeichnet sich von der Mitte nach beiden Seiten, die Flaggen an der Grenze hängen spiegelbildlich, alle Einstellungen sitzen mittig, und die Schwenks zu Handy und Spanien sind langsamer. Bewusst geblieben ist die Nahaufnahme des Vertrags (11,7 bis 12,8 s), in der Deutschlands goldenes Teil unten rechts angeschnitten ist. Prüfwerkzeug für angeschnittene Stationen und ruckartige Schwenks: `node kit/cutcheck.mjs dexit/video3.html 0.1`. **Render:** auf ausdrücklichen Wunsch in der Cloud („bitte gleich zu Ende rendern“, der Nutzer schlief) mit `bash kit/final_cloud.sh "dexit/video3.html" <arbeitsordner> 4576 dexit/mix_dexit3_music.flac <ausgabe.mp4> 60 440` (Seite ohne `?fps=60`, Pixelverhältnis 1, weil `?pr=2` das Bild messbar nicht ruhiger macht und 2,7-mal so lange dauert). **Ergebnis (16.12.2026, 04:51 UTC):** 76,27 s, 4.576 Bilder, 60 fps, 1080 × 1920, −14,2 LUFS, 39,8 MB, Renderzeit 49 Minuten. Geprüft mit Kontaktbögen alle 0,3 s aus der fertigen Datei und mit einem Vergleich jedes Bildes mit seinem Vorgänger (kein einzelnes abweichendes Bild; ffmpegs Filter `signalstats` lieferte dabei falsche Ausschläge, der direkte Pixelvergleich ist maßgeblich). Der Ton ist gemessen, aber nicht angehört. Das Video ist geschickt. `dexit/render.json` steht für den PC ebenfalls auf Fassung 3, falls später noch einmal dort gerendert werden soll. Die Fassungen 2 und 4 sind nicht gerendert und haben kein Go. |
| **1,9 Milliarden Euro, die es nie gab** (Wirecard, 86,75 s) | `wirecard/` | **Fertig** (14.12.2026): schwarzer Look (graue 3D-Objekte, Rot nur für das Wichtigste, riesige Titel), 19 Einstellungen mit harten Schnitten, Schluss mit drei Betonblöcken und Antwort-Kacheln (Vorstand, Prüfer, Aufsicht), Outro mit der Tresortür. Stimme Take 1, Musik „Bone Shaker“. Vom PC mit 60 fps gerendert, geprüft (−14,0 LUFS) und geschickt. Thumbnail (offener Tresor) und Social-Texte fertig. Teil 2 zum Urteil am 14.01.2027 ist im angepinnten Kommentar angekündigt. | `wirecard/renders/Wirecard_1_9_Milliarden_die_es_nie_gab_mit_Musik.mp4` (zwei Teile, mit `cat` zusammensetzen) |
| **Warum heißt die A7 eigentlich A7?** (Autobahn-Nummern) | `autobahn/` | **In Arbeit.** Stil gewählt: Autobahnkreuz als farbiges Architekturmodell über das ganze Bild (Stiltest 11), zehn Schlüsselbilder als Storyboard. Es fehlt das Go für Drehbuch und Stimme; offene Fakten: Jahr 1975 und Regionen der ersten Ziffer. | noch keine |
| **So viel Geld verballert Deutschland an Silvester** (47,3 s) | `silvester/` | Fertig, auf TikTok viral gegangen. | `silvester/renders/Silvester_mit_Musik.mp4` |
| **Glühwein: Wie viel von 5 € bleibt am Stand?** (58,4 s) | `gluehwein/` | Fertig (Weihnachtsmarkt in der Schneekugel). | `gluehwein/renders/Gluehwein_mit_Musik.mp4` |
| **Dein Gutschein läuft ab** (30 s) | `gutschein/` | Fertig. | `upload/Gutschein/` |
| **Die ungewöhnlichsten Kennzeichen** (52,4 s) | `kennzeichen/` | **Fertig** (22.12.2026): Spielzeugwelt aus Blender (Cycles, in der Cloud gerendert), erstes Video ohne Outro und mit nahtlosem Loop. Anleitung `kennzeichen/README.md`. | `kennzeichen/renders/Kennzeichen_50fps_mit_Musik.mp4` (PC, 50 fps), älter: `Kennzeichen_mit_Musik.mp4` |
| **Vorbereitet für den Krieg** (65,5 s) | `krieg/` | **Fertig** (23.12.2026, am 24.12.2026 Jet-Szene ohne Leitplanke auf der Landebahn ersetzt): `krieg/renders/Vorbereitet_fuer_den_Krieg_mit_Musik.mp4`, 50 Bilder/s, −14,0 LUFS, auf einem gemieteten Rechner gerendert (`kit/MIETRECHNER.md`). Thumbnail `thumbs/final/Thumbnail_krieg.png`, Texte `krieg/social/Texte.md`. |
| **Böllerverbot: Was passiert dann?** (69,8 s) | `boeller/` | **Pausiert auf Wunsch des Nutzers** (23.12.2026). Drehbuch, Stimme, Ton, Textebene, drei Stile und alle Stationen als Bausätze sind da. Es fehlen die gerenderten Stiltests, die Stilwahl und der Zusammenbau. |
| **Geheime Zeichen auf der Straße** (rund 66 s) | `zeichen/` | **Drehbuch fertig** (23.12.2026), Stimme und Stiltests fehlen noch. Vom Nutzer noch nicht bestätigt. |
| **Diese Symbole auf Verpackungen versteht fast niemand** (56,7 s) | `symbole/`, `symbole_kuehlschrank/` | **Kassenband fertig und geschickt** (23.12.2026, `symbole/renders/`, −14,1 LUFS), **Kühlschrank fertig und geschickt** (23.12.2026, `symbole_kuehlschrank/renders/`, −14,1 LUFS). Zwei komplette Fassungen: Kassenband (`symbole/`) und Kühlschrank (`symbole_kuehlschrank/`, nutzt dieselben Blender-Dateien in `symbole/blender/`). Prüfrunde eingebaut, Vorschauen beider Fassungen am 23.12.2026 geschickt, Ton (`symbole/audio_symbole.py V1` oder `V2`), Texte (`symbole/social/Texte.md`) und Thumbnails (`symbole/blender/thumb.py`) fertig. |
| **Dein Konto nach dem Tod** (52,4 s) | `konto/` | **Fertig** (23.12.2026). Stil „Tresorgang“ in Grün, 50 Bilder/s, −14 LUFS: `konto/renders/Dein_Konto_nach_dem_Tod_mit_Musik.mp4`. Mit Thumbnail und Texten (`konto/social/`) an den Nutzer geschickt. |

Thumbnail und Texte liegen bei jedem Video in `<ordner>/social/`.

**Zu beachten beim Ordnungsruf:** In der YouTube-Beschreibung steht das Fischer-Zitat ausgeschrieben („Arschloch“), im Video ist es geschwärzt und mit einem Piepton überdeckt. Wenn du das nicht möchtest, schreibt Claude stattdessen „Sie sind ein A…“.

**Zu beachten beim Israel-Video:** Die Koalition hat 54 Sitze, und Ra'am hat mit 8 Sitzen mit Ja gestimmt. Zusammen wären das 62, gewählt wurde Eisenkot aber mit 58 Stimmen. Wer genau nicht mit Ja gestimmt hat, ist nicht veröffentlicht. In den Kommentaren könnte das jemand nachrechnen.

### Fertige Videos aus November und Anfang Dezember

| Video | Datei oder Upload-Paket |
|---|---|
| So viel ist dein Geld in 10 Jahren noch wert (Inflation, 61 s) | `upload/Inflation/` |
| Wohin geht dein Steuergeld? (62,4 s) | `upload/Steuergeld/` |
| Was kostet dein Auto wirklich im Monat? (50,1 s) | `upload/Autokosten/` (Fassung ohne rote Route) |
| Was kostet ein Kind, bis es 18 ist? (42,7 s, zwei Looks) | `upload/Kind_bis_18/` |
| Diese Reihenfolge gab es noch nie (Kartenspiel, 44,1 s) | `karten/renders/Kartenspiel_Noir_mit_Musik_Upload.mp4` |
| Weihnachtsgeld: Warum bleibt so wenig? (43,2 s) | `weihnachtsgeld/renders/Weihnachtsgeld_Knete_mit_Musik.mp4` |
| Black Friday: Sind die Rabatte echt? (40,6 s) | `blackfriday/renders/Black_Friday_Knete_mit_Musik.mp4` |
| 3.000 € brutto: So viel bleibt dir (42,7 s) | `brutto/renders/Brutto_Netto_Knete_mit_Musik.mp4` |
| Diese 5 Gesetze haben Deutschland wütend gemacht (58,6 s) | `upload/Diese_5_Gesetze/` |
| Wem gehört eigentlich Deutschland? (77,4 s) | `upload/Wem_gehoert_Deutschland/` |
| Was wäre, wenn alle gleichzeitig ihr Geld abheben? (71,3 s) | `bankrun/renders/Bankrun_Stil1_TiltShift_mit_Musik.mp4` |
| Was ändert sich 2027 für dich? | `jahr2027/Was_aendert_sich_2027_mit_Musik.mp4` |
| Ist Merz der unbeliebteste Kanzler? (veröffentlicht am 19.11.) | `merz/Merz_unbeliebtester_Kanzler_v6_mit_Musik.mp4` |
| Wohin geht dein Rundfunkbeitrag? | `rundfunk/Rundfunk_Diorama_A3_36s_mit_Musik.mp4` |
| Wie kommt der Strom in deine Steckdose? (veröffentlicht am 17.11.) | `strom/Der_Strom_mit_Musik.mp4` |
| Der Geldautomat / Das Paket | `geldautomat/`, `paket-test/` |

Welche davon du schon hochgeladen hast, ist nur zum Teil bekannt (Merz, Strom und Silvester sind online).

### Nicht fertig oder verworfen

- **„Umtausch ist kein Recht“** (`umtausch/`, Knete, 46,9 s): am 17.12.2026 gebaut, vom Nutzer abgelehnt („gefällt mir nicht“). Danach wollte er ein ganz neues Video mit eigenem Stil, daraus wurde das Bahn-Video.
- **„A und B haben dieselbe Farbe“** (`schatten/`): Am 14.12.2026 vom PC gerendert (38,4 s, 30 fps) und geschickt. Der PC-Render war mit −15,2 LUFS etwas zu leise, die Fassung im Chat wurde um 1,2 dB auf −14 LUFS angehoben.
- **Fitnessstudio-Abos** (`fitness/`): Drehbuch und Stiltests sind fertig. Du bist zum Blitzer-Video gewechselt, das Thema passt gut für Anfang Januar.
- **Ordnungsruf-Video im Knete-Stil:** ersetzt durch das Architekturmodell.
- **„Welches Glas ist zuerst voll?“** (`glaeser/`): Thema abgelehnt.

## 8. Offene Punkte

1. **Israel:** fertig. Vor dem Hochladen die Social-Texte in `israel/social/Texte.md` noch einmal mit dem fertigen Video abgleichen.
2. **Blitzer:** Die Stelle bei etwa 60 Sekunden korrigieren, wo die Ampel den Polizisten kurz verdeckt. Den Abschnitt neu rendern und einsetzen, prüfen und schicken.
3. **Abschiebungen:** fertig. Hochladen mit den Texten aus `abschiebung/social/Texte.md`.
3a. **Grüne allein:** fertig. Hochladen mit den Texten aus `gruene/social/Texte.md` und `gruene/social/Thumbnail_gruene.png`.
4. **Ordnungsruf:** entscheiden, ob „Arschloch“ in der YouTube-Beschreibung ausgeschrieben bleibt.
5. **Rundfunkverträge Sachsen-Anhalt:** fertig gerendert (17.12.2026, neu ohne Logo unten links), Thumbnail `rundfunk_la` und Texte fertig. Offen ist nur noch, wenn möglich, ein Abgleich der zwei nicht direkt belegten Punkte mit einem Artikel (wer dagegen stimmte, Termin 2029 oder 2030).
6. **Epidemic Sound:** Seit dem 17.12.2026 meldet der Connector beim Herunterladen „keine Berechtigung“, auch bei früher genutzten Geräuschen. Bitte das Abo oder die Verbindung prüfen. Bis dahin nutzen die Videos nur Geräusche, die schon vorliegen (`israel/sfx/epidemic/`).
7. **PC-Render und GitHub:** erledigt. Der PC hat Abschiebungen am 19.12.2026 um 20:43 Uhr fehlerfrei gerendert und hochgeladen.
8. **AfD-Regierung:** Fertig und dir im Chat geschickt (21.12.2026, gerendert auf deinem PC, ein Lichtblitz der Grafikkarte bei 4,25 s entfernt). Thumbnail (`afdregierung/social/Thumbnail_afdreg.png`) und Texte (`afdregierung/social/Texte.md`) sind fertig. Bitte die Fassung aus dem Chat hochladen, nicht die aus `afdregierung/renders/`.
9. **Metricool:** Claude kann auswerten, wie deine bisherigen Videos gelaufen sind, also welche Hooks halten und wann deine Zuschauer online sind.

## 9. Ideenspeicher

- **„Nur Männer ab 45“ (nur YouTube, `maenner45/`):** fertig am 26.12.2026 in Stil 3 (Wahlabend als 2D-Motion), 61 s, liegt in `00_Hochladen/00_Nur_Maenner_ab_45_nur_YouTube`. Einträge nur für YouTube bekommen in `kit/hochladen.json` `"nur": "YouTube"`.
- **„Was wäre, wenn Deutschland aus der NATO austritt?“ (alle Kanäle):** fertig am 26.12.2026 in zwei Fassungen mit gleicher Stimme, je 63 s: `nato_fahnen2/` (32 Fahnen mit Militär) und `nato_orbit/` (Aus dem Orbit). Die erste Fahnen-Fassung (`nato_fahnen/`) war dem Nutzer zu ereignislos (zu wenig los, Musik langweilig, Kamera schwach, deutsche Flagge ohne Grund weg) und ist durch `nato_fahnen2/` ersetzt: Kampfjets, Panzer, Hubschrauber, Transportflugzeug, 31 Soldaten, Musik „Flammable Compound“. Musik tauschen ohne neues Bild: `audio_nato_fahnen2.py --musik=a|b|c`. Vor einem neuen Render dort `node nato_fahnen2/muenzphysik.mjs` laufen lassen (`muenzfall.bin` liegt nicht im Repository). Gemeinsames liegt in `nato/` (Drehbuch, Fakten, Stimme, Texte, Musik). `stoff.bin` der Fahnen liegt nicht im Repository, neu rechnen mit `node nato_fahnen/stoff.mjs 5.7`.
- **Geprüfte Ideen für alle Kanäle:** `ideen/Alle_Kanaele.md`.
- **Statistik-Ideen rund um Silvester (26.12.2026):** `ideen/Statistiken_Silvester.md`, zwölf nachgeprüfte Ideen mit Hooks und Fristen. Empfohlen ist die Sektsteuer (bis 29. oder 30.12.), die Auswahl des Nutzers steht noch aus.
**Neueste geprüfte Liste (25.12.2026):** `ideen/Shorts_Maenner_ab_45.md`, 14 Ideen für das YouTube-Publikum mit Hooks, Fristen und Quellen (Klasse 3, D-Mark, Männer ab 45 und die Wahl, Reserve der Bundeswehr, Rente und Pension und weitere).

Alle Zahlen werden vor dem Drehbuch noch einmal geprüft.

**Mit Termin**
- **Weihnachtsgeschenke:** so viel gibt Deutschland aus, mit dem Betrag pro Kopf. Bis Mitte Dezember online.
- **Handwerkerrechnung noch 2026 bezahlen:** 20 % der Arbeitskosten zählen bei der Steuer, aber nur im Jahr der Überweisung. Bis Weihnachten.
- **Wer räumt nach Silvester auf, und wer zahlt das?** Am 1. oder 2. Januar online.
- **„Ihr habt abgestimmt“** zum Silvester-Video: sobald du grob weißt, wie viele für A und für B gestimmt haben.
- **Fitnessstudio-Abos, die keiner nutzt:** Anfang Januar, das Drehbuch ist schon fertig.
- **Folgevideo zum Feueralarm,** sobald das LKA ein Ergebnis meldet.
- **Siegmund-Tracker:** Mitte März 2027, wenn die 100 Tage um sind. Was hat er geschafft?

**Politik und Aktuelles**
- Organspende: Ab 2030 ist man automatisch Spender (Widerspruchslösung).
- Neue Musterung und neuer Wehrdienst.
- Bundeshaushalt 2027 und die Zinskosten.
- Rentenbeitrag 2028 bei voraussichtlich 19,8 %.
- Reform der Ökostromförderung.

**Zeitlos**
- Rente und Umlageverfahren
- Bar oder Karte?
- GPS und Einstein
- Ampel und grüne Welle
- Der Kühlschrank macht nicht kalt
- Das Thermostat (Stufe 5 heizt nicht schneller)
- Steuerzahlergedenktag
- Weihnachtsbaum (zehn Jahre Wachstum)
- Rätsel: Wichteln, Ziegenproblem, Papier bis zum Mond, Geburtstagsparadoxon

## 10. Guthaben und Kosten

- **ElevenLabs:**
  - Eine ganze Stimme von etwa 90 bis 95 Sekunden kostet rund 800 Credits pro Take, zwei Takes also rund 1.600.
  - Ein einzelner kurzer Satz kostet etwa 30 bis 180 Credits.
  - Die Transkription für die Wortzeiten kostet nichts.
- **Higgsfield:** Am 19.12.2026 waren noch 7 Credits übrig. Ein Bild mit GPT Image 2.6 kostet 1,25 Credits, ein 3D-Modell 38 Credits (deshalb wurde das Abschiebungs-Flugzeug selbst gebaut). Claude nennt die Kosten immer vorher.
- **Claude:** Seit Mitte Dezember hast du den Max-Plan. Claude arbeitet gründlich und mit Prüf-Agenten, verschwendet aber nichts.
- **Epidemic Sound:** läuft über dein Abo. Die Sounddateien liegen aus Lizenzgründen nicht im Repository, ihre IDs stehen in den `SOUNDS.md`.

## 11. Spickzettel für Claude (Befehle)

| Zweck | Befehl |
|---|---|
| Lokaler Server (Port 8780) | `bash kit/server.sh` |
| Ein Standbild | `node kit/still.mjs "<ordner>/<seite>.html?…" <bild.jpg>` |
| Mehrere Standbilder parallel | `node kit/_stills.mjs <präfix> "<seite>?t=…" "<seite>?t=…"` (höchstens etwa 8 auf einmal) |
| Vorschau eines Abschnitts | `node kit/preview.mjs <seite> <datei.mp4> 2 <von> <bis>` (von/bis = Bildnummern bei 30 fps) |
| Mehrere Zeitpunkte einer Videoseite | `node kit/multi.mjs "<ordner>/<seite>.html" <ordner> "t1,t2,…"` |
| Ganzes Video alle 0,3 s | `node kit/sample.mjs <ordner>/<seite>.html <bildordner> 0.3 4` (mit `SKIP=1` fortsetzen) |
| Kontaktbögen (8 × 3) | `bash kit/kontaktbogen.sh <bildordner> <präfix>` |
| Vorschau mit 15 fps | `STEP=2 node kit/preview.mjs <seite> <datei.mp4> 4` |
| Fertiger Render in der Cloud (nur auf ausdrücklichen Wunsch) | `bash kit/final_cloud.sh "<ordner>/<seite>.html" <arbeitsordner> <bilder> <ordner>/mix_*_music.flac <ausgabe.mp4> 60 440` (Seite ohne `?fps=…`, nach einem Abbruch denselben Befehl noch einmal starten) |
| Angeschnittene Stationen und ruckartige Schwenks finden | `node kit/cutcheck.mjs <ordner>/<seite>.html 0.1` |
| Ton mischen | im Videoordner `python3 audio_*.py` (nutzt `kit/mix.py`) |
| PC-Auftrag | `pc-auftrag.json` mit `{"title", "folder", "task": "render"}`, mehrere Videos mit `"queue"`, anhalten mit `"pause"`. Einstellungen in `<ordner>/render.json` (60 fps, x264 CRF 14, Ton AAC 320 kbit/s) |
| Auf den PC-Render warten | `git fetch` in einer Schleife, bis ein Commit „PC-Render: …“ kommt. Danach Länge, Bildzahl, Lautheit (`ffmpeg -af ebur128`) und Kontaktbogen prüfen, „nur Effekte“ aus `mix_*_fx.flac` dazumuxen. |
| Fertiges Video prüfen (rund eine Minute) | `bash kit/film_pruefen.sh <video.mp4> <arbeitsordner>`: Länge, Bilder, Lautheit, Lichtaussetzer, Kontaktbögen und die Nahtstelle des Loops |
| Einzelne Bilder im fertigen Video austauschen | `python3 kit/bilder_ersetzen.py <fertig.mp4> <aus.mp4> <neue Bilder fNNNN.png> <Textebene oNNNN.png>`; einen kurzen Lichtaussetzer rechnet `kit/bildfix.py` aus den Nachbarbildern weg |
| Rendern auf einem gemieteten Rechner (Runpod, seit 23.12.2026) | Anleitung mit allen Entscheidungen des Nutzers in `kit/MIETRECHNER.md`. Kurz: nur private Anbieter, höchstens 0,34 pro Stunde, Karte und Preis vorher nennen und auf das Ja warten, alle Befehle in eine Freigabe bündeln, Skript `kit/mietrechner.sh` (`einrichten`, `probe`, `teil`, `ansehen`, `rendern`, `wache`). Danach das Video abholen, prüfen und den Rechner **löschen**. |
| Git | Nur auf `claude/nice-galileo-neyrpn` pushen, `kit/__pycache__` nie committen, `sfx/`-Ordner nie committen. |
