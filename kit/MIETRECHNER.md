# Rendern auf einem gemieteten Rechner (Runpod)

Stand: 23.12.2026, erprobt mit `krieg/` (3273 Bilder, 1080 × 1920, 50 fps).

## Was der Nutzer entschieden hat

- **Stand 24.12.2026, 02:06 Uhr:** Gemietet wird nur für das Superwahljahr-Video („Nein Miete für das Wahl Video lass mich jetzt alles freigeben“). Das Kriegs-Video rendert er auf seinem PC oder in der Cloud, nicht auf einem gemieteten Rechner.
- **24.12.2026, 14:20 Uhr:** Für „Deutschland ohne Steuern“ (`ohnesteuern/`) ebenfalls freigegeben („Mach über pod“, dann „Okay passt“): RTX 4090 von einem privaten Anbieter für 0,34 $ pro Stunde, ersatzweise RTX 3090 für 0,22 $, höchstens vier Stunden, danach löschen. Das gilt nur für dieses eine Video; für jedes weitere wieder Karte und Preis nennen und auf das Ja warten.
- **24.12.2026, 16:05 Uhr:** Für dasselbe Video freigegeben („Ja mach das“): die nächste passende private Karte bis 0,34 $ pro Stunde, sobald eine frei wird, höchstens drei Stunden, danach löschen. Abgelehnt hat er vorher die RTX 5090 im Rechenzentrum für 1,39 $ („Ist zu teuer“).
- **24.12.2026, 17:45 Uhr:** „miete enfach so das es in 3-4h fertig st“. Weil privat nichts zu bekommen war, lief das Video auf einer RTX PRO 4500 im Rechenzentrum (0,72 $ pro Stunde, knapp 1 $ insgesamt), danach gelöscht. Gilt nur für dieses eine Video.
- **25.12.2026, 05:26 Uhr:** Freigegeben („Ja dann nimm von Rechenzentrum“): RTX 4090 im Rechenzentrum für 0,89 $ pro Stunde für vier Videos (`zeichen/`, `neuwahl/`, `neuwahl_studio/`, `zugewandert/`), zusammen höchstens vier Stunden (3,56 $), der Rechner wird nach jedem Video gelöscht und schaltet sich spätestens nach einer Stunde selbst ab. Private Karten waren nicht frei. Gilt nur für diese vier Videos.
- **31.12.2026, 15:38 Uhr:** Für den Jahresrückblick (`rueckblick2026/`) freigegeben („Ja einfach dann mieten“): private Karte bis 0,34 $ pro Stunde, danach löschen. 15:56 Uhr: Falls keine private Karte frei ist, auch die RTX 4090 im Rechenzentrum für 0,89 $ pro Stunde, höchstens vier Stunden („Yo“ auf die Frage danach). 16:28 Uhr: private RTX 5090 für 0,69 $ pro Stunde, höchstens vier Stunden („Ja einfach mieten das Video soll 20 Uhr Upload bereit sein“); sie war beim Mieten nicht mehr frei. Alles gilt nur für dieses eine Video. Gemietet: 16:31 Uhr private 4090 (0,34 $), deren Karte Blender nicht fand (`nvidia-smi` sah sie, CUDA und OptiX nicht, Treiber 595.112, Gerätedateien „nobody“), nach sechs Minuten gelöscht; 16:37 Uhr 4090 im Rechenzentrum EUR-IS-2 (0,89 $).
- **01.01.2027, 10:05 Uhr:** Für die neuen direkten Übergänge im Jahresrückblick (`rueckblick2026/`) freigegeben („Ja jetzt Miete mal was“): RTX 4090 im Rechenzentrum für 0,89 $ pro Stunde, höchstens zwei Stunden, danach löschen. Gelaufen von 10:12 bis 10:44 Uhr (rund 0,48 $), danach gelöscht, Guthaben 7,00 $. Gilt nur für dieses Video.
- **01.01.2027, 17:55 Uhr:** Für das Silvester-Video (`silvester_bilanz/`) freigegeben („Ja, mieten und rendern“): RTX 4090 im Rechenzentrum für 0,89 $ pro Stunde, ersatzweise RTX PRO 4500 für 0,72 $, höchstens zwei Stunden, danach löschen. Gelaufen von 17:57 bis 18:34 Uhr (0,54 $, 2618 Bilder in 1080 × 1920 mit 48 Abtastungen und vier Blendern, Rendern samt Filter und Schnitt 33 Minuten), danach gelöscht, Guthaben 6,45 $. Ablauf in `silvester_bilanz/miete.sh`. Gilt nur für dieses eine Video.
- Nur **private Anbieter** („Private nehmen“, bei Runpod `cloud: COMMUNITY`). Eine Karte im Rechenzentrum hat er abgelehnt.
- Genommen wird die schnellste freie Karte, die **höchstens 0,34 pro Stunde** kostet („Die schnellsten Karten bis 0.34€“). Karte und Stundenpreis immer vorher nennen und auf das Ja warten; ändert sich der Preis, noch einmal fragen.
- Viele einzelne Freigaben stören ihn. Jeder Befehl auf dem Rechner (`exec-pod`) braucht eine eigene Freigabe, deshalb alles in **einen** Befehl bündeln und vorher sagen, was er tut.
- Auf den Rechner kommt nur das öffentliche Projekt, nie ein Passwort oder Schlüssel. Er bekommt keine Aufträge, die er sich selbst aus dem Projekt holt; jeder Ablauf wird vorher offen genannt und einmal gestartet.

