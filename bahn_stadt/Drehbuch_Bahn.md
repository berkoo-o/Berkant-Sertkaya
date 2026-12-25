# Warum kommt die Bahn so oft zu spät?

3D-Stadt · hellere Fassung des dritten Entwurfs „Die Weiche von oben“ · 17.12.2026

## A · Drei mögliche Einstiege

1. „Dieser Zug ist fünf Minuten zu spät. Für die Bahn ist er trotzdem pünktlich.“
2. „Fünf Minuten zu spät, den Anschluss verpasst und trotzdem pünktlich?“
3. „Was hat dieser gelbe Zug mit deiner Verspätung zu tun?“

## B · Gewählter Einstieg

Der erste Einstieg steckt bereits in Tom Magics Aufnahme. Der ICE bremst ab dem ersten Bild ab. Die Minutenhand rückt vor. Nach 1,11 Sekunden ist der Unterschied zwischen 17:42 und 17:47 zu sehen. Bei „pünktlich“ wechselt die Anzeige. Die Auflösung folgt mit der Sechs-Minuten-Grenze.

## C · Ablauf ab Beginn der Tonspur

| Zeit | Bild und Aussage |
| --- | --- |
| 0,00 bis 4,19 s | Der ICE erreicht den Bahnsteig. Die Anzeigetafel zeigt die Ankunft fünf Minuten nach Plan. |
| 4,19 bis 9,15 s | Die Bahn wertet die Ankunft als pünktlich. Die Einblendung 5:59 zeigt die letzte volle Sekunde unter sechs Minuten. |
| 9,15 bis 12,94 s | Eine als ausgefallen markierte Verbindung fehlt in dieser Pünktlichkeitsquote. |
| 12,94 bis 18,61 s | Die Anzeige zählt 55 von 100 gemessenen Ankünften im DB-Fernverkehr im November 2026 als pünktlich. |
| 18,61 bis 28,83 s | Die Kamera fährt zum Stellwerk. Die Störungsanzeige leuchtet. Die umstrittene Schätzung von Bahnchefin Evelyn Palla wird als solche gekennzeichnet. |
| 28,83 bis 36,23 s | Die Kamera zeigt die Hebelbank und das Formsignal. Die Anlage ist ein vereinfachtes Modell. |
| 36,23 bis 39,99 s | Der Bagger arbeitet neben dem Gleis. Die Zahl der geplanten Baustellen gilt für das gesamte Jahr. |
| 39,99 bis 47,81 s | Ein gelber Regionalzug benutzt die gemeinsame Strecke. Der ICE hält vor der Markierung, der Güterzug folgt in sicherem Abstand. |
| 47,81 bis 51,64 s | Die Strecke wird frei. 2029 ist die Erwartung von DB InfraGO für eine Besserung. |
| 51,64 bis 55,64 s | Der ICE fährt weiter. Tom fragt nach der längsten Verspätung. |
| 55,64 bis 58,64 s | Die Szene dunkelt ab und das Logo erscheint in der zweidimensionalen Outro. |

## D · Originalaufnahme

Tom Magic, Take 1 aus dem Bahnprojekt. Die Sprechweise bleibt unverändert.

```text
[curious] Dieser Zug ist fünf Minuten zu spät. Für die Bahn ist er trotzdem pünktlich. [explaining] Denn pünktlich heißt bei der Bahn: weniger als sechs Minuten Verspätung. Und Züge, die ganz ausfallen, zählen in dieser Quote gar nicht mit. [short pause] Trotzdem war im November nur gut jeder zweite Fernzug pünktlich, nämlich fünfundfünfzig Prozent. [curious] Woran liegt das? Meistens nicht am Zug, sondern am Netz. Laut Bahn gehen rund achtzig Prozent der Verspätungen darauf zurück, Kritiker halten den Wert allerdings für zu hoch. [explaining] Jedes zweite der rund viertausend Stellwerke müsste erneuert werden, und Hunderte arbeiten noch mechanisch, mit Hebeln und Drahtseilen. Dazu kommen in diesem Jahr mehr als achtundzwanzigtausend Baustellen. Und weil sich Fernzüge, Regionalzüge und Güterzüge oft dieselben Gleise teilen, zieht ein verspäteter Zug die nächsten mit. [short pause] Spürbar besser werden soll es erst ab zweitausendneunundzwanzig. [warm] Was war deine längste Verspätung? Schreib die Minuten in die Kommentare.
```

## E · Szenen

