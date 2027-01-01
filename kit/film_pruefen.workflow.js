export const meta = {
  name: 'film-pruefen',
  description: 'Eine Prüfrunde für ein Three.js-Video: drei Prüfer, danach Befunde und Feinschliff je Station',
  phases: [{title: 'Prüfen'}, {title: 'Beheben'}],
}
// args: {ordner, kurz (Name für Testordner), thema, lesen (Dateien, die jeder lesen soll), film (Prüffilm), gruppen: {name: {dateien: [...], zeit: '…', auftrag: '…'}}, hinweise}
const O = `C:/Users/sertk/function/${args.ordner}`, SC = `C:/Users/sertk/AppData/Local/Temp/claude/s/574317401072/scratchpad/os/js/${args.kurz}`, G = Object.keys(args.gruppen)
const BEFUND = {type: 'object', properties: {befunde: {type: 'array', items: {type: 'object', properties: {t: {type: 'number'}, bis: {type: 'number'}, gruppe: {type: 'string', enum: G}, was: {type: 'string'}, loesung: {type: 'string'}, schwere: {type: 'string', enum: ['muss', 'soll', 'kann']}}, required: ['t', 'gruppe', 'was', 'loesung', 'schwere']}}, gesamt: {type: 'string'}}, required: ['befunde', 'gesamt']}
const ZONEN = `Sichtbarer Bereich in TikTok (am iPhone des Nutzers gemessen, Video-Pixel): nur x 52 bis 1028; oben bis y 250 verdeckt; Titel und Zahlen links oben (Lage siehe schrift/ANLEITUNG.md, hinter dem Text ruhig halten, keine Schilder oder Schriftzüge dahinter); Untertitel und Quelle y 1390 bis 1565; rechts ab y 950 Knopfspalte x 895 bis 1010; Folgen-Blase x 798 bis 1004, y 861 bis 942.`
const GEM = `Du prüfst ein fast fertiges TikTok-Erklärvideo (1080 × 1920, nahtloser Loop): ${args.thema}. Ordner ${O}. Lies ${args.lesen}.
Prüffilm ohne Ton: ${args.film} (Bildnummer / 50 = Sekunde; wenige Teilbilder und nur jedes zweite Bild, deshalb körnige Schatten, harte Unschärfe und leichtes Ruckeln, das ist KEIN Fehler). Ziehe dir mit ffmpeg Kontaktbögen und Einzelbilder nach ${SC}/pruef_<dein name>/ und sieh sie mit Read selbst an. Einzelne Stellen in Endqualität: im Ordner node film.mjs <bild.jpg> "12.4,12.6" 96 1080 2.
${ZONEN}
Es gibt genau EINE Prüfrunde. Melde nur, was ein normaler Zuschauer auf dem Handy bemerkt oder was das Video spürbar besser macht, jeder Befund selbst im Bild gesehen. „muss“ = sichtbarer Fehler, „soll“ = deutlicher Gewinn. Höchstens 14 Befunde, die wichtigsten zuerst, je mit genauer Zeit und umsetzbarer Lösung. Ändere keine Dateien.
Gruppen (für das Feld gruppe): ${G.map(k => `${k} = ${args.gruppen[k].zeit || ''} ${args.gruppen[k].dateien.join(', ')}`).join(' · ')}
${args.hinweise || ''}
DEIN BLICK: `
phase('Prüfen')
const N = ['hook', 'fehler', 'kamera'], R = await parallel([
  `Hook, Verständnis, Zuschauerbindung, Sachlichkeit (Name: hook). Erste drei Sekunden Bild für Bild: Passiert sofort etwas, versteht man das Thema ohne Ton, ist es stark genug, um nicht weiterzuwischen? Jede Station: Sieht man genau dann, wenn Tom es sagt, das Richtige groß in der Bildmitte? Zu viel gleichzeitig oder länger als etwa 2,5 s nichts? Zahlen klar, richtig und zählbar (nachzählen)? Schlussfrage und Loop (letztes gegen erstes Bild)? Inhaltliche Fehler, Rechtschreibung, einseitige oder kindische Darstellung?`,
  `Animationsfehler (Name: fehler). Bögen alle 0,1 s über das ganze Video, dazu ein Skript, das Bild-zu-Bild-Unterschiede je Bildbereich misst und Ausreißer meldet; jeden Ausreißer ansehen. Achte auf: Teile, die plötzlich erscheinen oder verschwinden, Durchdringen, Schweben, Flimmern (gleiche Ebene), Licht- und Farbsprünge, Reste am Rand, Unnatürliches an Händen und Figuren.`,
  `Kamera, Übergänge, Bildaufbau, Schrift (Name: kamera). Kamerafahrt nachrechnen (window.KAM bzw. kamera.js): ruckelt, stoppt oder rast sie? Hauptmotiv groß genug und in der sicheren Mitte? Titel, Zahlen, Quellen, Untertitel überall gut lesbar, nichts dahinter mit eigener Schrift? Bildhelligkeit und Kontrast (Hauptmotiv immer gut beleuchtet, nicht zu düster), Schärfe auf dem Hauptmotiv, Symmetrie, angeschnittene Schilder?`,
].map((p, i) => () => agent(GEM + p, {label: `${N[i]} ${args.kurz}`, phase: 'Prüfen', schema: BEFUND})))
const alle = R.flatMap((r, i) => r ? r.befunde.map(b => ({...b, von: N[i]})) : []).filter(b => b.schwere !== 'kann'); log(`${alle.length} Befunde`)
phase('Beheben')
const F = await parallel(G.filter(k => args.gruppen[k].auftrag || alle.some(b => b.gruppe === k)).map(k => () => agent(`Du gibst einem Teil eines fast fertigen Three.js-Videos den letzten Schliff: ${args.thema}. Ordner ${O}. Lies ${args.lesen} und deine Dateien: ${args.gruppen[k].dateien.join(', ')} (samt Hilfsdateien, die nur sie benutzen). Ändere nur diese; andere Agenten arbeiten gleichzeitig an den übrigen. Dein Zeitraum: ${args.gruppen[k].zeit || 'ganzes Video'}.
${ZONEN}
${args.hinweise || ''}
${args.gruppen[k].auftrag ? 'DEIN AUFTRAG ZUSÄTZLICH ZU DEN BEFUNDEN: ' + args.gruppen[k].auftrag : ''}
Prüffilm vor den Änderungen: ${args.film} (Bildnummer / 50 = Sekunde). Befunde (teils doppelt; erst selbst nachsehen, dann beheben; ist einer falsch oder macht die Lösung Neues kaputt, begründet weglassen; „muss“ zuerst):
${JSON.stringify(alle.filter(b => b.gruppe === k), null, 1)}
Nach jeder Änderung mit node film.mjs … nachsehen, am Ende deinen Zeitraum samt Übergängen alle 0,1 s als Bogen und zwei Einzelbilder mit 96 Teilbildern. Zeitverschiebungen auch in ereignisse eintragen. Testbilder nach ${SC}/fix_${k}/. Nichts committen, nichts installieren, keine fremden Prozesse beenden, nur ein Browser gleichzeitig. Zügig arbeiten. Ergebnis: Liste je Befund (behoben / weggelassen mit Grund), Pfad des Bogens.`, {label: `fix ${k} ${args.kurz}`, phase: 'Beheben'}).then(r => ({k, r}))))
return {gesamt: R.filter(Boolean).map(r => r.gesamt), befunde: alle, fixes: F.filter(Boolean)}
