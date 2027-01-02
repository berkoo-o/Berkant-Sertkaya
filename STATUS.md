# STATUS – function. (Stand 02.01.2027)

Regeln stehen in `CLAUDE.md`, Einrichtung, Werkzeuge und technische Lehren in `UEBERGABE.md`. Ausführliche Notizen zu jedem älteren Video (Wünsche, Fassungen, Prüfberichte) liegen in `archiv/STATUS_bis_2027-01-02.md`, `archiv/UEBERGABE_bis_2027-01-02.md` und `STATUS_Verlauf.md`. Diese drei sind lang, deshalb nur gezielt mit der Suche nach dem Ordnernamen öffnen.

**Diese Datei kurz halten:** Ist ein Video fertig, bekommt es eine Zeile in der Tabelle, alles Weitere gehört in den Videoordner.

## In Arbeit

- **In Arbeit auf dem PC seit 02.01.2027: Führerschein-Quiz „Dein Führerschein verpetzt dich“ (`fuehrerschein/`).** Der Nutzer hat im PC-Chat den Stil 2D-Motion gewählt, dazu neuer Einstieg, andere Musik, 52,36 s. Bauanleitung `fuehrerschein/BAUEN.md`, Text und Fakten `fuehrerschein/Drehbuch_Fuehrerschein.md`. **Im Cloud-Chat bitte nicht parallel bauen.** Zieltermin laut Drehbuch ist der 08.01.2027, weil das Video die Umtauschfrist am 19.01.2027 nennt.

## Wartet auf den Nutzer

- **Kuba in 3D (`kuba2/`, 28.12.2026):** Die Vorschau mit Ton ist gebaut, das „Go“ fehlt. Der erste Versuch `kuba3d/` sah ihm „zu billig“ aus. Die Nachricht ist vom 28.12.2026, also zuerst fragen, ob er das Video noch möchte. `src/kern.js`, `src/wolken.js` und `src/feuer.js` erzeugt `kuba2/bauen.py`, nie von Hand ändern. Die 2D-Fassung `kuba/` ist fertig.
- **Emblem ohne Buchstaben, auch für Kleidung:** Seit dem 29.12.2026 liegen die Nummern 77 bis 79 in `emblem/auswahl11/` zur Wahl (Empfehlung 77 „Der Tausch“). Alle Runden und Absagen stehen in `emblem/README.md`. Logo des Kanals ist und bleibt bis dahin die „Wortkugel“. Vor einem Verkauf von Kleidung braucht das Zeichen eine Markenprüfung.

## Termine

| Bis | Was |
|---|---|
| sofort | „1 Böller = 1 verletzte Einsatzkraft“ und „Das ist 2026 alles passiert“ hochladen, beide verlieren nach Neujahr schnell an Wirkung |
| 06.01.2027 | „Das ändert sich 2027“ hochladen (danach gilt der Spritpreisdeckel) |
| 07.01.2027 | Jahrestag „104 Stunden ohne Strom“ (`ideen/Alle_Kanaele.md`, Nummer 2, dem Nutzer empfohlen) |
| 08.01.2027, spätestens 19.01.2027 | Führerschein-Quiz online |
| Mitte Januar | Nur Anfang Januar sinnvolle Ideen: „Alte Rechnung verjährt“ und „Welches Bundesland hat die meisten freien Tage?“ (`ideen/Virale_Vorbilder_Januar_2027.md`, Nummer 13 und 2), „Bis zu zwei Tage mehr arbeiten“ (`ideen/Kalender_und_Arbeit_2027.md`, Nummer 4), Fitnessstudio-Abos (siehe „Geparkt“) |
| 14.01.2027 | Urteil im Wirecard-Prozess; Teil 2 ist im angepinnten Kommentar von Teil 1 angekündigt |
| 16.01.2027 | Die Grünen stimmen in Berlin ab: Regieren sie mit, sind es im Video `gruene/` 8 Länder und 35 Stimmen statt 7 und 31 |
| 18.03.2027 | Die 100 Tage von Siegmund enden (Idee „Siegmund-Tracker“) |

## Offene Punkte

