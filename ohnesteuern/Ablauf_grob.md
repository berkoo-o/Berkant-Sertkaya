# Deutschland ohne Steuern: grober Ablauf (Stand 24.12.2026)

Wunsch des Nutzers: „Ab morgen zahlst du keinen einzigen Cent Steuern mehr. Wie lange würde Deutschland funktionieren?“ Eine komplette 3D-Stadt in Blender zeigt, welche öffentliche Leistung wie finanziert wird; die Gebäude gehen spektakulär kaputt. Zuerst den Ablauf ungefähr sagen, dann bauen.

## Grundidee

- Eine Miniaturstadt auf einer Holzplatte, eine durchgehende Kamerafahrt.
- Rote Leitungen = Steuern. Sie kommen von der Staatskasse und führen zu Schule, Polizei, Feuerwehr, Theater, Rathaus und Straße.
- Helle Leitungen = Krankenkassen und Gebühren. Sie kommen direkt aus den Haustüren und führen zu Krankenhaus, Rettungswache, Wasserwerk und Müllabfuhr.
- Der Zähler oben links läuft: Tag 1, Woche 4, Monat 2.
- Vor jedem Einsturz geht das Licht aus und das Haus ist leer. Klein im Bild: „Gedankenspiel, Zerstörung symbolisch“.

## Ablauf (rund 75 Sekunden)

| Zeit | Station | Was passiert |
|---|---|---|
| 0–2 s | Ganze Stadt | Hook-Bild: Die Stadt liegt in Trümmern, alles fliegt rückwärts zu heilen Häusern zusammen, der Zähler rast auf „Tag 1“. |
| 2–6 s | Hauptleitung | Die rote Hauptleitung platzt ab, Münzen spritzen über die Dächer. |
| 6–14 s | Staatskasse | Der Münzstand sinkt. Im Schnitt fehlen 2,7 Milliarden Euro am Tag; ohne neue Schulden reicht das Geld rechnerisch nur ein bis zwei Monate. |
| 14–20 s | Theater | Die Fassade kippt in einem Stück um, ein kleines Kassenhäuschen bleibt im offenen Fenster stehen. 191 Euro Zuschuss je Besuch. |
| 20–28 s | Schule | Die Vorderwand klappt weg, man schaut in die Klassenzimmer, dann knickt das Haus ein. 10.500 Euro je Schulkind im Jahr. |
| 28–35 s | Polizei | Der Funkmast fällt aufs Dach und reißt die Wache auf. Gut ein Euro pro Kopf und Tag. |
| 35–44 s | Feuerwache | Der Schlauchturm fällt wie ein Baum auf die Halle. Dann die Wendung: Aus dem Staub fährt der Rettungswagen heil heraus, den bezahlen die Krankenkassen. |
| 44–52 s | Krankenhaus, Müllabfuhr, Wasser | Sie bleiben zunächst stehen, weil sie von Kassenbeiträgen und Gebühren leben. |
| 52–59 s | Straße | Zweite Wendung: Die Müllabfuhr hat Geld, aber die Straße bricht vor ihr weg. |
| 59–66 s | Rathaus und dein Haus | Der Uhrturm schiebt sich zusammen, das Zifferblatt rollt über den Platz. Gegenseite: Ein Single mit Durchschnittslohn hätte rund 740 Euro Lohnsteuer im Monat mehr. |
| 66–75 s | Ganze Stadt | Frage an die Zuschauer, dann läuft alles rückwärts und die Stadt baut sich wieder auf: nahtloser Loop. |

Schlussfrage: „Welches Gebäude würdest du zuerst wieder aufbauen? Entscheide dich schnell, denn …“ → „Ab morgen zahlst du keinen einzigen Cent Steuern mehr.“

## Fakten

Alle geprüften Aussagen mit Quellen, Korrekturen und den drei vollständigen Entwürfen der Agenten stehen in `recherche.json` (106 Aussagen, Felder `usable`, `sources`, `missing`, `concepts`). Wichtig für Text und Einblendungen:

- „Ein bis zwei Monate“ ist eine eigene Rechnung (rund 200 Mrd. Euro Guthaben Ende 2025 von Bund, Ländern und Gemeinden, Lücke rund 3 Mrd. Euro am Tag). Immer „rein rechnerisch“ sagen und „eigene Rechnung, Daten: Destatis, BMF“ einblenden.
- Die Reihenfolge der Einstürze ist Dramaturgie, keine Prognose. Gebäude stürzen nicht ein, weil Geld fehlt, sie schließen.
- Sozialabgaben sind keine Steuern und blieben bestehen.
- Rettungswagen, Krankenhaus und Müllabfuhr laufen nur „zunächst“ weiter.
- Neutral bleiben: Auch die Gegenseite (mehr Geld bei Bürgern und Firmen) kommt vor.
- Offen: Quelle für die Kostenverteilung der Feuerwehr in den Gemeinden nachtragen.

## Technik

- `blender/BAUEN.md` erklärt den Stadtkasten. Ein Gebäude = ein Modul `g_<name>.py`, Bilder mit `zeig.py`.
- Der Einsturz ist echte Starrkörper-Physik, einmal gerechnet und als Lagen gespeichert; jedes Bild hängt nur von der Zeit ab, der Rückwärtslauf nutzt dieselben Daten.