## Rechner

- Mindestens CUDA 13.0 verlangen (Blender 5.3 braucht den NVIDIA-Treiber ab 580), Ubuntu 24.04, 40 GB Platte ohne zusätzlichen Speicher, Port `8000/http`, Umgebungsvariable `NVIDIA_DRIVER_CAPABILITIES=all`, `stopAt` als Notbremse.
- Freie private Karten nur mit `get-gpu-type` oder `list-gpu-types` und `cloud: COMMUNITY` suchen. `get-capacity` mischt den Bestand der Rechenzentren mit dem privaten Preis und zeigt deshalb Karten als frei an, die sich privat nicht mieten lassen (24.12.2026, viele vergebliche Versuche).
- Kommt trotz freier Karte „no longer any instances available“, mit kleinerer Platte noch einmal versuchen: Am 24.12.2026 ging dieselbe RTX 4090 mit 40 GB nicht und mit 20 GB sofort. Für 3400 Bilder in 810 × 1440 braucht es rund 19 GB, für 1080 × 1920 mehr.
- Meldet die Einrichtung „OPTIX geht nicht: keine Karte“ und „CUDA geht nicht: keine Karte“, obwohl `nvidia-smi` die Karte zeigt, ist der Treiber des Vermieters defekt (`cuInit` 999, `/dev/nvidia-uvm` mit Ein-/Ausgabefehler). Von innen lässt sich das nicht beheben: sofort löschen und einen anderen Rechner nehmen. Betroffen war eine RTX 4090 mit 18 Kernen und 94 GB Speicher.
- Das nackte Ubuntu hat kein `curl` und keine Zertifikate: zuerst `apt-get install -y curl ca-certificates`.
- Ohne zusätzlichen Speicher ist die Platte nach dem Anhalten leer. Alles vorher abholen, danach den Rechner löschen.

## Ablauf

1. `kit/mietrechner.sh` mit curl holen, dann `einrichten <ordner>` (5 bis 8 Minuten) und `wache <stunden>`.
2. `probe <ordner>`: Zeit je Bild und Kontaktbogen.
3. `teil <ordner> S1,U,…`: Szenen, die schon fertig sind, in Endqualität rendern, während an den anderen noch gearbeitet wird.
4. `ansehen <ordner>`: Stand, Protokoll und kleine Bilder unter dem geheimen Pfad ansehen (nur lesen, braucht keine Freigabe). Der Pfad steht nie im Projekt.
5. Neuen Stand holen (`einrichten`), dann `rendern <ordner>`. Das fertige Video liegt in Teilen zu 45 MB mit Prüfsummen zum Abholen bereit.
6. Das abgeholte Video prüfen: `bash kit/film_pruefen.sh <video.mp4> <arbeitsordner>`. Einzelne Bilder tauscht `kit/bilder_ersetzen.py` aus, ohne dass der Rechner noch laufen muss.
7. Über Nacht geht das in einem einzigen, vorher genannten Befehl: auf `teil` warten, Stand einmal holen, `rendern`, dazu der Film ohne Text für spätere Korrekturen, eine Stunde Zeit zum Abholen, abschalten.

