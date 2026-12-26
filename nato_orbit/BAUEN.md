# „Aus dem Orbit“ (NATO-Austritt), Bauanleitung

- 63,27 s, 1080 × 1920, 50 Bilder/s, 3164 Bilder, nahtlose Schleife. Jedes Bild entsteht nur aus t (`setT`, `renderFrame`), zufallsfrei und unabhängig von der Reihenfolge.
- Ansehen: `http://localhost:8780/nato_orbit/video.html?t=5&n=24`, abspielen mit `&spiel&n=4`, ohne Text mit `&ohne`, Ladezeiten mit `&log`.
- Bilder: `node nato_orbit/film.mjs <aus.jpg> "0,2,5:7:0.2" <n> <breite|einzeln> <spalten>`; ganzer Film auf Sprünge und Flackern: `node nato_orbit/pruef.mjs 6` (gut 2 min).
- Rendern: `node render-pc.mjs nato_orbit`, 96 Teilbilder je Bild, auf der GTX 1060 im Mittel rund 0,6 s, in den Nahaufnahmen (Reichstag, Münzen) bis 1 s.

## Dateien

- `src/zeit.js`: alle Zeiten (`T`, auch für den Ton), Kamera `FAHRT`, Sonne `SONNENWEG`, Beitrittsjahre
- `src/kamera.js`: umlaufende Kurven; ein Stützpunkt nennt den angesehenen Ort, seine Bildhöhe, Flughöhe, Blickrichtung, Blickwinkel und die Bildhöhe des Erdrands (meist 556, damit der Titel im Schwarzen steht)
- `src/erde.js`: Karten backen (D = Deutschland 0,23 km je Punkt, E = Europa, G = Nordhalbkugel), Länder-Nummern, Hauptshader mit Platte, Schnee, Wolken, Luft, Schatten; `zuDaten[Nr]` = Blau, Aufleuchten, EU-Gold je Land
- `src/linien.js`: Bänder, Punkte, Beschriftungen, das Schreiben; `src/reichstag.js`, `src/muenzen.js`, `src/dinge.js`: Modelle und ihr Licht
- `src/video.js`: Mitglieder, Fäden, Zustand zur Zeit t (`setS`), Belichtung. Beim Laden wird geprüft: 32 Mitglieder, Beitrittszahlen 12 bis 32, 27 EU-Staaten, 31 übrige Hauptstädte.

## Regeln

- Deutschland liegt immer im Hellen, `ausgleich(mu)` hält Land und Platte bei jedem Sonnenstand etwa gleich hell. „Dafür“ und „Dagegen“ haben gleiche Dauer, Höhe, Sonne und gespiegelte Blickrichtung.
- Münzen: 10 zu 1.700 Stück im selben Maß (Höhe genau 1 : 170), Durchmesser und Dicke wie eine Ein-Euro-Münze, ohne Prägebild.
- Keine Bögen, die von Deutschland ausschwärmen (sehen wie Flugbahnen aus); deshalb der Kompassring bei „freier entscheiden“. „Dagegen“ zeigt denselben Ring in Blau-Weiß, der sich zu Strichen öffnet (gleiche Größe, Strichstärke und Dauer).
- Die Antwortrahmen haben keine Linien zur Karte: Sie zeigten auf West- und Ostdeutschland und wirkten politisch.
- Im Zeitraffer leuchtet ein Land kurz vor seiner Jahreszahl auf, die Zahlen wechseln hart. Namen verschwinden, bevor die Kamera losfährt.
- Die hohe Säule wächst so, dass ihre Spitze unter dem Titel stehen bleibt (`turmhoehe` in `video.js`), bis genau 1.700 Münzen erreicht sind. Neue Münzen blenden über die Teilbilder ein.
- Der Bodenschatten der Säulen wird im Hauptshader gerechnet, der Reichstag hat eine Schattenkarte (nur 7 bis 10 s). Der Hauptshader nutzt alle 16 Texturplätze: neue Karten nur im Tausch.
