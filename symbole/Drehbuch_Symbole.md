# Diese Symbole auf Verpackungen versteht fast niemand

Stand: 22.12.2026 · 56,7 Sekunden (26 Takte „Displaced“ bei 110 BPM) · 1080 × 1920 · nahtloser Loop ohne Outro

Thema vom Nutzer am 22.12.2026 vorgegeben. Stil noch offen (drei Stiltests, siehe unten). Zeiten sind geschätzt, bis die Stimme vorliegt.

## A Drei Hook-Varianten

1. „Dieses kleine E heißt: In deiner Packung darf weniger drin sein, als draufsteht.“ Dazu als Titel im Bild: „Diese Symbole versteht fast niemand“.
2. „Diese Symbole auf Verpackungen versteht fast niemand. Und eines davon verrät, wer hinter der Billigmarke steckt.“
3. „Dieser bunte Strich auf deiner Zahnpasta ist kein Geheimcode. Er ist für jemand ganz anderen gedacht.“

## B Beste Hook mit Begründung

- Empfehlung: Variante 1, mit dem Satz des Nutzers als Titel im Bild
- Betrifft Geld und die eigene Küche, jeder kann es sofort nachprüfen
- Klingt erst wie ein Skandal, Auflösung kommt direkt danach (15 Gramm, Durchschnitt)
- Satz funktioniert zugleich als Ende: „Schau gleich mal in deinen Küchenschrank:“ führt wieder in den Anfang
- Variante 2 allein ist schwächer: Behauptung ohne Bild, der Inhalt kommt erst im zweiten Satz

## C Drehbuch

| Zeit (geschätzt) | Sprechertext | Bild |
|---|---|---|
| 0–4,5 s | „Dieses kleine E heißt: In deiner Packung darf weniger drin sein, als draufsteht.“ | Nudelpackung knallt ins Bild, Kamera rast auf das winzige ℮ zu, Titel oben links |
| 4,5–9 s | „Bei fünfhundert Gramm dürfen fünfzehn fehlen. Hauptsache, der Durchschnitt stimmt.“ | Waage: Zeiger sinkt auf 485 g, Nachbarpackung gleicht aus, große Zahl „15 g“ |
| 9–14 s | „Der Grüne Punkt? Heißt nicht: recycelt. Er heißt nur: Der Hersteller hat gezahlt.“ | Symbol löst sich von der Packung, klappt um, Rückseite ist eine Münze |
| 14–19 s | „Auch das Dreieck mit der Zahl nennt nur das Material. Die Eins steht für PET.“ | Drei Pfeile laufen im Dreieck, Ziffer 1 fällt hinein, Flasche daneben |
| 19–30 s | „Und der bunte Strich auf der Zahnpasta? … Quatsch. Den Strich liest nur die Maschine …“ | Tuben mit bunten Strichen, Behauptung wird durchgestrichen, Sensor erfasst den Strich, Tube dreht sich, Ende wird verschweißt |
| 30–37 s | „Glas und Gabel versteht nicht mal jeder Zweite …“ | Vorratsdose mit Symbol, 100 Punkte, 48 leuchten; Spülmaschine schließt sich ohne die Dose |
| 37–52 s | „Und dieses Oval ist das spannendste … wer hinter der Billigmarke steckt.“ | Milch, Käse, Wurst mit Oval, Nummer wandert auf ein Handy, neutrale Eigenmarke und Markenprodukt kommen aus demselben Betrieb |
| 52–58 s | „Welches Symbol hast du immer falsch verstanden? Schau gleich mal in deinen Küchenschrank:“ | Alle Symbole nebeneinander, Kamera kehrt zur ersten Packung zurück |
| 58–61 s | (Loop) „Dieses kleine E heißt: …“ | Letztes Bild gleich erstes Bild |

Etwa in der Mitte (rund 30 s): kleine „Folgen“-Blase rechts über dem Profilbild, nicht gesprochen.

## D Sprechertext für Tom