1. **`00_Hochladen` aufräumen:** Laut den TikTok-Zahlen vom 30.12.2026 sind Urlaub 2027, Geheime Zeichen, NATO, Zugewanderte und „ohne Steuern“ schon online, stehen aber noch in `kit/hochladen.json`. Den Nutzer kurz fragen, was online ist und welche Fassung er bei NATO und Steuern genommen hat, dann austragen. Resturlaub und Feuerwerk-Quiz waren an Silvester gebunden; sind sie nicht online, ist ihr Zeitfenster vorbei.
2. **Auflösungen der Quizvideos:** Etwa einen Tag nach dem Hochladen gehört die Lösung als Antwort unter den angepinnten Kommentar. Sie steht jeweils in `social/Texte.md` von `zeichen/`, `zeichen3/`, `autozeichen/` und `feuerwerk/`.
3. **Blitzer (`blitzer/`) ist nicht freigegeben:** Bei etwa 60 s schiebt sich kurz eine Ampel vor den Polizisten. Die Stelle korrigieren, nur diesen Abschnitt neu rendern und einsetzen.
4. **AfD-Regierung:** Die Teile im Repository haben bei 4,25 s (Bild 255) einen Lichtblitz. Die reparierte Fassung ging am 21.12.2026 nur in den Chat. Wird das Video noch einmal gebraucht, das Bild aus den Nachbarbildern ersetzen (`kit/bildfix.py` ist auf 50 Bilder/s eingestellt, dieses Video hat 60).
5. **Vor dem Hochladen prüfen, falls noch nicht geschehen:**
   - Silvester-Bilanz: Alle Zahlen sind vorläufig vom 01.01.2027, die 77 ist selbst aus fünf Orten zusammengezählt. Nach neueren Zahlen sehen.
   - Kuba (2D): Nachrichtenstand vom 28.12.2026.
   - Superwahljahr und Neuwahl: neuere Umfragen. Die beiden Neuwahl-Fassungen nicht am selben Tag auf demselben Kanal.
   - Landtag: Hat das LKA die Ursache des Feueralarms geklärt?
   - Ordnungsruf: Die YouTube-Beschreibung schreibt das Zitat „Arschloch“ aus, im Video ist es überpiept. Der Nutzer wollte darüber noch entscheiden.
   - Rundfunkverträge: Zwei Punkte sind nicht direkt belegt (wer genau dagegen stimmte; Kündigung zu 2029 oder 2030).
   - Israel: 54 Sitze der Koalition und 8 von Ra'am ergeben 62, gewählt wurde Eisenkot mit 58 Stimmen. Das könnte jemand nachrechnen. Die Texte vor dem Hochladen noch einmal mit dem fertigen Video abgleichen.
   - „Gleiche Farbe“: Die Datei ist mit −15,2 LUFS etwas leise, im Chat lag eine Fassung mit −14.
6. **Welche älteren Videos online sind,** ist nur teilweise bekannt (siehe Tabelle).

## Geparkt (nicht von selbst weiterbauen)

- **„Was wäre, wenn Nichtwählen dich Geld kostet?“** (`nichtwaehlen/`, 63,28 s): Drehbuch, Stimme und Texte sind fertig. Sofa, Kugelbahn und Hängebrücke hat der Nutzer abgelehnt, er will echte Orte in filmischem Licht (Blitzer vor dem Wahllokal, Strafbrief im Briefschlitz, Miniaturstadt mit Zettelregen).
- **„Böllerverbot: Was passiert dann?“** (`boeller/`, 69,82 s): Drehbuch, Stimme, Ton, Textebene und zehn Stationen sind da, es fehlen Stilwahl und Zusammenbau. Frühestens für Silvester 2027.
- **„Warum heißt die A7 eigentlich A7?“** (`autobahn/`): Stil gewählt (Stiltest 11), Storyboard fertig, das „Go“ für Drehbuch und Stimme fehlt.
- **Fitnessstudio-Abos** (`fitness/`): Drehbuch und sechs Stiltests fertig, kein Stil gewählt. Passt genau jetzt, Anfang Januar.

## Videoideen

Der Nutzer hat gesagt: „Merke dir alle Video Ideen, die sind alle gut.“ Alle offenen Ideen aus den früheren Chats stehen mit Fristen in `ideen/Ideenspeicher.md`, dort sind auch die übrigen Listen in `ideen/` verlinkt. Was auf dem Kanal läuft, zeigt `ideen/Virale_Vorbilder_Januar_2027.md`: Am stärksten ziehen Themen mit persönlichem Nutzen zum Speichern und Weiterschicken (Urlaub 2027 mit 404.500 Aufrufen, Dexit mit 106.100, Geheime Zeichen mit 24.100, ein typisches Video rund 800).

