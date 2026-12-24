# Rendern auf einem gemieteten Rechner (Runpod)

Stand: 23.12.2026, erprobt mit `krieg/` (3273 Bilder, 1080 × 1920, 50 fps).

## Was der Nutzer entschieden hat

- **Stand 24.12.2026, 02:06 Uhr:** Gemietet wird nur für das Superwahljahr-Video („Nein Miete für das Wahl Video lass mich jetzt alles freigeben“). Das Kriegs-Video rendert er auf seinem PC oder in der Cloud, nicht auf einem gemieteten Rechner.
- **24.12.2026, 14:20 Uhr:** Für „Deutschland ohne Steuern“ (`ohnesteuern/`) ebenfalls freigegeben („Mach über pod“, dann „Okay passt“): RTX 4090 von einem privaten Anbieter für 0,34 $ pro Stunde, ersatzweise RTX 3090 für 0,22 $, höchstens vier Stunden, danach löschen. Das gilt nur für dieses eine Video; für jedes weitere wieder Karte und Preis nennen und auf das Ja warten.
- **24.12.2026, 16:05 Uhr:** Für dasselbe Video freigegeben („Ja mach das“): die nächste passende private Karte bis 0,34 $ pro Stunde, sobald eine frei wird, höchstens drei Stunden, danach löschen. Abgelehnt hat er vorher die RTX 5090 im Rechenzentrum für 1,39 $ („Ist zu teuer“).
- **24.12.2026, 17:45 Uhr:** „miete enfach so das es in 3-4h fertig st“. Weil privat nichts zu bekommen war, lief das Video auf einer RTX PRO 4500 im Rechenzentrum (0,72 $ pro Stunde, knapp 1 $ insgesamt), danach gelöscht. Gilt nur für dieses eine Video.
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
