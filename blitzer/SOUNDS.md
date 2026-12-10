# Sounds – Blitzer (Cockpit-Fahrt)

Alle Effekte stammen aus der Epidemic-Sound-Bibliothek (Connector, Lizenz über das Epidemic-Abo des Kanals). Die Dateien liegen in `blitzer/sfx/epidemic/` und sind nicht im Repository. Gemischt wird mit `python3 audio_blitzer.py` (im Ordner `blitzer/`). Alle Zeiten sind Stimm-Zeiten, im Video beginnt die Stimme bei 0,15 s.

| Datei | Epidemic-Titel | ID | Einsatz (Stimm-Zeit) |
|---|---|---|---|
| interior | Vehicles, Interior, Car, Tesla, Model 3, City Drive, Slow, Idle, Stop For Red Light | 6d79e574-123e-4403-a32e-9f70843be11f | Leises Fahrgeräusch über das ganze Video, gefiltert und geglättet; draußen (0–5,6 s, 13,6–28,4 s, ab 53,5 s) halb so laut, beim Halt an der Polizei (55–59 s) am leisesten, in der Rathaus-Durchfahrt etwas voller |
| flash | Communications, Camera, Flash, Modern, Design 01 | b1cd56e3-e25e-4318-98d4-45d50e05750f | Rote Blitze: Säule 2,62 s, Stativ 10,5 s, Anhänger 11,5 s, zweite Säule 34,42 s, 36,52 s und 39,58 s |
| flash2 | Communications, Camera, Shoot, Single Frame, Flash | 21b0a134-29af-42f9-b59d-2314901d3e86 | Leiser Auslöser-Klick unter jedem Blitz |
| letter | Paper, Friction, Envelope, Slide | a5da9fbb-5b96-4968-8ac5-f7c76c9dfc0a | Der Bußgeldbescheid „115 € + 1 Punkt“ gleitet ins Auto (39,72 s) |
| notify | User Interface, Alert, Mobile Phone, Notification Tone 02 | b671d57a-4e9e-4b0b-bef3-b8753b5b4f2b | Handy: Warnung 30,5 s, Warnung „300 m“ 46,4 s, Bußgeld-Anzeige 49,95 s (tiefer); im Hook keiner, da ist das Handy nicht zu sehen |
| passby | Vehicles, Generic By, Car Pass, Mercedes C220D, Pass By | d59bf5c3-3a2a-43f9-843f-6482215e0de2 | Gegenverkehr 8,5 s, Transporter 18,8 s (draußen, offener gefiltert), 31,0 s, 37,5 s, 44,0 s und Bus 48,0 s (tiefer), jeweils leise |

Dazu wie in allen Videos: Pop beim Blitzerfoto (2,8 s) und beim Einblenden der Frage-Karte (67,5 s, `vermoegen/sfx/epidemic/pop`), Klicks des Nutzers bei der HUD-Karte (6,6 s) und beim Markieren von A und B (72,05 s und 73,65 s, `paket-test/sfx_epidemic/clicks.mp3`), sehr leise Whooshes des Nutzers, wenn die Kamera durchs Fahrerfenster schwebt (5,2 s, 13,3 s, 28,5 s, 53,0 s) und bei der Einfahrt unter das Rathaus (66,6 s), Whoosh und Glocke im Outro (`paket-test/sfx_epidemic/whoosh.mp3`, `jahr2027/sfx/soundza/glock`) und die Musik „Radar Focus“ (Blue Saga, Epidemic). Lautheit beider Fassungen −14 LUFS. Blinker und Sirene aus Fassung 2 werden nicht mehr verwendet.
