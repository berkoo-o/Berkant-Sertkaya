# Direkte Übergänge von Monat zu Monat (Bauanleitung)

Wunsch des Nutzers vom 01.01.2026: keine Hochhauswand, keine Zwischenwelt. „Einfach so von einem zu den anderen, aber ein schöner Übergang.“ Und: „gib dir extra Mühe …, den Übergang zwischen Monat zu Monat richtig zu gestalten.“

## Maßstab

- Jeder Übergang ist ein **Anschluss im Bild**: Etwas aus dem alten Monat (Form, Licht, Material, Bewegung) wird an derselben Bildstelle, in derselben Größe und in derselben Bewegung zu etwas aus dem neuen Monat. Man soll im selben Moment verstehen, wo man ist.
- Die Kamera fährt ohne Halt durch: Sie beginnt in Ruhe (Anschluss an das fertige Video), wird schneller, hat im Moment der Verwandlung in beiden Szenen dieselbe Richtung und Geschwindigkeit im Bild und läuft in der neuen Szene weich aus (Anschluss an das fertige Video).
- **Nicht erlaubt:** eine reine Überblendung mit Doppelbild (man sieht zwei fremde Bilder durchsichtig übereinander), weißer oder schwarzer Blitz als Ausrede, Reißschwenk, Wirbel, Glitch, Kartenrand, Bilderrahmen, Blick über den Rand der Miniatur hinaus (schwarze Kante), ein Gegenstand, durch den die Kamera hindurchfährt, Ruckeln, Sprünge in Helligkeit oder Farbe, rote Ringe.
- Ruhig und hochwertig, kein Effektgewitter. Bei ernsten Themen (Anschlag, Wal, Krieg, Hantavirus) still und würdig.
- Man muss mitkommen: eine Bewegung zugleich. Der Übergang darf so lang sein wie sein Zeitfenster.

## Technik

- Jeder Übergang ist eine Datei `ueNN.py` mit `AB` (Zeitfenster), `AUFTRITTE` (welche Szene wann mit welcher Kamera gerendert wird) und `misch(t, hol, w)` (fertiges Bild). Muster: `ue12.py` (nur ein Rohbau, die Kuppeln decken sich dort noch nicht).
- `direkt.py`: Blicke (`basis`, `blickauf`, `mische`), deckungsgleiche Kamera (`bildort` = wo liegt ein Punkt im Bild, `richte` = Blick, bei dem ein Punkt genau an einer Bildstelle liegt, `linse_fuer` = Linse für eine gewünschte Größe im Bild). Mit `bau(m)` lassen sich kleine Dinge an eine Miniatur hängen (bewegte Objekte mit `m.an(obj, bewegt=True)`), `licht(t)` und `zeit(t)` steuern Helligkeit und Zeit der Miniatur. Diese Importe stehen **in** den Kamerafunktionen (wie in `ue12.py`), weil `misch` ohne Blender läuft.
- `ueb.py`: Zoom, Zoom- und Bewegungsunschärfe, Überblendung in Lichtwerten, Überstrahlen, Kreismaske, Originalfotos. Eigene Masken (Wasserlinie, Risse, Ring, Lamellen) baut jeder Übergang selbst mit numpy/cv2; sie müssen für jede Bildbreite gleich aussehen (in Bildbreiten rechnen) und nur von t abhängen (kein Zufall ohne festen Startwert).
- Zeiten sind Filmsekunden aus `filmplan.py`. Ganz am Anfang von `AB` ist das Bild genau das des fertigen Videos, ganz am Ende auch (Kamera = `b`, Geschwindigkeit wie dort).
- Schärfe: Die Blicke haben Blende und Schärfepunkt. Ein Fach ist 1 breit, 1,2 tief, 1,25 hoch; Ränder nicht zeigen.