## Alle Videos

### Im Ordner `00_Hochladen/` (alle fertig, mit Thumbnail und Texten)

Die Originale liegen in `<ordner>/renders/`, die genauen Pfade stehen in `kit/hochladen.json`.

| Video | Ordner | Länge | Fertig |
|---|---|---|---|
| Das ändert sich 2027 (Fassung 2, neu gezeichnet und vertont) | `aendert2027/` (Bühne in `v2/`) | 56,7 s | 02.01. |
| 1 Böller = 1 verletzte Einsatzkraft | `silvester_bilanz/` | 52,4 s | 01.01. |
| Das ist 2026 alles passiert | `rueckblick2026/` (`…_direkte_Uebergaenge.mp4`, die anderen Dateien sind abgelöst) | 87,3 s | 01.01. |
| 6 Zeichen auf deinem Feuerwerk (Quiz 3) | `feuerwerk/` | 58,9 s | 28.12. |
| Die USA haben Kuba bombardiert (2D) | `kuba/` | 45,8 s | 28.12. |
| Silvester klaut dir den Resturlaub | `resturlaub/` | 48,0 s | 28.12. |
| Kennst du alle 6 Zeichen? Teil 2 | `zeichen3/` | 56,7 s | 27.12. |
| 6 Zeichen an deinem Auto | `autozeichen/` | 61,1 s | 27.12. |
| NATO-Austritt, zwei Fassungen | `nato_fahnen2/`, `nato_orbit/` (Gemeinsames in `nato/`; `nato_fahnen/` ist abgelöst) | je 63,3 s | 26.12., online |
| Nur Männer ab 45 (nur YouTube) | `maenner45/` | 61,1 s | 26.12. |
| 2027 klaut dir vier Feiertage | `urlaub2027/` | 63,3 s | 25.12., online, viral |
| Deutschland ohne Zugewanderte | `zugewandert/` | 61,1 s | 25.12., online |
| Wenn heute Bundestagswahl wäre, zwei Fassungen | `neuwahl/`, `neuwahl_studio/` | je 63,3 s | 25.12. |
| Geheime Zeichen auf der Straße | `zeichen/` | 63,3 s | 25.12., online, viral |
| Deutschland ohne Steuern, zwei Fassungen | `steuern_popup/`, `ohnesteuern/` | je 67,6 s | 24.12., online |
| Superwahljahr 2027 | `superwahljahr/` (ersetzt `wahljahr/`) | 78,5 s | 24.12. |
| Vorbereitet für den Krieg | `krieg/` | 65,5 s | 24.12. |
| Dein Konto nach dem Tod | `konto/` | 52,4 s | 23.12. |
| Symbole auf Verpackungen (Kassenband) | `symbole/` (Kühlschrank-Fassung in `symbole_kuehlschrank/` nicht gewählt) | 56,7 s | 24.12. |
| Die ungewöhnlichsten Kennzeichen | `kennzeichen/` (`Kennzeichen_50fps_…`) | 52,4 s | 22.12. |

### Frühere Videos

Ohne andere Angabe fertig, die Datei liegt in `<ordner>/renders/` und endet auf `_mit_Musik.mp4`. „Teile“ heißt `.part01`, `.part02` und so weiter (Zusammensetzen siehe `UEBERGABE.md`).

