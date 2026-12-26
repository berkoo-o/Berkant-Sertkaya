# Bauanleitung „Kennst du alle 6 Zeichen an deinem Auto?“ (Nachtfahrt, Teil 2)

1080 × 1920, 50 Bilder/s, nahtloser Loop, Three.js. Teil 1 (`zeichen/`) ging viral, der Nutzer hat denselben Stil gewählt, aber **eine andere Umgebung**: eine kleine, warm beleuchtete Tankstelle an einer verschneiten Bergstraße bei Nacht, leichter Schneefall. Text, Fakten und Grenzen: `Drehbuch_Zeichen_am_Auto.md`. Toms Aufnahme ist da (Take 2, `voice/stimme.flac`, 28 Takte = 61,09 s), `src/zeit.js` enthält die echten Wortzeiten. **Jede Bewegung hängt an `im('satz', 'Wort')`, `B()` oder `E()`, nie an einer festen Sekunde.**

## Wünsche des Nutzers
- Hochwertig, realistische Materialien, viele liebevolle Details, nichts Kindisches, kein Spielzeug. Nicht düster: Hauptmotiv immer gut beleuchtet, auf dem Handy in einer halben Sekunde erkennbar.
- In jedem Satz **eine klare Hauptbewegung genau auf dem Wort**, groß in der Bildmitte. Nichts passiert länger als rund 2,5 s gar nicht. Umbauten 0,7 bis 1,15 s, wichtige Dinge danach 1,5 s ruhig stehen lassen, keine hektischen Zooms.
- Keine Fehler: nichts steckt ineinander, springt, flackert, schwebt, wird angeschnitten oder verzerrt. Übergänge sehr sauber.
- Keine Marken, keine echten Kennzeichen, kein „function.“. Das Zeichen 6 (Pfeil) wird **nirgends** aufgelöst: keine Tankklappe, kein Tankdeckel im Bild, kein Hinweis auf eine Seite.

## Maße und Achsen (Weltmaß = Maß am Auto, Meter)
Das rote Auto (`auto.js`, 4,16 × 1,78 × 1,48 m) steht fest: Nullpunkt = Mitte auf dem Boden, **Front nach +y**, rechts +x, oben +z. Heck bei y ≈ −2,08, Vorderachse y 1,29, Hinterachse −1,27, Radmitte x ±0,765, Radradius 0,318. Unser eigenes Auto (nur sein Scheinwerferlicht) steht hinter dem roten Auto bei y < −4. Der Film benutzt die **linke Seite** (x < 0, Fahrerseite), also das linke Vorderrad.

## Ablauf (eine Fahrt, zwei verdeckte Übergänge)
1. **siegel** (Bild 0): Heck im Scheinwerfer, Kennzeichen groß und ganz im Bild. Ruhig näher; auf „Siegel“ glimmt das Siegel kurz auf, auf „Geheimcode“ rollt sich die silberne Deckschicht an der Ecke auf, darunter leuchten drei Zeichen und ein kleiner Pixelcode (erfunden).
2. **code**: Auf „Online-Abmeldung“ tastet ein feiner Lichtstrahl bzw. ein Handy den Code ab; auf „freikratzt“ kratzt eine Münze den Rest frei, Silberkrümel fallen; auf „ungestempelt“ erlischt das bunte Wappen, das Siegel wird grau und leer.
3. **fuenf**: Kamera zieht zurück und steigt: das ganze Auto an der Tankstelle. Auf „Fünf“ bis „noch“ gehen nacheinander fünf kleine Lichtpunkte am Auto an (Plakette, zweimal Reifen, zweimal Cockpit), auf „selbst“ pulsiert der letzte.
4. **balken**: Nahaufnahme der gelben Prüfplakette (Anlage IX StVZO: Zahlen gegen den Uhrzeigersinn, 9 oben, 12 mit schwarzem Feld von 11 bis 1 auf 9 Uhr, Mitte 27). Auf „Stundenzeiger“ legt sich ein feines leuchtendes Zifferblatt darüber und der Balken wird als Zeiger betont; auf „neun“ rastet er ein; auf „September“ leuchtet die 9 oben auf.
5. **ms** → **reicht** → **alpine** → **dot**: Fahrt an der linken Seite entlang zum Vorderrad im Schnee. M+S im Streiflicht; auf „Schnee“ Pulverschnee auf Profil und Schulter; auf „nicht“ (Satz reicht) verliert M+S sein Licht; auf „Berg“ ist das Rad ruhig weitergedreht, Alpine-Symbol im Licht; auf „Ende“ bzw. „Alter“ das ovale Feld mit 1024, auf „Zehn“ leuchtet 10, auf „vierundzwanzig“ 24, auf „Woche“ kurz die 10, am Schluss beide. Das Rad dreht sich, weil das Lenkrad bzw. das Auto minimal rollt: glaubwürdig und langsam.
6. **Übergang 1 (verdeckt):** Kamera steigt zur Fahrerscheibe, sie ist mit **Eisblumen** bedeckt und füllt das ganze Bild; das Eis taut von der Mitte her auf, dahinter ist das Cockpit. Außenwelt und Innenraum sind zwei getrennte Gruppen, umgeschaltet wird nur, solange das Eis alles verdeckt.
7. **hufeisen**: Kombiinstrument, auf „Hufeisen“ geht die gelbe Leuchte an (unten offener Reifenquerschnitt, geriffelte Lauffläche, Ausrufezeichen), auf „Reifendruck“ wird sie groß und das Hufeisen als Reifen im Schnitt verständlich.
8. **umfrage**: Der Zeiger des Rundinstruments läuft auf 32, dabei leuchten 32 von 100 Teilstrichen auf.
9. **pfeil**: Kamera gleitet zur Tankanzeige: Zapfsäulen-Symbol, daneben ein kleines gefülltes Dreieck, das ruhig pulsiert. **frage**: Es bleibt stehen, daneben ein dezentes Fragezeichen.
10. **naht / Übergang 2 (verdeckt):** Kamera schwenkt ruhig zum Innenspiegel. Darin sieht man unsere Scheinwerfer hinter dem Auto; das warme Licht wächst, füllt das Bild, und im Abklingen stehen wir wieder vor dem Kennzeichen, das Siegel ist heil. Lage und Geschwindigkeit der Kamera am Ende = am Anfang (das äußere Kamerastück läuft durchgehend über die Naht).

