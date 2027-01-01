// Zeiten von Teil B (22,4 bis 43,2 s): alle sichtbaren Bewegungen mit sprechenden Namen, der Ton liest sie. Nur Zahlen und Listen, kein three, kein Browser. Gehört dem Szenenbauer von Teil B
// Zahl = Schlag oder Beginn, [a, b] = Dauer, Listen = Reihen
const L = 29 * 240 / 110, BILD = L / 3164, schnitt = t => (Math.floor(t / BILD) + 0.5) * BILD, achtel = k => +(k * L / 232).toFixed(4);      // Schnitte liegen immer zwischen zwei Bildern, Achtelnoten bei 110 Schlägen
export const T = {
  // 8 EU-Beistand
  flagge_wird_gebracht: [21.75, 23.25], euReiheTrittVor: [22.86, 23.02, 23.18, 23.34, 23.50, 23.66], euReiheDauer: 1.05, band_laeuft_durch: [23.95, 24.80], band_hakt_ein: 24.80,
  // 9 ohne die USA
  heli_rotor: [24.40, 27.00], usa_kehrtwende: [24.30, 25.40], usa_geht: [24.40, 25.72], usa_steigt_ein: [25.42, 25.72], heli_tuer_zu: [25.70, 25.92], rotorwind_trifft_flaggen: 25.40, heli_hebt_ab: 26.05, heli_ueber_uns: 26.86, wischer_himmel: schnitt(26.95),
  // 10 Stützpunkte
  heli_kommt_von_hinten: 27.40, transporter_rollt_heran: [27.00, 28.95], transporter_bremst: [28.95, 30.02], transporter_nickt: 30.02,
  // 11 nicht automatisch weg
  kloetze_rutschen: [29.98, 30.42], kloetze_sitzen: 30.42, triebwerke_laufen_aus: [30.0, 32.4], unter_der_tragflaeche: [30.65, 31.35], aufstieg_hinter_dem_heck: [31.35, 32.10],
  // 12 zwei Jahre
  lichter_laufen: [31.55, 33.42], nato_stoppt: 32.50, stuetzpunkte_am_ziel: 33.42,
  // 13 zehn Euro
  muenze_steigt: [34.36, 35.32], wischer_muenze: schnitt(34.985), muenzeSchlag: Array.from({length: 10}, (_, i) => achtel(132 + i)), letzte_muenze_taumelt: [38.4545, 39.45], panzer_lichter_in_der_ferne: 38.6,
  // 14 Bundeswehr
  muenzenHuepfen: [39.95, 40.17, 40.36, 40.54, 40.72, 40.90, 41.10, 41.34, 41.55, 41.75], muenzenHuepfenKraft: [0.25, 0.45, 0.7, 0.8, 1, 1, 1, 0.9, 0.7, 0.5], panzer_rollt_heran: [38.6, 41.42], panzer_bremst_am_stapel: [40.05, 41.42], panzer_steht_am_stapel: 41.42,
  muenzen_stuerzen: [41.16, 42.36], erste_welle_schlaegt_auf: 41.20, letzte_muenzen_rollen: [42.36, 42.95]
};