## Three.js-Videos

Stand: 25.12.2026, noch nie auf einem gemieteten Rechner gelaufen. Auf dem PC geprüft sind das Rendern, die Wiederaufnahme, der Neustart nach einem Absturz, der Schnitt und der Ablauf; die Suche nach der Grafikkarte unter Linux lässt sich nur dort prüfen. Auch hier gilt: Karte und Preis nennen und auf das Ja warten.

1. **Vor dem Mieten auf dem PC** `node kit/render_three.mjs pruefen <ordner> …` starten. Es meldet, was auf GitHub noch fehlt (Tondatei, geänderte Skripte). Der Mietrechner bekommt nur, was gepusht ist. Eine fehlende Tondatei hält das Rendern nicht auf, das Video heißt dann `…_ohne_Ton.mp4`, und der Ton lässt sich auf dem PC ergänzen.
2. **So aussehen lassen wie auf dem Mietrechner:** `GPU_WIE_MIETE=1` vor jedem Skript mit `kit/gpu.mjs` (zum Beispiel `GPU_WIE_MIETE=1 node zeichen/film.mjs …`) zeichnet auf dem PC über Vulkan. Beim Zeichen-Video hatte die nasse Straße dabei am 25.12.2026 eckige Flecken. Schuld ist die Streufunktion `fract(p * vec2(123.34, 345.45))`; mit `p = floor(p + .5);` als erster Anweisung verschwinden sie.
3. **Rechner:** Image `ubuntu:24.04`, RTX 4090, 8 bis 16 Kerne, 40 GB Platte (ein Video braucht während des Renderns rund 8 bis 11 GB), Port `8000/http`, `NVIDIA_DRIVER_CAPABILITIES=all`, `stopAt` als Notbremse. CUDA 13.0 ist hier nicht nötig.
4. **Startzeile** (Befehl des Containers, Ordner anpassen):

```bash
bash -c 'apt-get update -qq; apt-get install -y -qq curl ca-certificates; cd /root && curl -fsSL --retry 5 -O https://raw.githubusercontent.com/berkoo-o/Berkant-Sertkaya/claude/nice-galileo-neyrpn/kit/mietrechner_three.sh && WACHE=4 bash mietrechner_three.sh alles zeichen neuwahl; sleep infinity'
```

`alles` richtet ein, sucht die Startweise, mit der Chromium wirklich auf der NVIDIA-Karte zeichnet (sonst bricht es ab), macht erst alle Proben und rendert dann ein Video nach dem anderen. `WACHE=4` hält den Rechner nach vier Stunden an, auch wenn noch gerechnet wird; ohne zusätzlichen Speicher ist die Platte danach leer, also genug Zeit zum Abholen einrechnen. Nach einem Push dauert es bis zu fünf Minuten, bis GitHub unter dieser Adresse die neue Fassung des Startskripts ausliefert.

5. **Zusehen und abholen:** Das Containerprotokoll nennt kurz nach dem Start die Adresse mit dem geheimen Pfad. `stand.txt` zeigt Fortschritt und Protokoll, `probe_<ordner>.jpg` den Kontaktbogen, `bild_<ordner>.jpg` das neueste Bild, `liste.txt` alle Dateien. Das fertige Video liegt in `video_<ordner>_<uhrzeit>/` in Teilen zu 45 MB mit `pruefsummen.txt`, dazu ein Kontaktbogen und `naht_….jpg` (letztes Bild links, erstes rechts). Zusammensetzen: `cat <name>.mp4.part* > <name>.mp4`.
6. **Einzeln:** `einrichten <ordner> …`, `probe`, `rendern`, `stand`, `wache <stunden>`. `rendern` macht nach einem Abbruch dort weiter, wo es aufgehört hat. Ändert sich eine geladene Datei, die Adresse oder die Grafikkarte, zählen die alten Bilder nicht mehr.
7. **Stellschrauben:** `TABS` (Bilder gleichzeitig; ohne Angabe halb so viele wie Kerne, höchstens acht, begrenzt durch den Grafikspeicher), `JE_BROWSER` (Tabs je Browser), `CRF` (14 wie `render-pc.mjs`, das den Wert `crf` aus `render.json` nicht beachtet), `MB` (95; ist das Video größer, folgt ein zweiter Durchgang mit passender Bitrate), `ZUSATZ` (weitere Projektordner, falls eine Seite daraus lädt).

