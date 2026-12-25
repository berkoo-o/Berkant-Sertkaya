# Bauklotz-Stadt: Anleitung für Bausteine

Video „Deutschland ohne Steuern“, zweite Fassung in Three.js (ohne Blender). Idee: Die Stadt ist aus lackierten **Bauklötzen**. **Rote Steine = Steuergeld.** Eine rote Dominokette läuft durch die Stadt. Trifft ihr letzter Stein ein Haus, fliegen dessen rote Steine heraus und das Haus purzelt auseinander. Was von Beiträgen und Gebühren lebt, steht auf **türkisen** Steinen und bleibt stehen.

## Wünsche des Nutzers (24.12.2026)
- Die Einstürze sollen **nicht zu real wirken**: Spielzeug, das umfällt. Kein Staub, kein Schutt, keine Splitter, keine aufgerissenen Mauern. Saubere, heile Klötze, die kippen, purzeln und liegen bleiben.
- **Eine klare Bewegung je Haus**, in ein bis zwei Sekunden auf einen Blick zu verstehen, damit die Zuschauer dem Sprecher folgen können. Lieber wenige große Klötze (60 bis 200 je Haus) als viele kleine.
- Trotzdem viel Mühe: schöne Proportionen, saubere Details (Fenster, Türen, Gesimse, Schilder), jedes Haus sofort erkennbar.

## Detailreichtum (Wunsch des Nutzers vom 24.12.2026, nachdem er das erste Theater sah: „Das hat zu wenige Details“)
- Die Bewegung bleibt einfach, aber die Oberfläche ist **reich an Details**: Jeder Klotz, den man sieht, trägt etwas. Richtwert **500 bis 1500 Zierteile je Haus** (h.deko kostet fast nichts, ist reine Optik und fällt einfach mit seinem Klotz).
- Fenster: Laibung, Rahmen, Sprossen, Glas, Fensterbank, Blumenkasten oder Vorhang/Lampe dahinter, einzelne mit warmem Licht (mat 'licht', glut klein). Türen: Kassetten, Griff, Oberlicht, Stufe, Fußmatte. Wände: Sockel, Eckquader, Gesimse, Zahnschnitt, Fugenleisten, Regenrohr mit Schellen, Lüftungsgitter, Briefkasten, Hausnummer, Lampen. Dächer: einzelne Schindelreihen (viele schmale Leisten), First, Rinne, Schornstein, Dachluken, Antenne, Blitzableiter. Innenräume: Möbel, Bücher, Bilder, Lampen, Teppiche. Vorplatz: Fahnenmasten, Fahrradständer mit Rädern, Bänke, Blumenkübel, Plakatständer, Poller.
- Alles sauber gearbeitet wie bei einem hochwertigen Holzspielzeug oder Architekturmodell. Muster dafür: `src/g_theater.js` in der aktuellen Fassung.

## Look
- Referenz: `src/g_theater.js` und `vorschau/Look_Bauklotz_Theater.jpg`. Große klare Formen, leicht runde Kanten, seidenmatter Lack, warme helle Töne auf blauem Grund.
- Farben: Creme #f1e9da, Sand #e6dac4, Honigholz #d9b07c, Ton #c89a78, Schiefer #5d6b7a, Anthrazit #3c444d, Polizeiblau #3f6fa3, Salbei #9db89a, Kupfergrün #79ad9b, Gelb #e9b949, Pflaume #8a5583, Asphalt #6d7580, Laub #7faf6a, Fensterglas #4e6a7c (mat 'glas').
- **Rot #E01E2B nur für Steuer-Steine** (und das Löschfahrzeug, das ja auch aus Steuern bezahlt wird), **Türkis #17a69c nur für Beiträge und Gebühren**. Beides steht in `src/plan.js` als ROT und TUERKIS. Keine rötlichen Dächer oder Ziegel, sonst geht die Aussage verloren.
- Keine Marken, keine Wappen echter Städte, kein „function.“ im Bild. Text auf Schildern groß, kurz und in Großbuchstaben (h.schild, Inter Tight 800).

## Bauen
- `src/haus.js` (oben erklärt): `h.stein`, `h.verbund`, `h.deko`, `h.schild`. **Maße in Metern, z nach oben, z = Unterkante.** Zelle eines Hauses: Vorderseite y = 0, Haus x −8,4 … 8,4, y 0 … 10, Gehweg y −6 … 0, Fahrbahn y −12,5 … −6. Boden z = 0. Die Kamera steht vorn links (Azimut −20 … −31°, Höhe 21 … 25°) und sieht Vorderseite, linke Seite und Dach.
- Eine Datei je Haus: `src/g_<haus>.js` mit `export function bauen()` → Haus. Läuft in Node UND im Browser, also kein DOM, kein document, kein Math.random (feste Reihenfolge, gleiche Lage). `h.dauer` = Sekunden der Physik, `h.frei(k)` = Sekunde, ab der ein Klotz frei ist (Infinity = nie).
- Klötze müssen sauber aufeinanderliegen (kein Spalt, keine Überschneidung über 5 mm zwischen Klötzen, die sich lösen), sonst springen sie beim Loslassen auseinander.
- Verschiedene Flächen nie genau in dieselbe Ebene legen (Flackern): Zierteile mindestens 2 cm vorstehen lassen.
- Rote Steine werden mit `zug: {v: [x, y, z], dauer: .2}` herausgezogen und fliegen dann frei weiter. Den Anfangsschwung einer kippenden Wand geben `v` und `w` (Beispiel am Ende von g_theater.js).
- Häuser sind innen einfach, aber hübsch eingerichtet, wo man nach dem Fall hineinsieht.
- Zum Schluss liegt alles ruhig (Rest-Tempo etwa 0). Klötze bleiben in ihrer Zelle: x −13 … 13, y −11 … 14, nichts fliegt weg. Auf Straßen, die gleich ein Fahrzeug braucht, liegt nichts (siehe Auftrag).
- Liegende Dominosteine kennt die Physik schon (rechnen.mjs setzt sie als Hindernis). Der rote Stein, den der letzte Dominostein trifft, steht mit seiner Vorderfläche genau am vereinbarten Punkt, mindestens 1,1 m breit und 1,4 m hoch.

## Prüfen
```
cd /c/Users/sertk/function/steuern_domino
node --no-warnings rechnen.mjs <haus>                                     # Physik rechnen → daten/<haus>.bin/.json, druckt Aufschläge und Rest-Tempo
node bilder.mjs <haus> <ausgabe.jpg> "0,0.4,0.8,1.5,3,8" [cam] [n] [breite]   # Bilder zu diesen Einsturzsekunden nebeneinander
```
- cam = x,y,z,azimut,höhe,bildbreite,abstand[,blende], zum Beispiel `0,3,4,-26,22,25,110` (so ungefähr sieht die Kamera im Film). Für Details `n=64` und Breite 1080 mit nur einem Zeitpunkt.
- Ein Bild kostet Bruchteile einer Sekunde. Bitte trotzdem nur einen Browser gleichzeitig. Der Server auf Port 8780 läuft schon, nichts von anderen beenden.
- Testbilder in den Scratchpad, nicht ins Projekt. Nur die eigenen Dateien ändern; `haus.js`, `szene.js`, `formen.js`, `domino.js`, `plan.js`, `zeit.js`, `rechnen.mjs` gehören dem Hauptagenten (Wünsche dafür im Ergebnis nennen). Nichts committen.
- Fertig ist ein Haus, wenn du die Bilder selbst angesehen hast und ein Zuschauer es sofort erkennt, der Fall auf einen Blick klar ist und nichts ineinandersteckt oder schwebt.
