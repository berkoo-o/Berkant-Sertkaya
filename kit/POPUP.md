# Pop-up-Buch-Videos: Ablauf

1. Drehbuch (`<ordner>/drehbuch.json`: saetze, seiten, faktencheck, social), Stimme mit zwei Takes, am Ende der Aufnahme der erste Satz noch einmal.
2. `voice/take2.mp3`, `voice/words_take2.json`, `voice/saetze_text.json` → `python kit/stimme_schleife.py <ordner> 2 1.6` (Schleife auf ganze Takte, `saetze.json`, `worte.json`).
3. `<ordner>/popup.json` schreiben (Muster `zugewandert/`, `neuwahl/`) → `python kit/popup_neu.py <ordner>` legt Buch, Zeitplan, Titel, Untertitel und Render-Einstellungen an. Erneutes Starten überschreibt `src/zeit.js, buch.js, video.js, ov.js, papier.js, teile.js, szene.js, formen.js` und `video.html`, nicht die Seitenmodule.
4. Bauen: Workflow `kit/popup_bauen.workflow.js` (args: ordner, seiten, ton).
5. Prüffilm: `FPS=50 node kit/preview.mjs "<ordner>/video.html?n=10&z=2" <roh.mp4> 3` (rund 4 Minuten), dann Workflow `kit/popup_pruefen.workflow.js`.
6. `node <ordner>/ereignisse.mjs`, `python <ordner>/audio_<ordner>.py -v`, `node render-pc.mjs <ordner>` (rund 45 Minuten), `bash kit/film_pruefen.sh`, `kit/hochladen.json` + `node kit/hochladen.mjs`. Datei unter 100 MB halten (GitHub).
7. Thumbnail: `node <ordner>/thumb.mjs thumbs/motive_modell/<name>.png 0 "<kamera>"`, Eintrag in `thumbs/galerie.html`, `DIR=motive_modell node thumbs/render_galerie_alle.mjs <name>`.
