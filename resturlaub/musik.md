# Musik „Resturlaub“: Wahl und Schnitt

Stand: 27.12.2026. Gewählt ist **„It's Voodoo“** von Ash Niño (Epidemic Sound, Nu-Disco, 105 BPM, ID b5ca6b0f-de9f-3b48-a73d-a2cf05b610b7, laut Epidemic ohne Gesang).

**Niemand hat die Stücke angehört.** Die Wahl beruht allein auf Messwerten (Tempo, Klangfarbe, Aufbau, Pegel). Ob die Musik gefällt, muss der Nutzer an der Mischung entscheiden.

## Warum dieses Stück

- **Verwandt, aber nicht gleich.** Es stammt von demselben Künstler wie „Midnight Specials“ aus dem Urlaubs-Video, hat dasselbe Tempo und von allen dreizehn gemessenen Stücken die ähnlichste Klangfarbe (im Mittel 1,3 dB Abweichung über sechs Frequenzbänder). Aufnahme und Melodie sind andere.
- **Es passt ohne Dehnung.** 48,00 s sind bei 105 BPM genau 21 Takte. Tempo und Tonhöhe bleiben unverändert.
- **Der Aufbau trägt den Film.** Es gibt volle Teile, einen Teil ohne Bass, einen lockeren Teil mit Lücken und eine eintaktige Atempause mit Anlauf. Diese Atempause führt in der Aufnahme selbst in den vollen Teil, deshalb braucht die Naht der Schleife keinen Musikschnitt.

Beim Abstand zur Stimme ist das Stück nur Mittelfeld und praktisch gleichauf mit „Midnight Specials“. Dieser Wert unterscheidet die Kandidaten kaum und hat die Wahl nicht entschieden.

## Gemessene Kandidaten

Klangfarbe = mittlere Abweichung von „Midnight Specials“. Abstand = Musik unter Toms Stimme zwischen 500 und 4000 Hz, während er spricht, bei gleicher Lautstärke aller Stücke und noch ohne Ausweichen.

| Stück | Tempo | Takte für 48 s | Dehnung | Klangfarbe | Abstand | Urteil |
|---|---|---|---|---|---|---|
| **It's Voodoo**, Ash Niño | 105 | 21 | 0 % | 1,3 dB | 20,3 dB | gewählt |
| Spark, AGST (c7b8823d-7317-41bd-89b5-0808f948272e) | 115 | 23 | 0 % | 1,8 dB | 20,8 dB | erste Ausweichmöglichkeit, mehr Druck |
| Big Pants, spring gang (59beb960-9e03-4826-a6ff-dccb522d5e7f) | 115 | 23 | 0 % | 2,4 dB | 21,1 dB | passt, klanglich weiter weg |
| Being Nostalgic, FLYIN (f4b94225-1c1e-4aec-afd2-8fdbcf642781) | 110 | 22 | 0 % | 2,7 dB | 19,8 dB | liegt der Stimme mit am nächsten |
| Foolish Things, Ava Low (d280c082-9883-44a7-8188-a428501f75fb) | 105 | 21 | 0 % | 2,7 dB | 20,7 dB | passt, klanglich weiter weg |
| Midnight Specials, Ash Niño (zum Vergleich) | 105 | 21 | 0 % | – | 20,5 dB | Musik des Urlaubs-Videos |

Ebenfalls gemessen und wegen größerer Abweichung oder nötiger Dehnung nicht genommen: Up to Us, Nice Cream, Breeze, Silk, Short Circuit, In the Zone, STYLE, Soft Speak.

## Schnitt

Alle Schnitte liegen auf der Eins und sind in den 45 ms davor überblendet.

| Zeit im Film | Takte der Aufnahme | Klang | Stelle im Text |
|---|---|---|---|
| 0,00 – 9,14 s | 33 – 36 | voller Teil mit Bass | Hook und „behältst du“ |
| 9,14 – 18,29 s | 16 – 19 | ohne Bass, luftig | drei Punkte der Warnung |
| 18,29 – 27,43 s | 24 – 27 | lockerer Bass mit Lücken | Suche und Beweislast |
| 27,43 – 36,57 s | 37 – 40 | wieder voll | „Zähl …“, Urlaubskonto |
| 36,57 – 45,71 s | 28 – 31 | lockerer Bass mit Lücken | Foto und Schlussfrage |
| 45,71 – 48,00 s | 32 | Atempause mit Anlauf | „heißt es wieder:“, läuft ungeschnitten in Takt 33 am Anfang |

Das Einrasten auf „klauen“ (1,72 s) fällt mit dem vierten Schlag des ersten Takts zusammen (1,714 s).

## Pegel

Über 250 Hz liegt die Musik 22 dB unter der Stimme, der Tiefbass unter 120 Hz ist um 8 dB abgesenkt, und beim Sprechen weicht sie sanft um bis zu 5 dB aus. Einzelne Takte sind um 1,5 bis 3 dB ausgeglichen (Feld `zug` in der Tabelle `MUSIK`), vor allem leiser, wo Tom leise spricht und die Melodie hell ist. In den Sprechpausen ist die Musik damit so laut wie im Urlaubs-Video (−37,5 gegen −38,0 dB).

## Andere Musik ausprobieren

`python resturlaub/audio_resturlaub.py --musik=spark` oder `--musik=midnight` schreibt eine Hörprobe nach `mix_resturlaub_music_<name>.flac`. Das Bild muss dafür nicht neu gerendert werden.