```text
[curious] Dieses kleine E heißt: In deiner Packung darf weniger drin sein, als draufsteht. [explaining] Bei fünfhundert Gramm dürfen fünfzehn fehlen. Hauptsache, der Durchschnitt stimmt.

Der Grüne Punkt? Heißt nicht: recycelt. Er heißt nur: Der Hersteller hat gezahlt.

Auch das Dreieck mit der Zahl nennt nur das Material. Die Eins steht für PET.

[curious] Und der bunte Strich auf der Zahnpasta? Im Netz heißt es: Grün ist Natur, Schwarz ist Chemie. [short pause] Quatsch. [explaining] Den Strich liest nur die Maschine, damit sie die Tube richtig herum verschließt.

Glas und Gabel versteht nicht mal jeder Zweite. Das Zeichen heißt: für Lebensmittel geeignet. Nicht: für die Spülmaschine.

[curious] Und dieses Oval ist das spannendste. [explaining] Es steht auf Milch, Käse und Wurst und verrät den Betrieb, aus dem sie kommen. Gib die Nummer beim Bundesamt für Verbraucherschutz ein, und du siehst oft, wer hinter der Billigmarke steckt.

[warm] Welches Symbol hast du immer falsch verstanden? Schau gleich mal in deinen Küchenschrank: [curious] Dieses kleine E heißt: In deiner Packung darf weniger drin sein, als draufsteht.
```

Der letzte Satz des Takes steht im Video am Anfang, damit der Loop in derselben Betonung weiterläuft (wie bei `kennzeichen/`).

## E Szenenplan (beide Fassungen, Stand 23.12.2026)

- Zwei komplette Fassungen auf Wunsch des Nutzers: **Kassenband** (`blender/V1.py`) und **Kühlschrank** (`blender/V2.py`), Verpackungsstadt gestrichen
- Gemeinsame Stationen in `blender/stationen.py`, Zeitplan in `blender/zeit.py` (56,72 s = 26 Takte, Stimme Take 2)
- Stationen: 500 g mit E · Grüner Punkt wird zur Münze · Dreieck und „PET“ · zwei Tuben mit Strich · Dose mit Glas und Gabel · Milch, Käse, Wurst mit Oval und Handy · alle Symbole zur Frage
- Kassenband: Packungen kommen auf dem Band aus der Regalwand, der Scanner liest das Symbol, das Band räumt nach links ab. Loop: Die Nudeln fallen wieder aufs Band
- Kühlschrank: Kamera fährt von Fach zu Fach nach unten, am Ende zurück nach oben, die Tür geht zu. Loop: Sie geht wieder auf. Statt Nudeln steht hier Joghurt
- Symbole aus rotem Glas (Wunsch: „sieht billig aus“ über das erste rote Plastik-E), Packungen mit klarer Schrift statt Schreibschrift
- Alle Packungen sind erfunden, die Nummer „BY 12345“ ist ein Beispiel, die Suche auf dem Handy ist nachgestellt

## F Higgsfield-Prompts

Nicht nötig, geplant ist Blender oder Three.js ohne Credits.

## G Animation und Kamera

- Einstieg: Packung schlägt in den ersten 0,3 s auf, danach schnelle Fahrt auf das ℮
- Je Symbol ein eigener Vorgang statt eingeblendeter Erklärung (wiegen, umklappen, laufen, verschweißen, leuchten, nachschlagen)
- Durchgehende Fahrt, Nahaufnahmen mit geringer Tiefenschärfe
- Letztes Bild gleich erstes Bild (Kamera, Packung, Licht, Titel)

## H Übergänge und Sounddesign

- Einstieg: Packung mit Nudeln schlägt auf, Nudeln rasseln, Scanner piept, tiefer Schlag auf „weniger“
- Danach ruhiger: Waage klickt, Münze, Flasche, Tubenmaschine zischt, Handy tippt
- Musik „Displaced“, 28 Takte als Schleife, −14 LUFS

## I Social-Texte

Folgen mit dem fertigen Video in `social/Texte.md`.

## Faktencheck

