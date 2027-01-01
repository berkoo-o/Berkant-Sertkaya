# Drehbuch „Was wäre, wenn nur Männer ab 45 gewählt hätten?“ (nur YouTube Shorts)

Stand 26.12.2026. Fertig in Stil 3 (Wahlabend als 2D-Motion), 61,1 Sekunden (28 Takte), 50 Bilder/s, nahtloser Loop, keine Folgen-Blase (die zeigt nur bei TikTok auf das Profilbild). Alle Zahlen: `zahlen.md`, Bauanleitung: `BAUEN.md`, Ton: `SOUNDS.md`.

## A Drei Hooks

1. Was wäre, wenn nur Männer ab 45 gewählt hätten?
2. Dieselbe Bundestagswahl hätte drei verschiedene Sieger, je nachdem, wer wählen darf.
3. Männer ab 45 sind sich bei Wahlen viel weniger einig, als man denkt.

## B Beste Hook

- Nummer 1: gleiches Muster wie das beste Short des Kanals („Was wäre, wenn die AfD regiert?“)
- nennt in zwei Sekunden genau die Gruppe, die auf YouTube zuschaut
- lässt die Antwort offen, wertet nicht, trägt den Loop

## C und E Szenenplan

| Nr. | Ton | Bild |
|---|---|---|
| 1 | Was wäre, wenn nur Männer ab 45 gewählt hätten? | 100 Wähler in Parteifarben, erst verschwinden die Frauen, dann die Jüngeren |
| 2 | Das ist keine Umfrage. Die Antwort steckt in echten Stimmzetteln der Bundestagswahl 2025. | Stimmzettel nah, Einblendung „Bundestagswahl 2025 · Rückblick, keine Umfrage“ |
| 3 | Die Union käme auf 34 Prozent, die AfD auf 23 und die SPD auf 17. | drei Balken je auf das gesprochene Wort, Marke für das echte Ergebnis, Grüne 9 |
| 4 | Linke, FDP und BSW blieben unter fünf Prozent. | alle drei gleich groß unter der 5-Prozent-Linie |
| 5 | Und wer lag bei Männern unter 45 vorn? | Alter wechselt, Balken gehen auf null |
| 6 | Dort führte die AfD, mit 28 Prozent. | AfD 28 vor Union 19 |
| 7 | Bei Frauen in diesem Alter lag die Linke knapp vorn, mit 19 Prozent. | Geschlecht wechselt, Linke 19, AfD 18, Union 17 |
| 8 | Und bei Frauen ab 45 wieder die Union. | Union 34, SPD 21, AfD 16 |
| 9 | Vier Gruppen ergeben also drei verschiedene Sieger. | alle vier Gruppen zugleich, ruhig stehen lassen |
| 10 | Am meisten überraschen aber die Männer ab 45 selbst. | zurück zur ersten Gruppe, sie teilt sich in drei Altersstufen |
| 11 | Bis 59 lagen AfD und Union fast gleichauf, beide bei rund 30 Prozent. | zwei gleich hohe Balken |
| 12 | Ab 70 führte die Union dagegen mit 41 zu 14. | dieselben Balken laufen weit auseinander |
| 13 | Und fast zwei von drei Stimmen kamen von Menschen ab 45. | ganze Menge zurück, zwei Drittel leuchten |
| 14 | Hat deine Gruppe so gewählt wie du? | alle vier Gruppen mit ihrer stärksten Partei |
| 15 | Und beim nächsten Familienessen kannst du ja mal fragen: | Ausgangsbild, führt ohne Schnitt in Nr. 1 |

## D Sprechertext für Tom

[curious] Was wäre, wenn nur Männer ab fünfundvierzig gewählt hätten?

[explaining] Das ist keine Umfrage. Die Antwort steckt in echten Stimmzetteln der Bundestagswahl zweitausendfünfundzwanzig.

Die Union käme auf vierunddreißig Prozent, die AfD auf dreiundzwanzig und die SPD auf siebzehn. Linke, FDP und BSW blieben unter fünf Prozent.

[curious] Und wer lag bei Männern unter fünfundvierzig vorn? [short pause] [explaining] Dort führte die AfD, mit achtundzwanzig Prozent.

Bei Frauen in diesem Alter lag die Linke knapp vorn, mit neunzehn Prozent. Und bei Frauen ab fünfundvierzig wieder die Union.

Vier Gruppen ergeben also drei verschiedene Sieger.

[curious] Am meisten überraschen aber die Männer ab fünfundvierzig selbst. [explaining] Bis neunundfünfzig lagen AfD und Union fast gleichauf, beide bei rund dreißig Prozent. Ab siebzig führte die Union dagegen mit einundvierzig zu vierzehn.

Und fast zwei von drei Stimmen kamen von Menschen ab fünfundvierzig.

[warm] Hat deine Gruppe so gewählt wie du? [short pause]

[curious] Und beim nächsten Familienessen kannst du ja mal fragen: (zurück zum Anfang)

## F Higgsfield

- nicht nötig, alles entsteht im eigenen Code

## G Animation und Kamera (drei Stiltests, `stiltests/maenner_*`)

- **1 HiFi-Anlage:** Drehknöpfe für Alter und Geschlecht rasten, fünf Skalen stellen sich um. Beim Ausbau: Nahaufnahmen von Reglern und Rollen, Zahlen nicht leer stehen lassen
- **2 Hundert Wähler:** 100 Menschen in einer Halle, Lampen gehen aus, Lichtbahnen in genauer Länge. Beim Ausbau: feinere Figuren für Nahaufnahmen
- **3 Wahlabend in 2D:** Regler und Balken. Beim Ausbau: graue Figuren („Andere“) erklären, größere Bewegung am Anfang
- immer: alle Parteien gleich dargestellt, Längen maßstäblich, FDP und BSW nicht vergessen, Zahlen mindestens 1,8 s ruhig

## H Übergänge und Sounddesign

- ein Aufbau, keine Schnitte; Wechsel über Alter und Geschlecht
- Rasten, Lampen und Relais aus der Epidemic-Sammlung (`neuwahl/sfx`, `zeichen/sfx`), Musik „Star Voyage“ (Out To The World)
- erste zwei Sekunden kräftig, danach leiser; Testmischung `ton_test.py`

## I YouTube

Siehe `social/Texte.md`.

## Faktencheck

- Alle Prozentzahlen zweimal unabhängig aus der amtlichen Tabelle gerechnet
- Nicht sagen: „die Linke flöge raus“, Sitzzahlen, „die Alten entscheiden“
- „Knapp“ bei der Linken nicht streichen (19,3 zu 18,1 Prozent)
- „Männer“ enthält in der Statistik auch „divers“ und „ohne Eintrag“, „ab 45“ heißt Jahrgang 1980 und älter
