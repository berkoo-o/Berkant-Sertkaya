// Textebene beider Fassungen: nur die Daten; die Zahlen stehen schon im Bild (Anzeige bzw. Metallziffern), deshalb Titel ohne doppelte Zahl. Schrift, Lage, Umbruch und Bewegung kommen aus ../../schrift/ (Regeln: schrift/ANLEITUNG.md). 
import {textebene} from '../../schrift/schrift.js'; import {WORTE} from './zeit.js';
const STUDIO = document.body.classList.contains('bild-schwarz'), $ = i => document.getElementById(i);
// Folgen-Blase je Fassung zu eigenen Zeiten (nicht FOLGEN aus zeit.js): Hinter ihr steht nie ein Parteiblock, und Tom spricht gerade über keine Partei. Saal: leere Regierungsbank, Studio: dunkler Boden
export const FOLGEN = STUDIO ? [42.1, 44.4] : [25.35, 27.5];
export const SUB = [
  [-0.2, 1.69, "Wäre heute Bundestagswahl,"],
  [1.74, 5.16, "müssten Union und SPD|83 Stühle räumen."],
  [5.83, 8.51, "Das ist keine Vorhersage,|sondern ein Gedankenspiel"],
  [8.56, 9.94, "mit aktuellen Umfragen."],
  [10.48, 12.96, "Die meisten dieser Stühle|bekäme die AfD."],
  [13.16, 15.15, "Sie hätte dann rund 200 Sitze,"],
  [15.2, 17.77, "bei der letzten Wahl waren es 152."],
  [18.0, 20.15, "Auch Grüne und Linke|würden zulegen."],
  [20.64, 24.28, "FDP und BSW blieben|an der Fünf-Prozent-Hürde hängen."],
  [24.99, 26.96, "Aber wer könnte dann regieren?"],
  [27.54, 30.5, "Für eine Mehrheit|braucht man 316 Sitze."],
  [30.61, 34.21, "Zu zweit schaffen das im|Umfrageschnitt nur AfD und Union."],
  [34.69, 38.35, "Mit der AfD will im Bundestag|aber keine andere Partei koalieren."],
  [38.49, 41.45, "Und die CDU lehnt auch|ein Bündnis mit der Linken ab."],
  [41.77, 44.34, "Bleibt es dabei,|reicht es rechnerisch nur für"],
  [44.39, 46.66, "Union, SPD und Grüne zusammen."],
  [47.45, 49.27, "Umfragen können aber danebenliegen,"],
  [49.32, 51.84, "und regulär gewählt wird|erst in gut zwei Jahren."],
  [52.27, 53.46, "Früher geht es zum Beispiel,"],
  [53.51, 55.7, "wenn der Kanzler|die Vertrauensfrage verliert"],
  [55.75, 58.42, "und der Bundespräsident|den Bundestag auflöst."],
  [59.21, 61.24, "Welches Bündnis|könntest du dir vorstellen?"],
  [61.74, 99, "Überleg ruhig schon mal, denn"]];
export const QUELLEN = [
  [-1, "Schnitt aus 8 Umfragen, 03. bis 22.12.2026, eigene Rechnung"],
  [5.53, "wahlrecht.de, 8 Umfragen, 12.549 Befragte"],
  [10.18, "Eigene Rechnung nach Sainte-Laguë, 630 Sitze"],
  [20.34, "wahlrecht.de, § 4 Bundeswahlgesetz"],
  [27.23, "Art. 63 Grundgesetz, eigene Rechnung"],
  [34.39, "YouGov, Mai 2026 · CDU-Beschluss vom 08.12.2018"],
  [47.15, "Bundeswahlleiterin, Forschungsgruppe Wahlen"],
  [51.97, "Art. 68 und 39 Grundgesetz"],
  [58.91, "Schnitt aus 8 Umfragen, 03. bis 22.12.2026, eigene Rechnung"]];
export const TITEL = [
  ["t", -1, 3.95, "Wer verliert<br>83 Sitze?"],
  ["t", 4.1, 5.6, "Minus 83 Sitze<small>Union und SPD zusammen</small>"],
  ["t", 5.9, 9.9, "Keine Vorhersage<small>Schnitt aus 8 Umfragen</small>"],
  ["t", 12.2, 17.75, "AfD: 49 Sitze mehr<small>als bei der Wahl 2025</small>"],
  ["t", 18.1, 20.25, "Grüne und Linke<small>26 und 8 Sitze mehr als 2025</small>"],
  ["t", 20.7, 24.25, "Unter 5 Prozent<small>beide ohne Platz im Bundestag</small>"],
  ["t", 25.05, 27.0, "Wer regiert?"],
  ["t", 28.45, 30.5, "Mehrheit<small>mehr als die Hälfte von 630</small>"],
  ["t", 30.75, 33.4, "Welches Duo<br>reicht?"],
  ["t", 33.6, 35.9, "Nur dieses Duo<br>reicht"],
  ["t", 36.55, 38.4, "Absage an die AfD<small>von allen anderen Fraktionen</small>"],
  ["t", 38.6, 41.5, "Absage\u00a0an\u00a0die\u00a0Linke<small>von der CDU, Beschluss von 2018</small>"],
  ["t", 42.0, 44.6, "Was bleibt übrig?"],
  ["t", 45.75, 47.2, "Zu dritt<br>reicht es"],
  ["t", 47.5, 49.35, "Nur eine<br>Momentaufnahme"],
  ["t", 49.6, 51.85, "Nächste Wahl:<br>Anfang 2029"],
  ["t", 52.4, 55.6, "So ginge es<br>früher"],
  ["t", 55.85, 58.45, "Neuwahl binnen<br>60 Tagen"],
  ["t", 59.25, 61.45, "Deine Meinung?<small>Schreib sie in die Kommentare</small>"],
  ["t", 61.7, 99, "Wer verliert<br>83 Sitze?"]];
export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN, WORTE});
for (const e of $('tx').children) if (e.textContent.startsWith('Absage')) e.style.setProperty('--g', '99px');   // beide Absagen einzeilig und genau gleich groß
// Saal: kürzerer Verlauf als in schrift.css, damit Sitze und Anzeige zwischen Titel und Untertitel (y 690 bis 1140) ungefiltert hell bleiben. Oben neutral (Himmel, Beton), unten warm (Stein, Holz), sonst wirkt der Boden grau; Kontrast im Mittel über 5 : 1
if (!STUDIO) {document.body.style.setProperty('--ton', 'rgb(110 116 128)');
  const S = [1, .991, .942, .837, .683, .5, .317, .163, .058, .009, 0], zug = (nach, a, b, st, f) => `linear-gradient(to ${nach}, ${S.map((k, i) => `color-mix(in srgb, ${f} calc(${(st * k).toFixed(4)} * var(--k)), transparent) ${a + (b - a) * i / 10}px`).join(', ')})`;
  $('shade').style.background = `${zug('bottom', 430, 690, .85, 'var(--f)')} top/100% 690px no-repeat, ${zug('top', 490, 780, .86, document.body.classList.contains('ebene') ? 'var(--f)' : 'rgb(122 115 106)')} bottom/100% 780px no-repeat`;}
