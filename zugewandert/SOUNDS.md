# Geräusche „Deutschland ohne Zugewanderte“ (Leere Garderobe)

Stand: 25.12.2026. Mischung mit `python zugewandert/audio_zugewandert.py` (mit `-v` samt Prüfwerten und Ablaufplan). Vorher `node zugewandert/ereignisse.mjs` (gemeldete Bewegungen) und `node zugewandert/fahrt.mjs` (jedes einzelne Stück und das Tempo der Kamera) starten. Ausgabe `mix_zugewandert_music.flac` (mit Musik) und `mix_zugewandert_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 2.932.364 Samples (61,091 s = 28 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel höchstens −1,5 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife.

**Zeiten:** Jedes gleitende Stück wird in `fahrt.mjs` einzeln am Bild gemessen: Der Haken klickt, sobald er frei ist, und der Stoff rauscht dort am lautesten, wo das Stück am schnellsten ist. Dabei wandert der Klang mit dem Stück zur Seite. Alles andere kommt aus `ereignisse.json`; meldet ein Abschnitt eine Klangart nicht, gilt der eigene Plan aus den Wortzeiten (`PLANUNG`). Welches gemeldete Wort zu welchem Klang gehört, steht in `WOERTER`. Unbekannte Wörter bleiben stumm und werden gemeldet. Einzelne Klänge lassen sich mit `AUS` abschalten, zum Beispiel `{(9, 'waage')}`.

**Klangwelt:** Unter dem ganzen Video liegt leiser Raumton, alle Geräusche bekommen einen Hauch desselben Raums (0,9 s, 17 dB leiser). Der Einstieg ist am kräftigsten: Auf den fünf gleitenden Stücken sitzen Schaben, Klicken und Stoffrauschen, danach wird es ruhiger. Bei schnellen Folgen ist nicht jeder Bügel einzeln zu hören. Am Schluss setzen die fünf Bügel wieder auf ihren Haken auf und schwingen leise über die Naht.

**Nichts Wertendes:** Beim Beben klirren nur die Bügel, es gibt kein Grollen. Beide Münzröhren klingen mit denselben Ausschnitten und demselben Pegel, ebenso liegen die Papierbündel auf beiden Schalen gleich weit unter der Stimme und haben denselben Ton. Die Waage bekommt keinen Schlussklang, denn sie entscheidet sich nicht.

**Musik:** „Displaced“ (Robert Ruth, Epidemic Sound, 110 BPM, ID 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9, Datei `ohnesteuern/sfx/musik.48k.wav`), taktgenau gesetzt (Takte ab 0 gezählt): 19 bis 23 ohne Bassschlag unter Einstieg und Gedankenspiel, 24 bis 30 mit Schlag ab 10,91 s („Die Kliniktüren …“), 13 bis 15 fast nur als Fläche ab 26,18 s („Bricht also alles zusammen?“), 28 bis 38 mit Schlag ab 32,73 s („Plötzlich stehen Millionen Wohnungen leer“), Atempause 39 ab 56,73 s unter der Schlussfrage, dann 18. Weil auf 18 wieder 19 folgt, läuft die Musik über die Naht ohne Schnitt weiter. Über 250 Hz liegt sie 22 dB unter der Stimme, der Sub-Bass ist um 8 dB abgesenkt, dazu sanftes Ausweichen um bis zu 5 dB.

**Stimme und Mischung:** Die Stimme wird unverändert ab t = 0 übernommen. Die Geräusche weichen ihr nur im Sprachband (500 bis 4000 Hz) Wort für Wort aus, mindestens 10,5 dB Abstand (im Einstieg rund 6 dB), und kommen in jeder Pause sofort zurück.

**Alle Geräusche sind Aufnahmen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Eine Angabe zu KI-Klängen liefert die Schnittstelle nicht. Gestaltete Klänge der Bibliothek sind `z_licht1`, `pop` und `z_whoosh`, dem Titel nach vermutlich auch `stoff8`, `stoff9` und `stoff11` (Swooshes). Die Dateien liegen nur lokal in `zugewandert/sfx/`, `ohnesteuern/sfx/` und `zeichen/sfx/` (`<name>.48k.wav`; im Skript steht `z_` für `zeichen/sfx/`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Einsatz |
|---|---|---|---|
| `buegel10` | Objects, Household, Clothes Hanger, Hang On Metal Rail, External, Freestanding | 5e86a289-72b6-4dc7-90d2-5c2d91e787bd | Haken mit kurzem Klang, Schlüsselring am Haken |
| `buegel11` | Objects, Household, Clothes Hanger, Hang On Rail | e0af49a7-7947-442a-8631-00070474855b | Haken klickt frei oder setzt auf |
| `buegel12` | Objects, Household, Clothes Hanger, Slide On Metal Rail | 503026a8-a8a1-4222-99ac-82270e64df3b | Haken schabt am Messing |
| `buegel3` | Clothes Hanger, Slide On Metal Rail 03 | 78cc9402-1147-464f-abc1-f6ab96b2b411 | Haken schabt am Messing, bevor er frei ist |
| `buegel4` | Clothes Hanger, Slide On Metal Rail 05 | c636811d-7d53-486e-a989-6ea08eac2904 | Haken schabt am Messing |
| `buegel5` | Objects, Household, Clothes Hanger, Hang And Slide On Metal Rail 01 | d0613aea-3997-4b51-9df0-66ddd79286a3 | Haken klickt frei oder setzt auf |
| `buegel6` | Objects, Household, Clothes Hanger, Hang And Slide On Metal Rail 02 | 95607372-1010-4f11-970d-1f80ac1687d6 | Haken klickt frei oder setzt auf, kräftig im Einstieg |
| `buegel8` | Objects, Household, Clothes Hanger, Hang And Slide On Metal Rail 05 | eb4bdc8c-63dd-4e24-87b4-8fffe87e2e9f | Haken klickt frei |
| `buegel9` | Objects, Household, Clothes Hanger, Hang And Slide On Metal Rail 03 | a9adfbc5-da77-400d-a09e-c5e9adedb9f8 | Haken klickt frei oder setzt auf, kräftig im Einstieg |
| `bus1` | Vehicles, Bus, Engine, Shut Down, Engine Perspective | 60ccd224-2f7a-4ad5-ba39-3d502d210cd4 | Motor schüttelt aus (Tacho) |
| `glastuer4` | Doors, Electric, Automatic Door, Glass, Sliding, Quiet, Open & Close, Constant Hum, Interior 02, Schoeps MK41 | 4496936c-2ca3-44c8-9e47-0b32c1126806 | Glasschiebetür öffnet |
| `glastuer5` | Doors, Electric, Automatic Door, Glass, Sliding, Quiet, Open & Close, Constant Hum, Interior 01, Schoeps MK41 | 8007f3cc-d99c-43e9-a7ae-89875fc50152 | Glasschiebetür entriegelt und schlägt weich an |
| `haken2` | Objects, Bag, Handbag, Hang On Hook | cd47ce13-5a9a-4630-afb2-f666672b2d2c | Einkaufstasche löst sich vom Haken |
| `holzbuegel1` | Objects, Household, Coat Hangers, Wooden, Hotel Closet, Movement 01 | 0ad67aee-617b-4ec2-9487-bf09f30cdc3b | Nachbarbügel schwingen nach (Einstieg), Beben |
| `holzbuegel2` | Objects, Household, Coat Hangers, Wooden, Hotel Closet, Movement 02 | e528eecc-eab2-40b0-850d-696d40a306b6 | Beben, Nachschwingen über die Naht |
| `jacke1` | Cloth, Movement, Jacket, Thick, Fast, Slow | d693ef10-2841-4d51-8e5c-364e49c4d599 | Stoff: Jacken und Mäntel |
| `kette1` | Chains, Movement, Chain, Light Movement, Soft 02 | 6d70fb74-8b49-4e4f-b9a3-ed05fda222f7 | Ketten der Waage, wenn ein Bündel landet |
| `klirr4` | Objects, Household, Closet Clothes Hangers Racks Rattle | 880264d4-01f4-471f-b878-7da6077edc08 | Beben: feines Klirren von links nach rechts |
| `klirr5` | Objects, Household, Coat Hangers, Metal, Wardrobe, Rummage | 9d731274-966b-4798-a52c-b69fdad38e32 | Beben: Metallhaken klirren |
| `licht4` | Mechanical, Switch, Light Switch, Turn On, Off, Apartment 15 | 5d3ea912-92aa-4f08-8b04-a5dd1d1f8ce8 | OP-Leuchte: Schalter |
| `lkw1` | Vehicles, Interior, Truck, Semi, Volvo, Onboard, Steady Driving, Slow Down, Stop | 8fca25d0-ad82-4553-b9cf-cd98dfe61001 | Fahrgeräusch unter der zitternden Tachonadel, läuft mit ihr aus |
| `mantel1` | Cloth, Handle, Hanging Winter Coats 01 | 21d35a1b-8d2e-4898-a104-5deb5bbe5a9e | Stoff: Mäntel |
| `mantel2` | Cloth, Movement, Coat, Jacket, Thick, Arm Sleeve | 00842817-018f-41d3-8c1a-119490de6881 | Stoff im Einstieg |
| `mopp1` | Objects, Household, Cleaning, Broom, Handle, Lean On Wall | d7a8d30f-c9b4-4535-8731-f63f8d1b6ff5 | Mopp: Holzstiel |
| `mopp3` | Metal, Impact, Table With Wood Stick | 7d62b80a-e32c-43b5-9f14-27f89542c630 | Mopp trifft den Edelstahltisch und prellt nach |
| `muenzjar1` | Objects, Coin, Glass, Several, Jar, Drop, Into | 861bb354-889c-4649-97ec-423ba0d88d0f | Münzen rieseln |
| `papier1` | Paper, Impact, Pack, Put On Surface 01 | f1aab21d-8c81-4b21-a438-5a11b38712a3 | Papierbündel rechts |
| `papier2` | Paper, Impact, Pack, Put On Surface 02 | 1c7212a7-adf8-4fd6-a49f-b2daeb3a8cd0 | Papierbündel links |
| `papier5` | Paper, Impact, Pack, Drop Down On Surface | 71a8f385-1b5e-430b-ae2f-9ea0c494aa7b | Papierbündel, tiefer Anteil |
| `ping1` | Metal, Impact, Ping, Small | cfb14253-3381-45ff-8880-ee295cd350a5 | Heft liegt am Messingfach an (Ton D) |
| `quietsch1` | Metal, Friction, Lamp, Creak | 25d34f6f-66a5-4a56-89d4-c73463abb911 | Waage knarzt ganz leise |
| `raum3` | Ambience, Room Tone, Very Quiet, Hallway B | 1896d1af-b727-4efc-a270-0c3de1b05993 | Raumton, durchgehend (kleine Knackser der Aufnahme sind weggeregelt) |
| `schale1` | Metal, Tonal, Impact, Metal Bowl, Resonate | 83cc3124-6ef9-4f82-9025-65625b69f386 | Messingschale klingt nach (auf den Ton D gestimmt, passend zur Musik in g-Moll) |
| `schlitz2` | Games, Misc, Playing Cards, Deck, Slide Out Of Card Box | ef7eeb02-cc0a-4f95-967c-6d76a29de07c | Heft löst sich aus dem Fach |
| `schluessel1` | Objects, Keys, Hang On Hook | 4ca7577d-ec29-44d4-bcf2-d18a51c98c31 | Schlüssel an den Haken, Schlüssel löst sich |
| `schluessel2` | Objects, Keys, Jingle, Hand | 7a867d2b-edc3-4a96-a5ca-0d4cfeb9e88e | Schlüssel kommt klimpernd nach vorn |
| `schluessel3` | Objects, Keys, Soft Impact, Keys Jingle | fc6a99ce-5221-47f9-a19f-cef2e4c9ddcc | Schlüssel an den Haken |
| `schluessel4` | Objects, Keys, Soft Impact, Keys Jingle, Short | ecb668f5-d67f-454c-84b4-5eb73f0e2426 | Schlüssel an den Haken |
| `schluessel5` | Objects, Keys, Jingle, In The Air | 62506303-e4e5-4f41-aa7d-9ceddeea0980 | Schlüssel klimpern im Flug |
| `schluessel6` | Objects, Keys, Medium Keys, Fast Movement | 5a070323-cd3a-4a12-b34c-90ce883aa59b | Schlüsselbund löst sich vom Haken |
| `schrank1` | Objects, Household, Clothing, Item On Hanger, Put Into Wardrobe | 9eaeba85-bea9-4107-ba21-bd29c471bc64 | Körper der Bügelgeräusche im Einstieg und am Schluss |
| `steth2` | Communications, Audio Visual, Headphones, Handling, On, Off | dac1d9b9-b56b-4625-a585-71c59dd5a8e6 | Stethoskop tippt gegen den Kittel (Kopfhörerbügel mit Kabel, eine Stethoskop-Aufnahme gibt es in der Bibliothek nicht) |
| `stoff11` | Swooshes, Swish, Organic, Cloth | 287d8894-053a-484e-b84f-d439d8fa3d08 | Luft im Stoff, Fahrten |
| `stoff12` | Cloth, Handle, Raincoat, Arm Slide Out Of Sleeve | 4c157760-5451-4c8a-97be-e0efba8738e6 | Stoff: Kasacks |
| `stoff2` | Cloth, Movement, Fast 03 | 44d49670-0e1b-470f-a6aa-414b4a91beaf | Stoff: Jacken |
| `stoff3` | Cloth, Movement, Fast 04 | 4e9f7218-a9a1-4bb5-9563-d808edb6482c | Stoff: Jacken und Mäntel |
| `stoff5` | Cloth, Movement, Clothes, Rummage, Light Material | bf2794d2-e833-4e73-b407-420136a0ab40 | Stoff: leichte Kleidung, Kittel mit Stethoskop |
| `stoff6` | Cloth, Handle, Foley Set Fabric, Jacket, Equip, Scrape, Short 02 | 43ad9e33-745e-4d8b-a19d-c08b82386848 | Stoff: Kittel, Kasacks |
| `stoff7` | Cloth, Handle, Foley Set Fabric, Jacket, Equip, Scrape, Soft 02 | d2ccd719-45af-4ad7-a648-617ef1e2daf2 | Stoff: Kittel, Kasacks |
| `stoff8` | Swooshes, Whoosh, Airy, Cloth, Movement 01 | 748830dc-0209-40a9-a005-118c5b10a1ae | Luft im Stoff, Fahrten |
| `stoff9` | Swooshes, Whoosh, Airy, Cloth, Movement 02 | e8991406-c5c6-4c43-8e79-db1dc451a94b | Luft bei der Fahrt zum Kittel |
| `tasche2` | Objects, Bag, Cloth Bag, Movement 02 | 90b78684-a00a-4953-801f-2b752cdbc384 | Einkaufstasche |
| `vorhang1` | Windows, Covering, Curtains, Heavy, Large, Pull 01 | 4c725b34-3dac-4b5e-8e08-1b7fe5b19e8e | Stoff: schwere Bahn, die immer schneller gleitet |
| `vorhang2` | Windows, Covering, Curtains, Pulled 03 | 4d5e6a31-cf99-4158-9f65-456dcfacd568 | Stoff: leichte Bahn, die immer schneller gleitet |
| `zieh3` | Paper, Friction, Envelope, Slide | a5da9fbb-5b96-4968-8ac5-f7c76c9dfc0a | rechtes Heft gleitet heraus |
| `zieh4` | Objects, Book, Slide Out Of Bookcase | b5d7da2a-14d3-4298-ac36-66cecf2553e5 | linkes Heft gleitet heraus |
| `muenzglasroll2` | Objects, Coin, Money, Coins, Multiple In Jar, Roll, Concrete 01 | bb37e715-9752-4d82-b6cd-e2dc67aab3a2 | Münzen rieseln, tieferer Anteil (aus `ohnesteuern/sfx/`) |
| `muenzhand2` | Objects, Coin, Money, Coins, Drop 02 | 6002100f-09d7-4b52-a72a-85a7f9c75b44 | letzte Münzen (aus `ohnesteuern/sfx/`) |
| `neonan` | Electricity, Buzz & Hum, Fluorescent Light, Buzz & Short, Power Up, Light Switch, On, Off | b4487c26-cbe0-4cdc-8131-8816103e9822 | leises Summen der OP-Leuchte (aus `ohnesteuern/sfx/`) |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | Blase „Folgen“, sehr leise (aus `ohnesteuern/sfx/`) |
| `z_licht1` | Mechanical, Switch, Designed, Spotlight, Dramatic, Switch On 01 | f882ab80-c5f3-4f1a-8c9c-8cae036f20d7 | OP-Leuchte: weicher, tiefer Lichtschlag (`zeichen/sfx/licht1`) |
| `z_schalt1` | Mechanical, Switch, Light Switch, Turn On, Off, Apartment 13 | 5285a5df-aa6f-490b-b2bc-2bf87ea70253 | OP-Leuchte: erstes Aufflackern (`zeichen/sfx/schalt1`) |
| `z_schalt2` | Mechanical, Switch, Light Switch, On, Off | 2b2e2214-2f82-4614-a840-75eb7bff59b7 | Vorrat für ein gemeldetes „Klick“ (`zeichen/sfx/schalt2`) |
| `z_taste2` | Mechanical, Click, Button, Press, Old, Metallic | 68d882b0-6281-48ea-941e-ef45c3272e9d | Tachonadel liegt am Anschlag (`zeichen/sfx/taste2`) |
| `z_whoosh` | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | leise Luft bei den Fahrten zwischen den Bildern (`zeichen/sfx/whoosh`) |

Weitere Aufnahmen in `zugewandert/sfx/` (zum Beispiel aus der früheren Papier-Fassung) sind geladen, aber nicht in der Mischung.

## Ablaufplan

Pegel in dB gegen das laute Zehntel der Stimme (lautestes 50-ms-Stück, vor dem Ausweichen im Sprachband). Der Plan wird bei `audio_zugewandert.py -v` neu geschrieben.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,55 | ein Stück gleitet ab | `buegel11` `buegel3` `stoff6` `stoff11` | -13.5 |
| 1,57 | ein Stück gleitet ab | `buegel9` `buegel4` `stoff7` `stoff11` | -14.2 |
| 2,11 | ein Stück gleitet ab | `buegel6` `buegel3` `stoff6` `stoff8` | -14.2 |
| 3,40 | Kamera gleitet zum Kittel: Hauch Luft | `z_whoosh` `stoff9` | -26.0 |
| 3,55 | Stethoskop schwingt gegen den Kittel | `steth2` `stoff5` | -18.0 |
| 5,15 | Fahrt zum nächsten Bild: Hauch Luft (2.3 Bildbreiten/s) | `z_whoosh` `stoff11` | -19.3 |
| 7,70 | zwei Stücke gleiten ab | `buegel5` `buegel8` `buegel12` `mantel1` `jacke1` `stoff11` | -13.5 |
| 9,33 | Zwei Hefte schieben sich aus den Messingfächern | `zieh4` `zieh3` `schlitz2` `ping1` | -14.0 |
| 10,96 | Fahrt zum nächsten Bild: Hauch Luft (2.4 Bildbreiten/s) | `z_whoosh` `stoff8` | -19.2 |
| 11,75 | Glasschiebetür öffnet | `glastuer4` `glastuer5` | -11.0 |
| 14,85 | ein Stück gleitet ab | `buegel9` `buegel3` `stoff12` `stoff11` | -14.5 |
| 16,07 | Fahrt zum nächsten Bild: Hauch Luft (2.1 Bildbreiten/s) | `z_whoosh` `stoff11` | -19.9 |
| 16,57 | OP-Leuchte schaltet ein | `z_schalt1` `licht4` `z_licht1` `neonan` | -12.5 |
| 17,51 | Mopp kippt gegen den Edelstahltisch | `mopp3` `mopp1` | -11.7 |
| 19,67 | 6 Stücke gleiten in schneller Folge ab | `buegel5` `buegel9` `buegel10` `buegel4` `stoff6` `stoff5` `stoff7` `stoff8` | -12.5 |
| 21,49 | Fahrt zum nächsten Bild: Hauch Luft (2.5 Bildbreiten/s) | `z_whoosh` `stoff11` | -19.1 |
| 22,71 | Motor läuft aus, die Nadel fällt auf 0 | `lkw1` `bus1` `z_taste2` | -11.5 |
| 24,03 | Fahrt zum nächsten Bild: Hauch Luft (2.1 Bildbreiten/s) | `z_whoosh` `stoff8` | -19.9 |
| 24,34 | 4 Stücke gleiten in schneller Folge ab | `buegel5` `buegel11` `buegel3` `stoff3` `jacke1` `stoff11` | -13.0 |
| 25,69 | Fahrt zum nächsten Bild: Hauch Luft (2.4 Bildbreiten/s) | `z_whoosh` `stoff11` | -19.2 |
| 26,94 | Alle Bügel klirren fein | `holzbuegel2` `holzbuegel1` `klirr5` `klirr4` | -9.0 |
| 29,33 | Schild klappt | `schrank1` `ping1` | -20.2 |
| 29,46 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -21.0 |
| 29,57 | Schild klappt | `schrank1` `ping1` | -20.2 |
| 29,77 | Schild klappt | `schrank1` `ping1` | -20.2 |
| 30,31 | Patientenhemd gleitet ab | `buegel9` `buegel12` `vorhang2` `stoff11` | -15.0 |
| 31,00 | Einkaufstasche gleitet vom Haken | `buegel6` `buegel3` `tasche2` `haken2` | -15.0 |
| 31,66 | Schlüsselbund gleitet klimpernd ab | `schluessel6` `schluessel5` | -15.0 |
| 32,34 | Fahrt zum nächsten Bild: Hauch Luft (2.2 Bildbreiten/s) | `z_whoosh` `stoff11` | -19.6 |
| 33,57 | Schlüssel hängt sich an den Haken | `schluessel1` `schluessel5` `buegel10` | -14.0 |
| 33,99 | Schlüssel hängt sich an den Haken | `schluessel4` `schluessel5` `buegel10` | -15.5 |
| 34,31 | Schlüssel hängt sich an den Haken | `schluessel1` `schluessel5` `buegel10` | -15.5 |
| 34,55 | Schlüssel hängt sich an den Haken | `schluessel3` `schluessel5` `buegel10` | -15.5 |
| 35,15 | Schlüssel kommt nach vorn | `schluessel1` `schluessel2` `stoff11` | -16.0 |
| 37,21 | Fahrt zum nächsten Bild: Hauch Luft (2.2 Bildbreiten/s) | `z_whoosh` `stoff8` | -19.7 |
| 38,28 | Münzen rieseln | `muenzjar1` `muenzglasroll2` `muenzhand2` | -13.5 |
| 42,91 | ein Stück gleitet ab | `buegel5` `buegel4` `stoff2` `stoff8` | -15.0 |
| 44,42 | Münzen rieseln | `muenzjar1` `muenzglasroll2` `muenzhand2` | -13.5 |
| 47,24 | 9 Stücke gleiten in schneller Folge ab | `buegel8` `buegel9` `buegel5` `buegel3` `stoff6` `vorhang1` `mantel1` `jacke1` `stoff7` `stoff11` | -14.0 |
| 49,28 | Fahrt zum nächsten Bild: Hauch Luft (2.4 Bildbreiten/s) | `z_whoosh` `stoff11` | -19.2 |
| 50,67 | Waage knarzt ganz leise | `quietsch1` | -26.2 |
| 51,91 | Papierbündel landet auf der Messingschale | `papier2` `papier5` `schale1` `kette1` | -11.5 |
| 52,70 | Papierbündel landet auf der Messingschale | `papier1` `papier5` `schale1` `kette1` | -11.5 |
| 54,55 | Papierbündel landet auf der Messingschale | `papier2` `papier5` `schale1` `kette1` | -15.5 |
| 54,55 | Papierbündel landet auf der Messingschale | `papier1` `papier5` `schale1` `kette1` | -15.5 |
| 56,59 | Fahrt zum nächsten Bild: Hauch Luft (1.5 Bildbreiten/s) | `z_whoosh` `stoff11` | -21.5 |
| 59,72 | 5 Stücke kehren zurück und hängen sich an ihre Haken | `stoff3` `buegel6` `stoff6` `buegel9` `stoff12` `buegel11` `buegel5` `stoff5` `buegel10` `schrank1` `holzbuegel2` | -7.0 |
| 61,03 | zwei Stücke gleiten ab | `buegel5` `buegel12` `vorhang1` `vorhang2` `stoff8` | -12.5 |
<!-- Plan Ende -->