| Aussage | Beleg | Quelle | Sicherheit |
|---|---|---|---|
| Das ℮ steht für das Durchschnittsprinzip, die einzelne Packung darf weniger enthalten | Mittelwert darf die Nennfüllmenge nicht unterschreiten, einzelne Packungen dürfen in Grenzen darunter liegen | [Fertigpackungsverordnung § 9](https://www.gesetze-im-internet.de/fpackv/BJNR250410020.html), [Verbraucherzentrale Hamburg](https://www.vzhh.de/themen/lebensmittel-ernaehrung/einkaufsfalle-supermarkt/fuellmenge-bei-lebensmitteln-muss-drin-sein-was-draufsteht), [Utopia](https://utopia.de/ratgeber/was-bedeutet-das-kleine-e-auf-lebensmittelpackugen_961315/) | hoch; die Toleranz gilt in Deutschland auch für Packungen ohne ℮ |
| Bei 500 g dürfen 15 g fehlen | § 9 Absatz 3: 300 bis 500 g 3 %, 500 bis 1.000 g 15 g; höchstens 2 % der Packungen dürfen darunter liegen, keine mehr als 30 g | [Fertigpackungsverordnung § 9](https://www.gesetze-im-internet.de/fpackv/BJNR250410020.html) | hoch |
| Grüner Punkt: Der Hersteller hat gezahlt | „Finanzierungszeichen“, seit 2009 keine Pflicht mehr | [Infoflyer Der Grüne Punkt](https://www.gruener-punkt.de/fileadmin/Dateien/Downloads/PDFs/mediathek/gruener-punkt-infoflyer_einzelseiten.pdf), [Verpackungswirtschaft](https://www.verpackungswirtschaft.de/gruener-punkt/) | hoch |
| Dreieck mit Zahl nennt das Material, 1 = PET | Recyclingcode kennzeichnet das Material | [Verbraucherzentrale](https://www.verbraucherzentrale.de/wissen/lebensmittel/lebensmittelproduktion/recyclingcodes-11941) | hoch |
| Strich auf der Tube ist eine Marke für die Maschine | Tastmarke, richtet die Tube vor dem Verschließen aus; Farbe ohne Bedeutung (TU Berlin) | [zm-online](https://www.zm-online.de/news/detail/das-maerchen-vom-geheimcode-auf-zahnpastatuben) | hoch |
| Glas und Gabel versteht nicht mal jeder Zweite | 48 % kennen die Bedeutung (1.003 Befragte, Oktober 2019) | [vzbv-Befragung](https://www.vzbv.de/sites/default/files/downloads/2020/09/25/20-08-20_befragung_lebensmittelkontaktmaterialien_ergebnisse_1.pdf) | hoch, Umfrage aber sieben Jahre alt; Jahr in die Quellenzeile |
| Glas und Gabel sagt nichts über die Spülmaschine | nur Eignung für Lebensmittelkontakt | [Verbraucherzentrale](https://www.verbraucherzentrale.de/wissen/lebensmittel/lebensmittelproduktion/kennzeichnung-von-materialien-die-mit-lebensmitteln-in-beruehrung-kommen-7565) | hoch |
| Oval verrät den Betrieb bei Milch, Käse und Wurst | Identitätskennzeichen, seit 2006 bei tierischen Lebensmitteln | [LGL Bayern](https://www.lgl.bayern.de/lebensmittel/kennzeichnung/echtheit_herkunft/et_identitaetskennzeichen_tierische_lm.htm) | hoch |
| Nummer beim Bundesamt nachschlagen | Suchmaske des BVL; Beispiel einer Eigenmarke mit ermitteltem Hersteller | [Stuttgarter Zeitung](https://www.stuttgarter-zeitung.de/inhalt.aldi-lidl-oder-edeka-wie-kunden-erkennen-wer-hinter-der-eigenmarke-steckt.511d0b1c-e9bb-448c-9658-4faaff5ec455.html) | mittel bis hoch; das Oval nennt den letzten verarbeitenden oder verpackenden Betrieb, deshalb „oft“ |

**Zuspitzung im Titel:** „versteht fast niemand“ ist nicht durch eine Umfrage belegt. Belegt ist nur, dass 48 % das Glas-Gabel-Symbol kennen. Tom sagt den Titel deshalb nicht als Tatsache, er steht nur als Überschrift im Bild.

**Weggelassen:** die Zahl unter dem Milchkarton (keine belastbare Quelle gefunden), der offene Tiegel „12M“ (zu bekannt) und das CE-Zeichen (steht selten auf Verpackungen von Lebensmitteln).
