# Deutschland ohne Steuern: Pop-up-Buch

Stand: 24.12.2026 · 67,6 Sekunden (31 Takte „Displaced“, 110 BPM) · 1080 × 1920, 50 Bilder/s · nahtloser Loop ohne Outro · Three.js, ohne Blender

Text, Stimme und Faktencheck wie `ohnesteuern/Drehbuch_ohnesteuern.md` (Abschnitte A bis D und Quellen gelten unverändert). Neu ist nur das Bild.

## Weg zum Stil (24.12.2026)

- Wunsch: das Video noch einmal „ohne Blender, so wie du Videos halt machst, aber mit Plugins und Mühe“
- „Lass die Einstürze nicht zu real wirken“, „das hat zu wenige Details“
- Drei Stiltests als Clips: Domino-Stadt aus Bauklötzen, Pop-up-Buch, Hüpfburg-Stadt (alle in `steuern_domino/`). **Gewählt: Pop-up-Buch**

## Idee

- Rote Laschen (€) = Steuergeld, türkise Laschen = Beiträge und Gebühren
- Rote Lasche raus → Haus klappt an seinen Falzen flach, gestrichelte Zeichnung bleibt
- Umblättern zwischen den Stationen; am Schluss blättert das Buch zurück, die Stadt richtet sich auf → Anfang

## E Szenenplan

| Zeit | Doppelseite | Bild |
|---|---|---|
| 0–5,3 s | 1 Stadt | rote Lasche wie ein Teppich, Theater klappt bei „Steuern“, dann alle Steuer-Häuser |
| 5,3–11,9 s | 2 Lohnzettel | Streifen „Lohnsteuer −742 €“ gleitet heraus, Netto rollt auf 3.796 €, Staatskasse sinkt |
| 11,9–16,1 s | 3 Theatersaal | Eintrittskarte „Zuschuss 190 €“ weg, Licht aus, Vorhang zu |
| 16,1–27,4 s | 4 Feuerwehr | Freiwillige winken, Löschfahrzeug und Wache klappen weg, Rettungswagen fährt |
| 27,4–34,3 s | 5 Krankenkasse, Krankenhaus | Münzen auf türkisen Streifen, „Beiträge ≠ Steuern“, Schild dreht auf „OFFEN“ |
| 34,3–43,8 s | 6 Straße | Müllwagen leert Tonne, Asphaltstreifen wird weggezogen, Rad im Schlagloch |
| 43,8–51,0 s | 7 Schule | Wand öffnet sich, vier Klassenzimmer, Laschen „Länder“ und „Gemeinden“ |
| 51,0–56,2 s | 8 Polizei, Rathaus | Wache klappt, Uhrturm faltet sich wie eine Ziehharmonika |
| 56,2–61,8 s | 9 Leere Kasse | Abreißkalender 1. und 2. Monat, letzte Münze rollt heraus |
| 61,8–67,6 s | zurück zu 1 | alle Seiten fliegen zurück, Häuser richten sich auf |

## G/H Technik und Ton

- `BAUEN.md` (Bauanleitung), `src/buch.js` (Umblättern, Kamera), `src/papier.js` (Papier), je Doppelseite ein Modul `src/s1_…` bis `src/s9_…`
- Mehrfachbelichtung (96 Teilbilder je Bild): weiche Schatten, Tiefenschärfe, Bewegungsunschärfe
- Ton: `ereignisse.mjs` → `audio_popup.py`, Geräusche in `SOUNDS.md` (echtes Papier, Karton, Seiten)
- Render: `node render-pc.mjs steuern_popup`

## I Social-Texte

Stehen in `social/Texte.md`.