## Wenn Blender auf der Karte abstürzt

Am 24.12.2026 ist in einer Probe (RTX 3090 Ti, OptiX) ein Blender ohne Fehlermeldung ausgestiegen, auf dem Prozessor lief dieselbe Stelle 16-mal sauber. Seitdem macht `kit/blender_pc.mjs` nach einem Absturz sofort im selben Abschnitt weiter, abwechselnd von vorn und von hinten (`ZURUECK=1` in `run.py`, für neue Szenen übernehmen). Was dann noch fehlt, versucht es einzeln, danach mit CUDA statt OptiX und bei höchstens 60 Bildern mit dem Prozessor. In `blender.log` steht dafür je eine Zeile mit `ABBRUCH`.

## Nur neu rendern, was sich geändert hat

- Jede Szene hat einen Fingerabdruck aus ihrem Skript, allen Modulen, die sie importiert, und den Datendateien, die darin vorkommen. Ändert sich ein gemeinsames Modul (zum Beispiel `kzlib.py`), wird alles neu gerendert. Kurz vor Schluss deshalb nur noch die Datei der einen Szene anfassen.
- Eine Datendatei, die in keinem Modul genannt wird, zählt für alle Szenen.
- Sind nur einzelne Bilder betroffen, hilft in `render.json` unter `blender`: `"gleich": {neuer Abdruck: alter Abdruck}` (alte Bilder gelten weiter) und `"neu": {neuer Abdruck: [[793, 853]]}` (nur diese Bilder neu). Vorher Bild für Bild vergleichen, welche Kamera- und Objektwerte sich wirklich ändern.

## Kosten beim Kriegs-Video

Ein Rechner (RTX 3090, 0,22 $ pro Stunde), 23.12.2026 von 17:39 bis 22:01 Uhr, zusammen knapp 1 $. Danach gelöscht, es läuft nichts mehr. Guthaben danach 14,02 $.

## Gemessen (RTX 3090, 0,22 pro Stunde, drei Blender nebeneinander)

| Szene | Abtastungen | Zeit je Bild |
|---|---|---|
| Autobahn, Bahnhof, Schulhof, Garage | 32 bis 56 | rund 2,0 s |
| Stollen mit Stahlfässern | 48 | rund 2,8 s |
| Stolleneingang mit Menschenmenge | 40 | rund 2,7 s |

Das ganze Kriegs-Video (3273 Bilder in 1080 × 1920 mit 50 Bildern je Sekunde) hat so gut zwei Stunden gerechnet. Danach kommen noch rund 30 bis 40 Minuten für Rauschfilter, Textebene und Schnitt dazu. Seit dem 23.12.2026 abends ist der Rauschfilter dreimal so schnell, damit bleiben etwa 15 bis 20 Minuten.

Beim Kriegs-Video ist nach dem Filter eine einzelne Aufnahme der Textebene gescheitert („Unable to capture screenshot“), und der zweite Versuch musste den ganzen Filter wiederholen. Deshalb gilt jetzt: Die Textebene kommt vor dem Filter, ein misslungenes Textbild wird mit neuem Browser wiederholt (`kit/textebene.mjs`), und fertig gefilterte Bilder gelten nach einem Abbruch weiter. Liegt nur der Rohfilm ohne Text vor, macht `kit/rohfilm_fertig.py` daraus in einem Durchgang das fertige Video (Filter, Textebene, Schnitt, Ton).

## Gemessen beim Miniaturstadt-Video (24.12.2026)

RTX PRO 4500 Blackwell mit 8 zugeteilten Kernen und 62 GB Speicher, fünf Blender nebeneinander, 810 × 1440 mit 16 Abtastungen: Einrichten 1,5 Minuten, Probe 8 Minuten, alle 3382 Bilder samt Filter, Textebene und Schnitt 62 Minuten. Der Aufbau der Szene dauert 8 Minuten, weil fünf Programme gleichzeitig bauen. Die ganze Miete lief 77 Minuten.