## Module und Dateien
- `src/zeit.js` (erzeugt, nicht ändern) · `src/werk.js` (Bühne: Licht, Schneefall, Belichtung, Scheinwerferkegel) · `src/bau.js`, `src/auto.js` (aus Teil 1 übernommen, hier frei änderbar) · `src/tankstelle.js` (Umgebung)
- `src/heck.js` (Kennzeichen, Siegel, Plakette) · `src/rad.js` (Vorderrad mit Prägungen) · `src/cockpit.js` (Innenraum, Instrumente, Spiegel) · `src/eis.js` (Eisblumen-Scheibe)
- `src/fahrt.js` (Kamera, dazu die Zeiten der verdeckten Übergänge `EIS` und `LICHT`) · `src/ov.js`, `src/leiste.js` (Text, Zeichenleiste) · `src/video.js` (setzt alles zusammen)
- **Modul:** `export function bauen(D) {… return {g, stelle(t), kamera, ereignisse, innen};}` mit `D = {w, lampe, M}` (`M` = schon geladene Module, Reihenfolge tankstelle, heck, rad, cockpit, eis). `g` = Gruppe in Weltmaß, `stelle(t)` stellt alles für Sekunde t **unabhängig von der Reihenfolge der Bilder**, `ereignisse` = `[{t, bis, art, staerke}]` für den Ton, `innen: true` für das Cockpit (nur innen sichtbar), `innen: 'beide'` für Tankstelle und Scheibe (immer sichtbar), sonst nur außen. `stelle(t, innen)` bekommt mit, ob gerade die Innenansicht gilt; das Auto von außen blendet sich dann aus. **Innenraum und Auto benutzen dieselben Weltmaße**: Das Cockpit sitzt genau im roten Auto, durch die Frontscheibe sieht man die Tankstelle.
- **Kamera:** `kamera: [[t, x, y, z, az, ho, breite, abstand, blende, {…}], …]` wie in `zeichen/src/strecke.js` erklärt: Ziel (x, y, z), az = 0 schaut nach +y, az < 0 steht links, `breite` = Bildbreite am Ziel in m, `blende` = Linsenradius in m. Stützen an Wortzeiten hängen.
- **Bildaufbau:** Zeichenleiste y 288 bis 336, Titel ab y 366 bis 620, Hauptmotiv zwischen y 640 und 1370, x 60 bis 1020 (rechts unten ab y 950 liegen bei x > 895 die Knöpfe), Untertitel und Quelle y 1390 bis 1575.
- Rechenzeit je Bild mit 96 Teilbildern höchstens rund 1,2 s. Schriften auf Canvas vorher mit `document.fonts.load()` laden.

## Arbeitsregeln
- Server läuft auf Port 8780 (nicht starten, nicht beenden). GTX 1060 mit 6 GB, 16 GB RAM: je Agent höchstens ein Browser gleichzeitig, zum Prüfen wenige Teilbilder und kleine Bilder, Browser immer schließen.
- Nur die eigenen Dateien ändern. Nichts committen oder pushen. `zeichen/` nur lesen. Python: `"$LOCALAPPDATA/Programs/Python/Python313/python.exe" -X utf8`. Lange Befehle als Datei schreiben, Temporäres nach `C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/autozeichen/<name>/`.
- Eigene Bilder mit Read ansehen und streng beurteilen. Zwei bis drei Runden, keine endlose Feinarbeit.
