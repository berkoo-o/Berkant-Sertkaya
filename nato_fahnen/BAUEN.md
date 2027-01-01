# 32 Fahnen im Morgenlicht (NATO-Austritt, Film 1)

63,27 s = 3164 Bilder bei 50 Bildern/s, nahtlose Schleife, 1080 × 1920. Zeiten der Sätze, Texte und Stimme liegen gemeinsam mit `nato_orbit/` in `nato/`.

## Befehle

- Server: `node kit/server.mjs`, Seite `http://localhost:8780/nato_fahnen/video.html` mit `?t=<s>`, `?n=<Teilbilder>`, `?k=<Maßstab>`, `?ohne` (ohne Text), `?spiel` (abspielen, dazu etwa `&n=3&k=0.3`)
- Bilder: `node nato_fahnen/film.mjs <aus.jpg> "0,5,9" 24 360 8`, volle Bilder mit Breite `einzeln`
- Stoff neu rechnen: `node nato_fahnen/stoff.mjs 5.7` (alles) oder `node nato_fahnen/stoff.mjs 5.7 nur0` (nur die deutsche Flagge an der Nahtstelle, nötig nach jeder Änderung an `flaggeHinab` oder `flaggeHinauf`)
- Rendern erst nach dem „Go“ mit `node render-pc.mjs nato_fahnen`, Einstellungen in `render.json`

## Dateien

- `src/zeit.js`: Tabelle `T` mit allen sichtbaren Bewegungen und den Fahrten der Kamera (`T.kamera`), daraus liest auch der Ton
- `src/kern.js`: Rechenhelfer, Himmel, Dunst, Sonne, Material. Der Dunst liest die Sonnenrichtung aus `scene.fog.color`
- `src/platz.js`: 32 Masten auf einer Parabel, Sockel, Namensschilder, Europamast, Laub, Bäume. `aG` = Licht am Mastfuß je Mast
- `src/fahnen.js`, `src/flaggen.js`, `src/tuch.js`, `stoff.mjs`, `stoff.bin`: Flaggen, Stoff und Beitrittsjahre. Wehen läuft in Runden von L/6, dadurch passt es über die Naht
- `src/boden.js`: nasser Granit, Einlagen aus Messing (Textur: Rot = Messing, Grün = dunkle Platte, Blau = Lage auf der Lichtspur), Bänder der NATO und der EU
- `src/brief.js`, `src/muenzen.js` (10 und 34 × 50 Münzen, echte Größe), `src/reichstag.js`
- `src/kamera.js`: 19 Lagen, dazwischen eine Fahrt. `still()` = waagerechter Blick mit senkrechten Masten, `auf()` = geneigter Blick auf einen Punkt
- `src/video.js`: Sonne, Ereignisse, Belichtung (Mittel aus n Teilbildern), Schnittstelle `setT`, `renderFrame`, `TOTAL`

## Regeln, die leicht kaputtgehen

- Umgeschaltet wird nur, was gerade nicht im Bild ist: Flaggen auf 1949 bei 7,05 s, deutsche Flagge weg bei 5,15 und 29,2 s, Europamast und Europaflagge weg bei 33 s, Brief und Weg weg bei 8,4 s und wieder am Sockel ab 61,5 und 61,9 s, Münzen von 33,2 bis 45,3 s. Wer die Kamera ändert, prüft diese Stellen.
- Alles andere blendet weich: In `bild()` fehlt etwas nur in einem Teil der Teilbilder (`ohneFahnen`, `nahDran`, `briefDa`, `wegDa`). Weg und Brief sind bei „Raus: 1 Schreiben“ von 42,75 bis 46,1 s da.
- Auf Sonnenuhr, Fristentafel, hinter den Münzen und bei Dafür und Dagegen spiegeln sich keine Flaggen im Boden (`RUHIG`), sonst liegen rote Flecken auf dem Stein. Hinter den Münzen (`nahDran`) sind helle Glanzpunkte begrenzt, sonst flimmert die Unschärfe.
- Beitritte: Der Zähler ruht je Jahr (`jahrRuht`), die Flaggen starten `hissenVor` früher und sind auf ihrem Jahr oben.
- Das EU-Band läuft gerade von EU-Mast zu EU-Mast und mit Abstand an USA, Norwegen und Türkei vorbei (`EUW`), sonst wirken sie angeschlossen.
- `GL` in `video.js` dämpft den Sonnenglanz, wenn die Sonne quer durchs Bild wandert (6,8, 15, 50 und 53,7 s).
- Dafür blickt mit `GF` = 61 Grad auf freien Himmel, Dagegen mit `GD` = −33 Grad auf den Bogen der 31. Die Sonne steht jeweils 33 Grad neben der Blickrichtung, gespiegelt; Bildmitte und Boden sind gleich hell (mit `?ohne` nachmessen, wenn sich etwas ändert).
- Der Verlauf hinter dem Titel ist in `video.html` nur für diesen Film weicher und länger als in `schrift/`.
- Nach Änderungen an `flaggeHinab`, `flaggeHinauf` oder `VOR` (Stoffbilder vor t = 0, mindestens 30 × Dauer des Aufstiegs) `stoff.mjs 5.7 nur0` laufen lassen, nach jeder Änderung an `zeit.js` den Ton neu mischen.
- Beide NATO-Beträge stehen maßstäblich nebeneinander: ein Stapel zu 10 Münzen, 34 Stapel zu 50.
