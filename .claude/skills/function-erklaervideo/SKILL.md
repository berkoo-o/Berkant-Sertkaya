---
name: function-erklaervideo
description: Kurzablauf für ein neues function.-Erklärvideo (TikTok/Reels/Shorts). Es gelten die Regeln in CLAUDE.md, dieser Skill ist nur die Checkliste.
---

# function. – Checkliste für ein neues Video

Es gilt `CLAUDE.md`. Der frühere Styleguide (Stimme „Rupert“, Nebel-Look, Poppins, rotes Ring-Cover, Logo-Outro) ist abgelöst und steht nur noch in `CLAUDE_Archiv.md`.

1. Fakten mit Quellen und Stand prüfen, offene Zahlen weglassen.
2. Drehbuch `<ordner>/Drehbuch_*.md` (A bis I und Faktencheck), 60 bis 90 Sekunden, Loop-Satz, Schlussfrage.
3. Drei wirklich verschiedene Stiltests nebeneinander zeigen, Wahl abwarten.
4. Tom (ElevenLabs, zwei Takes), Wortzeiten, Zeittabelle `src/zeit.js`: Bild, Text und Ton hängen nur daran.
5. Bauen. Text nur über `schrift/`. Kontaktbogen über das ganze Video, dann eine Runde mit zwei bis drei Prüf-Agenten.
6. Ton: echte Geräusche auf sichtbaren Bewegungen, leiser als die Stimme, −14 LUFS, Loop ohne Naht, `SOUNDS.md`.
7. Nach dem „Go“ rendern, dann prüfen: Länge, Bildzahl, Lautheit, Naht, Einzelbild-Ausreißer, Kontaktbogen.
8. Thumbnail „Galerie A“, Social-Texte, `kit/hochladen.json`, `node kit/hochladen.mjs`, pushen, schicken.