### Erfahrungen vom 25.12.2026 (Three.js auf der RTX 4090 im Rechenzentrum, 0,89 $/h)
- „Geheime Zeichen“ (n = 96) lief mit 7 bis 8 Bildern/s, die Neuwahl im Plenarsaal (n = 64) mit 14 bis 15. Einrichten 1,5 Minuten, Render 4 bis 7, Schnitt 2 bis 4 Minuten. Beide Videos zusammen kosteten mit aller Fehlersuche 0,77 $.
- **Pinker Grund hinter Schrift:** Ganz leere (durchsichtige) Kacheln von Schrifttexturen werden dort in den verkleinerten Texturstufen pink, auf dem PC nie. Abhilfe: Zeichenflächen zuerst mit `rgba(0,0,0,.004)` füllen (eingebaut in `neuwahl/src/bau.js`, `neuwahl_studio/src/bau.js`, `zugewandert/src/kleider.js`).
- Die Zeile „nicht bitgleich (Abstand … dB)“ der Probe ernst nehmen: unter etwa 60 dB stimmt etwas nicht, dann `probe_<ordner>.jpg` und die Bilder vergleichen. Normal sind 75 bis 110 dB.
- Startweise `gl-egl` taugt nicht, die Textebene bekommt schwarze Balken. `GPU_LINUX_ART` von Hand wird von `gpu_three` überschrieben.
- Das Speicherleck in `render_three.mjs` (Absturz nach rund 1.100 Bildern) ist behoben. Beim Beenden über `exec-pod` immer Prozessnummern nehmen, `pkill -f` trifft sonst den eigenen Befehl. `stopAt` beim Mieten setzen, die Notbremse im Skript greift nicht (Schlüssel fehlt).
- Wunsch vom 25.12.2026, 8 Uhr: Die übrigen Videos (schwarzes Studio, Garderobe) auf dem PC rendern.

### Erfahrungen vom 31.12.2026 (Blender, „Das ist 2026 alles passiert“, RTX 4090 im Rechenzentrum, 0,89 $/h)
- 4255 Bilder in 1080 × 1920 mit 40 Abtastungen, vier Blender nebeneinander: nach der Umstellung des Rauschfilters auf die Grafikkarte rund 0,7 bis 1,0 s je Bild statt 6,5 s.
- **Fast zwei Stunden (rund 1,60 $) verloren, weil `schrift/` fehlte:** Der Mietrechner holt nur einzelne Ordner, die gemeinsame Textebene war nicht dabei. Die Textseite wurde dadurch nie fertig, und das Programm wartete ohne Meldung. Seitdem holt `kit/mietrechner.sh` den Ordner `schrift/` immer mit, und `kit/textebene.mjs` bricht nach 60 Sekunden ab und nennt die fehlenden Dateien.
- Steht im Protokoll länger als fünf Minuten dieselbe Zeile, sofort mit `ps` und den Dateizeiten nachsehen. Eine Zeile wie „Schreibe die Textebene …“ heißt nicht, dass wirklich gearbeitet wird.
- `kit/textebene.mjs` nimmt jetzt mit bis zu acht Browsern zugleich auf (rund 40 Bilder je Sekunde mit vier Browsern).
- Der Rechner lief von 16:37 bis 20:08 Uhr (3,5 Stunden, rund 3,20 $ mit der abgebrochenen ersten Karte) und ist gelöscht. Ohne den Stillstand wären es rund 1,60 $ gewesen.
- `kit/hochladen.mjs`: ffmpeg 8 sucht beim zweiten Durchgang sonst auch für den Ton eine Logdatei, deshalb `-pass:v` und `-passlogfile:v`.

### Erfahrungen vom 01.01.2027 (Blender, direkte Übergänge im Jahresrückblick, RTX 4090 im Rechenzentrum, 0,89 $/h)

- **Ohne Fehlversuch:** Einrichten in gut einer Minute, 2.098 Bilder (1080 × 1920, 48 Abtastungen) mit vier Blendern nebeneinander in gut 27 Minuten samt Mischen, also rund 75 Bilder pro Minute. Vorher lief alles einmal klein auf der Cloud aus einem frischen Auszug des Repositorys (`git archive`), dadurch fehlte nichts.
- **Muster für „nur einzelne Strecken neu“:** `rueckblick2026/ue_miete.sh` (Ablauf auf dem Rechner), `ue_rechnen.py` (Warteschlange, Wiederholung, Mischen), `zusammen.py` (setzt die Strecken in das fertige Video ein). Jeder fertige Übergang wird sofort abgeholt, die Prüfsummen werden vor dem Löschen verglichen.
