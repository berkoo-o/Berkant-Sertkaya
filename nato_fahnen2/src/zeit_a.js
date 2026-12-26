// Zeiten von Teil A (0 bis 22,4 s): alle sichtbaren Bewegungen mit sprechenden Namen, der Ton liest sie. Nur Zahlen und Listen, kein three, kein Browser. Gehört dem Szenenbauer von Teil A
const BILD = 29 * 240 / 110 / 3164, schnitt = t => (Math.floor(t / BILD) + 0.5) * BILD;      // Wechsel des Orts liegt immer zwischen zwei Bildern
export const T = {
  jetsAnflug: [-1.5, 0.45], jetsUeberKopf: 0.52, sogReisst: [0.25, 1.30], jetsSteigen: [1.0, 2.35], jetBrichtAus: [2.35, 3.10],      // vier Jets über Masten und Kamera; auf „austritt“ kippt der deutsche weg, die Lücke bleibt
  kameraReisstMit: [0.05, 1.10], kameraFaelltAufsBrief: [2.90, 3.60], schreibenLos: 3.84, briefFlug: [3.86, 6.28], briefVorbei: [4.50, 4.72, 4.86, 5.38, 5.46], briefGegriffen: 6.29, briefFuelltBildEins: [6.62, 7.12], wischBriefEins: schnitt(6.90),      // Hand lässt los, Verfolgung (briefVorbei = Masten und Figuren huschen vorbei), US-Hand greift zu, das Papier füllt das Bild
  reichstagFlug: [6.90, 9.80], fensterLichtWandert: [7.0, 9.3], saalLichtAus: [9.16, 9.45], briefFuelltBildZwei: [9.60, 10.14], wischBriefZwei: schnitt(9.92),      // am Bundestag vorbei
  postenVor: 0.62, postenDa: 0.04, sonneRast: [10.35, 13.45], ringlicht: [12.80, 13.62], ringwind: 12.75, gruss: [13.60, 13.80], fahrzeugLichtAn: 13.67,      // bei jedem Beitritt (G.jahre) tritt eine Figur an ihren Mast: von Jahr − postenVor bis Jahr + postenDa; dann läuft ein Licht einmal um den Ring, und alle grüßen
  kranHoch: [14.45, 15.20], panzerRollt: [12.70, 14.92], panzerSteht: 14.92, zifferblatt: [14.45, 14.95], turmDreht: [15.10, 16.62], turmRastet: 16.62, kameraFaellt: [16.90, 17.70],
  leineZuege: [17.55, 17.842, 18.133, 18.425, 18.717, 19.008], stoffGenommen: [18.75, 19.28], bandReisst: [18.80, 19.15], bandSchliesst: [19.05, 19.45],      // Einholen in sechs Zügen
  mastGluehtRot: 20.24, lichtwelle: [20.35, 21.72], fahrzeugeRichten: [20.66, 20.80, 21.02, 21.16, 21.36, 21.50, 20.84, 21.00], fahrzeugRichtDauer: 0.62,      // Reihenfolge wie FZ: ±5, ±9, ±13, dann die zwei Startfahrzeuge ±7
  jetsAlarmstart: [21.38, 22.60], alarmJetsNah: 21.55, kameraZiehtAuf: [20.95, 21.50], startbehaelterSteht: [21.46, 21.62], tuchVorLinse: [21.80, 22.04], wischFlagge: schnitt(21.91)
};