Probe als Standbilder und als Film (immer aus diesem Ordner, mit dem Python aus `/tmp/claude-0/s/292135342584/scratchpad/kz/venv/bin/python`):

    KERNE=2 <python> schau_ue.py ue12 270 6 25 /tmp/claude-0/s/292135342584/scratchpad/kal/u12 nur=77.5,77.8,78.0,78.12,78.64 neu=a,b
    KERNE=2 <python> schau_ue.py ue12 270 6 25 /tmp/claude-0/s/292135342584/scratchpad/kal/u12 neu=a,b

Der zweite Aufruf rendert den ganzen Übergang mit 25 Bildern/s und hängt das fertige Video davor und dahinter (`clip.mp4`, dort noch mit Schrift). `bogen.jpg` zeigt beides als Kontaktbogen.

## Die Übergänge

| Datei | Fenster | von → nach | Idee |
|---|---|---|---|
| ue01 | 0,00–6,55 | Einstieg → Januar | Flug durch das Jahr: In jedem Monat wächst der hellste Lichtpunkt oder das runde Hauptmotiv und öffnet den nächsten Monat. Bei „vergessen“ (5,04) gehen im Oktober die Lichter aus, im Dunkeln geht der Suchscheinwerfer des Hubschraubers an: Januar. |
| ue02 | 15,85–17,00 | Berlin ohne Strom → Öltanker am Golf | Die einzige Kerze im dunklen Haus wird zur Abendsonne über dem Tanker. |
| ue03 | 21,85–23,00 | Zapfsäule im Regen → Wal in der Ostsee | Die Kamera sinkt an der Zapfsäule zur nassen Fahrbahn, der Wasserspiegel steigt über das Bild; unter Wasser wird es ostseegrün, die Kamera taucht beim Wal wieder auf. |
| ue04 | 27,90–29,05 | Foto der Bucht → Raumkapsel vor dem Mond | Vom stillen Wasser hinauf in den Himmel, er wird dunkel, Sterne kommen, der Mondrand schiebt sich herein. |
| ue05 | 33,35–34,50 | Originalfoto der Erdsichel → Kreuzfahrtschiff | Die Kamera fällt auf die Erde zu, durch die Wolken hindurch, hinunter aufs Meer zum Schiff. |
| ue06 | 37,95–39,10 | Bucht mit Schiff → ausgetrockneter Fluss | Das Meer trocknet aus: vom Boot aus laufen Risse über die Wasserfläche, aus Wasser werden Schollen; das gestrandete Ruderboot liegt, wo eben das Boot war. |
| ue07 | 41,85–43,25 | heiße Sonne → WM-Pokal | Die weiße Sonnenscheibe wandert in die Mitte und wird zur goldenen Weltkugel des Pokals. |
| ue08 | 50,45–51,60 | Kerzen → Flughafen bei Nacht | Die Schärfe geht verloren, aus den Flammen werden weiche Lichtkreise, dieselben Kreise sind die Lichter des Flughafens, das Bild wird wieder scharf. Still, ohne Effekt. |
| ue09 | 57,45–58,60 | Originalfoto der Sonnenfinsternis → Wahlraum | Flug auf die schwarze Scheibe zu, durch den Lichtkranz hindurch; dahinter öffnet sich der Wahlraum, das Sonnenlicht kehrt durch die Fenster zurück. |
| ue10 | 65,05–66,60 | Wahlraum → Oktober | Ein Stimmzettel gleitet durch den Schlitz, die Kamera mit ihm ins Dunkel der Urne („Und der Oktober?“); aus dem Dunkel gehen bei 66,55 die Lichter auf dem Platz an. |
| ue11 | 74,25–75,40 | geplünderter Laden → Kapitol | Die Kamera fährt auf den heruntergelassenen Rollladen zu, bis er das Bild füllt; er geht hoch, dahinter steht das Kapitol. |
| ue12 | 77,50–78,65 | Kapitol → Havanna | Die Kuppel des Kapitols wird deckungsgleich zur Kuppel von Havanna, die Scheinwerfer gehen an. |
| ue13 | 80,70–85,10 | Dezember → Bild 0 | Derselbe Flug durch das Jahr wie am Anfang, er läuft ohne Naht in Bild 0 weiter (Schleife). Während der Frage (81,09–82,88) ruhig, danach schneller. |
