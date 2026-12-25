// Textebene (Fassung Schwarzes Studio): Die Zahlen stehen hier schon als Metallziffern im Bild, deshalb eigene Titel ohne Zahl. Untertitel und Quellen aus ../../neuwahl/src/ov.js.
import {textebene} from '../../schrift/schrift.js'; import {FOLGEN, WORTE} from '../../neuwahl/src/zeit.js'; import {SUB, QUELLEN} from '../../neuwahl/src/ov.js';
export const TITEL = [
  ["t", -1, 3.95, "Wenn heute<br>Wahl wäre"],
  ["t", 4.1, 5.6, "Minus 83 Sitze<small>Union und SPD zusammen</small>"],
  ["t", 5.9, 9.9, "Keine Vorhersage<small>Schnitt aus 8 Umfragen</small>"],
  ["t", 12.2, 17.75, "AfD: 49 Sitze mehr<small>als bei der Wahl 2025</small>"],
  ["t", 18.1, 20.25, "Grüne +26,<br>Linke +8<small>Sitze mehr als 2025</small>"],
  ["t", 20.7, 24.25, "Unter 5 Prozent<small>FDP 3,4 % · BSW 3,1 %</small>"],
  ["t", 25.05, 27.0, "Wer regiert?"],
  ["t", 28.45, 30.5, "Mehrheit<small>mehr als die Hälfte von 630</small>"],
  ["t", 30.75, 33.4, "Welches Duo<br>reicht?"],
  ["t", 33.6, 35.9, "AfD und Union:<br>347 Sitze"],
  ["t", 36.55, 41.5, "Zwei Absagen<small>an die AfD und an die Linke</small>"],
  ["t", 42.0, 44.6, "Was bleibt übrig?"],
  ["t", 45.75, 47.2, "Zu dritt<br>reicht es"],
  ["t", 47.5, 49.35, "Nur eine<br>Momentaufnahme"],
  ["t", 49.6, 51.85, "Nächste Wahl:<br>Anfang 2029"],
  ["t", 52.4, 55.6, "So ginge es<br>früher"],
  ["t", 55.85, 58.45, "Neuwahl binnen<br>60 Tagen"],
  ["t", 59.25, 61.45, "Deine Meinung?<small>Schreib sie in die Kommentare</small>"],
  ["t", 61.7, 99, "Wenn heute<br>Wahl wäre"]];
export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN, WORTE});
