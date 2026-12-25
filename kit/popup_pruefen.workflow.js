export const meta = {
  name: 'pop-up-buch-pruefen',
  description: 'Eine Prüfrunde für ein Pop-up-Buch-Video: drei Prüfer, danach Fehler je Seitengruppe beheben',
  phases: [{title: 'Prüfen'}, {title: 'Beheben'}],
}
// args: {ordner, thema, module: ['s1_…', …], gruppen: {name: ['s1_…', …]}, film: 'Pfad zum Prüffilm (50 Bilder/s, wenige Teilbilder)', extra}
const O = args.ordner, SC = `C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/os/js/${O}`
const BEFUND = {type: 'object', properties: {befunde: {type: 'array', items: {type: 'object', properties: {t: {type: 'number'}, bis: {type: 'number'}, datei: {type: 'string', enum: [...args.module, 'buch', 'ov', 'andere']}, was: {type: 'string'}, loesung: {type: 'string'}, schwere: {type: 'string', enum: ['muss', 'soll', 'kann']}}, required: ['t', 'datei', 'was', 'loesung', 'schwere']}}, gesamt: {type: 'string'}}, required: ['befunde', 'gesamt']}
const GEM = `Du prüfst ein fast fertiges TikTok-Erklärvideo (1080 × 1920, 50 Bilder/s, nahtloser Loop): ${args.thema}. Pop-up-Buch aus Papier in Three.js, Ordner C:/Users/sertk/function/${O}. Lies BAUEN.md, drehbuch.json, src/zeit.js (Toms Text mit Zeiten), src/ov.js (Titel, Untertitel).
Prüffilm ohne Ton (wenige Teilbilder, deshalb körnige Schatten und harte Unschärfe, das ist KEIN Fehler): ${args.film} (Bildnummer / 50 = Sekunde). Ziehe dir mit ffmpeg Kontaktbögen und Einzelbilder nach ${SC}/pruef_<dein name>/ und sieh sie mit Read selbst an. Einzelne Stellen in Endqualität: node film.mjs <bild.jpg> "12.4,12.6" 96 1080 2.
Es gibt genau EINE Prüfrunde. Melde nur, was ein normaler Zuschauer auf dem Handy bemerkt oder was das Video spürbar besser macht, jeder Befund selbst im Bild gesehen. „muss“ = sichtbarer Fehler, „soll“ = deutlicher Gewinn. Höchstens 14 Befunde, die wichtigsten zuerst, je mit genauer Zeit und umsetzbarer Lösung. Ändere keine Dateien. ${args.extra || ''}
DEIN BLICK: `
phase('Prüfen')
const N = ['hook', 'fehler', 'kamera'], R = await parallel([
  `Hook, Verständnis, Zuschauerbindung, Fairness (Name: hook). Erste drei Sekunden Bild für Bild: Passiert sofort etwas, versteht man das Thema ohne Ton? Jede Station: Sieht man genau dann, wenn Tom es sagt, das Richtige groß in der Bildmitte? Zu viel gleichzeitig oder länger als etwa 2,5 s nichts? Zahlen klar, richtig und zählbar (nachzählen!)? Stimmt der Schluss mit Frage und Loop (letztes gegen erstes Bild)? Inhaltliche Fehler, Rechtschreibung, einseitige oder verletzende Darstellung?`,
  `Animationsfehler (Name: fehler). Bögen alle 0,1 s über das ganze Video, dazu ein Skript, das Bild-zu-Bild-Unterschiede je Bildbereich misst und Ausreißer meldet; jeden Ausreißer ansehen. Achte auf: Teile, die plötzlich erscheinen oder verschwinden (besonders beim Auf- und Umblättern und beim Zurückblättern), Durchdringen, durch die Kartonseite Stechendes, Schweben, Flimmern (gleiche Ebene), Reste am Rand.`,
  `Kamera, Übergänge, Bildaufbau, Schrift (Name: kamera). Kamerafahrt nachrechnen (window.KAM): ruckelt, stoppt oder rast sie? Titel, Zahlen, Quellen, Untertitel überall gut lesbar, nichts dahinter mit eigener Schrift? Hauptmotiv in der sicheren Mitte (x 60 bis 1020, y 520 bis 1390; rechts unten ab y 850 liegen bei x > 940 die Knöpfe von TikTok)? Angeschnittene Schilder, Symmetrie, Schärfe auf dem Hauptmotiv?`,
].map((p, i) => () => agent(GEM + p, {label: N[i] + ' ' + O, phase: 'Prüfen', schema: BEFUND})))
const alle = R.flatMap((r, i) => r ? r.befunde.map(b => ({...b, von: N[i]})) : []).filter(b => b.schwere !== 'kann'); log(`${alle.length} Befunde`)
const GR = {...args.gruppen, rahmen: ['buch', 'ov', 'andere']}
phase('Beheben')
const F = await parallel(Object.entries(GR).filter(([, l]) => alle.some(b => l.includes(b.datei))).map(([k, l]) => () => agent(`Du behebst Befunde an einem fast fertigen Three.js-Video (Pop-up-Buch aus Papier): ${args.thema}. Ordner C:/Users/sertk/function/${O}. Lies BAUEN.md und deine Dateien: ${l.map(x => x === 'andere' ? 'src/video.js, video.html, src/papier.js' : `src/${x}.js`).join(', ')} (samt Hilfsdateien, die nur sie benutzen). Ändere nur diese (andere Agenten arbeiten gleichzeitig an den übrigen).
Prüffilm vor den Änderungen: ${args.film} (Bildnummer / 50 = Sekunde). Befunde (teils doppelt; erst selbst nachsehen, dann beheben; ist einer falsch oder macht die Lösung Neues kaputt, begründet weglassen; „muss“ zuerst):
${JSON.stringify(alle.filter(b => l.includes(b.datei)), null, 1)}
${args.extra || ''}
Nach jeder Änderung mit node film.mjs … "&nur=<nr>" nachsehen, am Ende den Zeitraum deiner Seiten alle 0,1 s samt Umblättern als Bogen. Zeitverschiebungen auch in ereignisse eintragen. Testbilder nach ${SC}/fix_${k}/. Nichts committen, nichts installieren, keine fremden Prozesse beenden, nur ein Browser gleichzeitig. Zügig arbeiten. Ergebnis: Liste je Befund (behoben / weggelassen mit Grund), Pfad des Bogens.`, {label: `fix ${k} ${O}`, phase: 'Beheben'}).then(r => ({k, r}))))
return {gesamt: R.filter(Boolean).map(r => r.gesamt), befunde: alle, fixes: F.filter(Boolean)}
