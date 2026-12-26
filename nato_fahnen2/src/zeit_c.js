// Zeiten von Teil C (43,2 bis 63,27 s): alle sichtbaren Bewegungen mit sprechenden Namen, der Ton liest sie. Nur Zahlen und Listen, kein three, kein Browser. Gehört dem Szenenbauer von Teil C
// Zahl = Schlag oder Beginn, [a, b] = Dauer, Listen = Reihen
const L = 29 * 240 / 110, BILD = L / 3164, schnitt = t => (Math.floor(t / BILD) + 0.5) * BILD;      // Schnitte liegen immer zwischen zwei Bildern
const HAENDE = Array.from({length: 30}, (_, i) => +(46.62 + 1.46 * Math.pow(i / 29, 0.90)).toFixed(3));      // 30 Hände reihum, leicht schneller werdend, die dreißigste kurz vor 48,1
export const T = {
  // 15 Hinaus
  brief_fliegt_zum_posten: [43.60, 44.28], posten_greift_brief: 44.28, balken_schwingt_auf: [44.26, 44.86], panzer_faehrt_hinaus: [43.35, 45.53], rohr_ueber_der_linse: 44.95, panzer_wischt_vorbei: [45.10, 45.90], wischer_panzer: schnitt(45.53),
  // 16 Zurück
  balken_faellt: [45.72, 46.14], balken_schlaegt_auf: 46.14, panzer_bremst_vor_balken: [45.60, 46.62], panzer_nickt_davor: 46.62, haende_heben: HAENDE, lampen_gruen: HAENDE.map(t => +(t + 0.10).toFixed(3)), warten_auf_letzten: [48.18, 48.72], letzte_hand: 48.76, letzte_lampe: 48.84, balken_geht_auf: [48.92, 49.50], panzer_rollt_an: 49.05,
  // Aufstieg durch die Wolken
  aufstieg: [49.10, 49.88], wolke_verschluckt: [49.58, 50.20], schnitt_himmel: schnitt(49.88),
  // 17 Dafür
  jet_aus_der_wolke: 50.12, rolle_ganz: [50.85, 51.80], freie_kurve: [51.80, 53.35], wolke_vor_dagegen: [53.10, 53.80], schnitt_dagegen: schnitt(53.42),
  // 18 Dagegen
  jets_aus_der_wolke: 53.66, begleiter_drehen_ab: [54.22, 54.98, 55.72],
  // 19 Wahl
  formation_zieht_vorbei: [56.60, 57.38], worte_erscheinen: [57.38, 58.20], neigt_sich_links: [57.40, 57.92], neigt_sich_rechts: [58.20, 58.74], richtet_sich_auf: [59.05, 59.55],
  // 20 Rücklauf
  ruecklauf_beginnt: 60.26, jet_zurueck_in_die_luecke: [60.30, 60.86], sturz_durch_wolken: [60.80, 61.52], schnitt_platz: schnitt(61.14), brief_fliegt_zurueck: [61.35, 61.86], brief_in_der_hand: 61.86, jets_fliegen_rueckwaerts: [61.95, 62.55], normales_tempo: 62.60
};
