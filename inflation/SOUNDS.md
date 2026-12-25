# Sounds – So viel ist dein Geld in 10 Jahren noch wert (Knolling, 02.12.2026)

Die Dateien liegen nicht im Repository (Lizenz, alle `sfx/`-Ordner sind ausgeschlossen). Gemischt mit `audio_inflation.py` über `kit/mix.py`. Alle Zeiten sind Stimm-Zeiten (im Video 0,15 s später).

| Sound | Quelle (Epidemic-ID) | Einsatz |
|---|---|---|
| Musik „Radar Focus“ | Epidemic (Blue Saga), `rundfunk/sfx/epidemic/music_radar_focus` | Bett unter der Stimme |
| swipe | Epidemic `33c031ff-653e-4842-b145-e2830616b1eb` („User Interface, Motion, Swipe 08“), Datei aus dem Feld-Video | Wein, Kaffee und Käse werden bei „nur noch das hier“ aus dem Bild gezogen (5,66 s und leiser 5,9 s) |
| receipt_print | Epidemic `54644c85-f1a0-4cbc-adb0-4376fe506ade` („Machines, Antique, Cash Register, Printing, Receipt, Light“), Datei aus dem 2027-Video | ganz leise, während der Kassenbon die Jahre 2026 bis 2036 hochzählt (15,0–17,64 s) |
| coins_handful | Epidemic `528e259c-0839-4835-8fc8-f829cbbe1c0b` („Coins, Handful, Drop Onto Wood“), Datei aus dem Rundfunk-Video | die verlorenen Münzen werden rot: Station 1 in einer Welle (22,2 s), Station 2 nur beim Sprung 2022 (31,5 s), Station 3 beim ersten Jahresschritt (43,0 s) und leiser in der Mitte (44,5 s) |
| whoosh, clicks | Epidemic, vom Nutzer geliefert (`paket-test/sfx_epidemic/`, Kopie in `rundfunk/sfx/`) | fünf Kamerafahrten (8,0 s, 19,9 s, 25,7 s, 38,8 s, 49,9 s); ein Klick, wenn auf dem Bon 102,00 € (11,75 s) und 121,90 € (17,64 s) stehen, und je einer, wenn auf der Karte das Ergebnis erscheint (82 € bei 23,8 s, 77 € bei 36,15 s, 51 € bei 46,6 s) |
| pop | Epidemic (Vermögen-Video) | die drei Karten unter den Münzfeldern erscheinen (20,75 s, 26,75 s, 39,75 s) |
| Outro | wie in den anderen Videos (`kit/mix.py`) | Logo |

Bewusst ohne Ton: das langsame Heranfahren am Anfang, das Wegschrumpfen der roten Münzen (die Münzwelle davor hat schon ihren Ton) die einzelnen Jahresschritte auf dem Bon und die übrigen Jahresschritte auf den Karten (kein „tztztz“).

Die Stimme ist Tom Magic (ElevenLabs, eleven_v4), Take 1 in `voice/voice.mp3` (56,6 s), Take 2 als Alternative in `voice/take2.mp3`. Die Wortzeiten stammen aus der ElevenLabs-Transkription (`voice/words.json`).