Ein durchgehendes Stadtmodell verbindet Bahnhof, Stellwerk, Baustelle und Abzweig. Das Licht auf den Dächern ist kühler und heller als im ersten Test. Die gelbe Strecke folgt dem Regionalzug, die blaue dem ICE. Die rote Linie steht für den Halt. Die Uhrzeiten gehören zu einem Rechenbeispiel.

## F · Bildproduktion

Die Szene entsteht vollständig in Three.js aus Geometrie, Licht und Schrift. Für diese Fassung werden keine externen Bildgeneratoren benötigt.

## G · Bewegung

Die Wagen folgen der Gleiskurve mit konstanten Wagenlängen. Die Kupplungen richten sich zwischen den Drehpunkten aus. Der ICE hält vor dem besetzten Abschnitt. Die Kamera folgt den Schauplätzen mit weichem Anfahren und Abbremsen. Für die Zahlen bleibt die Brennweite konstant. Untertitel und Einblendungen beziehen ihre Zeiten aus dem ersten Take.

## H · Ton

Die beiden vorhandenen FLAC-Mischungen enthalten den Originaltake mit den Geräuschen. In der Musikfassung läuft „Displaced“ von Robert Ruth. Beim Wort „fünf“ erscheint die Istzeit, beim Wort „pünktlich“ wechselt der Status. Der Stellwerkshebel bewegt sich zum Einrasten.

## I · Veröffentlichung

Die Plattformtexte und die Frage für den angepinnten Kommentar stehen in [social/Texte.md](social/Texte.md). Für die Vorschau des Titelbildes gibt es die Variante `video.html?cover` mit dem freigestellten 3D-Motiv im Layout Galerie A.

## Faktencheck

- Die [Deutsche Bahn](https://www.deutschebahn.com/de/konzern/konzernprofil/zahlen_fakten/puenktlichkeitswerte-6878476) misst die betriebliche Pünktlichkeit an den Halten. 55,0 Prozent im November 2026 ist ein vorläufiger Monatswert. „Jeder zweite Fernzug“ ist die gerundete Kurzform in der Aufnahme. Das Bild nennt die genaue Bezugsgröße. Die Reisendenpünktlichkeit ist eine eigene Kennzahl.
- Die [Einschätzung von Evelyn Palla](https://www.echo24.de/welt/bahn-chefin-ueberrascht-mit-aussage-zur-unpuenktlichkeit-2026-wird-schwieriges-jahr-zr-94345202.html) zur Infrastruktur ist umstritten. Verkehrsforscher Christian Böttger widerspricht. Die 80 Prozent lassen sich nicht mit der Statistik der Zugfolge addieren.
- Der [InfraGO-Zustandsbericht 2025, Tabelle 5](https://www.dbinfrago.com/resource/blob/13867300/20add12224f2c4eb00394670fc5f8be8/InfraGO-Zustandsbericht_2025-data.pdf#page=52) nennt 2.026 von 3.686 bewerteten Stellwerken als erneuerungsbedürftig. Die Anlagen können weiterhin in Betrieb sein.
- Laut [Infrastrukturzustands- und -entwicklungsbericht 2025, S. 176](https://www.eba.bund.de/SharedDocs/Downloads/DE/Finanzierung/IZB/IZB_2025.pdf?__blob=publicationFile#page=176) waren 523 Stellwerke mechanisch.
- [DB InfraGO](https://www.deutschebahn.com/de/presse/pressestart_zentrales_uebersicht/Wie-die-DB-InfraGO-Stabilitaet-und-Puenktlichkeit-zurueckgewinnen-will-13866314) plante für 2026 über 28.000 Baustellen. Während der Arbeiten kann auf einzelnen Abschnitten weniger Platz für Züge bleiben.
- Die [Bundesnetzagentur, Sommer 2026, Abb. 11](https://data.bundesnetzagentur.de/Bundesnetzagentur/SharedDocs/Mediathek/Berichte/2026/MUEisenbahnenSonderausgabeSommer2026.pdf#page=13) erfasst zusätzliche Verspätungsminuten im Personenverkehr auf dem Netz der DB InfraGO. Die Gruppe Zugfolge umfasst auch Umläufe und wartende Anschlüsse.
- Die [Aussage von Philipp Nagl, dpa vom 22.10.2026](https://ms-aktuell.de/welt/bahn-verspaetungen-infrastruktur-22-10-2026/) ist eine Prognose. Einen festen Termin für pünktliche Züge gibt es daraus nicht.