| Video | Ordner | Länge | Datei, Zustand |
|---|---|---|---|
| Was wäre, wenn die AfD regiert? | `afdregierung/` | 91,2 s | `Was_waere_wenn_die_AfD_regiert`, Teile, siehe Punkt 4 |
| Was wäre, wenn die Grünen allein regieren? | `gruene/` | 97,6 s | `Was_waere_wenn_die_Gruenen_allein_regieren` |
| Warum scheitern so viele Abschiebungen? | `abschiebung/` | 92,8 s | `Warum_scheitern_so_viele_Abschiebungen`, Teile |
| Kann die AfD verboten werden? | `afdverbot/` | 83,1 s | `…_Stil2_Weisses_Studio` und `…_Stil3_Miniatur` |
| Superwahljahr, Papierkarte | `wahljahr/` | 64,7 s | abgelöst, nicht hochladen |
| Warum ist die Bahn so oft zu spät? | `bahn/` | 58,6 s | `Warum_ist_die_Bahn_so_oft_zu_spaet` |
| Rundfunkverträge Sachsen-Anhalt | `rundfunk_kuendigung/` | 65,0 s | `Rundfunkvertraege_kuendigen_Sachsen_Anhalt` |
| Dexit | `dexit/` | 76,3 s | `…_austritt_v3`, online, viral |
| Wirecard: 1,9 Milliarden | `wirecard/` | 86,8 s | `Wirecard_1_9_Milliarden_die_es_nie_gab`, Teile |
| A und B haben dieselbe Farbe | `schatten/` | 38,4 s | `Gleiche_Farbe`, Teile |
| Israels neuer Regierungschef | `israel/` | 87,8 s | `Israels_neuer_Regierungschef` |
| Ordnungsruf im Bundestag | `ordnungsruf/` | 96,3 s, Facebook 88,3 s | `Ordnungsruf_im_Bundestag`, `…_Facebook` |
| Siegmunds 100-Tage-Plan | `hunderttage/` | 93,6 s | `Siegmunds_100_Tage_Plan` |
| Teurer als der Blitzer? | `blitzer/` | 78,4 s | **nicht freigegeben**, Punkt 3 |
| Feueralarm beim Amtseid | `landtag/` | 66,6 s | `Feueralarm_Amtseid` |
| Silvester: So viel Geld verballern wir | `silvester/` | 47,3 s | `Silvester`, online, viral |
| Dein Gutschein läuft ab | `gutschein/` | 30,0 s | `Gutschein` |
| Glühwein | `gluehwein/` | 58,4 s | `Gluehwein` |
| Dein Geld in 10 Jahren (Inflation) | `inflation/` | 61,0 s | `Inflation` |
| Wohin geht dein Steuergeld? | `steuern/` | 62,4 s | `Steuergeld`, Teile, kleiner: `…_Handy.mp4` |
| Was kostet dein Auto im Monat? | `auto/` | 50,1 s | `Autokosten_ohne_Route` |
| Was kostet ein Kind bis 18? | `kind/` | 42,7 s | `Kind_bis_18_Abendlicht` oder `…_Morgen` |
| Kartenspiel, 52! | `karten/` | 44,1 s | `Kartenspiel_Noir_mit_Musik_Upload.mp4` |
| Weihnachtsgeld | `weihnachtsgeld/` | 43,2 s | `Weihnachtsgeld_Knete` |
| 3.000 € brutto | `brutto/` | 42,7 s | `Brutto_Netto_Knete` |
| Black Friday | `blackfriday/` | 40,6 s | `Black_Friday_Knete` |
| Diese 5 Gesetze | `gesetze/` | 58,6 s | `Diese_5_Gesetze_Podest` |
| Wem gehört Deutschland? | `vermoegen/` | 77,4 s | `Wem_gehoert_Deutschland_Knete` |
| Bankrun | `bankrun/` | 71,3 s | `Bankrun_Stil1_TiltShift` |
| Was ändert sich 2027 für dich? (November) | `jahr2027/` | 75,6 s | `Was_aendert_sich_2027`, liegt direkt im Ordner |
| Merz, unbeliebtester Kanzler? | `merz/` | 43,9 s | online seit 19.11.2026, direkt im Ordner (`…_v6`) |
| Rundfunkbeitrag | `rundfunk/` | 36,3 s | am 18.11.2026 geliefert, ob online ist unbekannt, direkt im Ordner (`…_A3_36s`) |
| Der Strom | `strom/` | 61,0 s | online seit 17.11.2026, direkt im Ordner |
| Der Geldautomat | `geldautomat/` | 61,2 s | direkt im Ordner |
| Das Paket | `paket-test/` | 59,9 s | direkt im Ordner |

Nicht gebaut oder verworfen: `glaeser/` (Thema abgelehnt), `umtausch/` (Knete abgelehnt), `bahn_stadt/` (zweite Bahn-Fassung, nicht gerendert), `bundestag/` (abgebrochen). Noch ältere Videos wie die Elbphilharmonie, der BER oder die Umweltplakette haben hier keine Videodateien.
