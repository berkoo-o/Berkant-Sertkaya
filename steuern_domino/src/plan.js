// Stadtplan in Metern, z nach oben, x nach rechts, y nach hinten (Kamera steht vorn links). Läuft in Node und im Browser.
// Zelle eines Hauses: Vorderseite y = 0, Haus x −8,4 … 8,4 und y 0 … 10, Gehweg y −6 … 0, Fahrbahn y −12,5 … −6 (z −0,06), Boden z = 0
export const PLATZ = {theater: [0, 0], feuerwehr: [0, 32], krankenhaus: [0, 64], schule: [36, 64], polizei: [36, 32], rathaus: [36, 0]};
export const PLATTE = [-19.5, 55.5, -37, 104], QUER = [14.7, 21.3], GEHQUER = [13.2, 22.8], KASSE = [18, -25.5], PLATZKASSE = [7.5, 28.5, -33.5, -15], LOCH = [14.7, 21.3, 51.5, 58];
export const ROT = '#E01E2B', TUERKIS = '#17a69c';      // Rot = Steuern, Türkis = Beiträge und Gebühren; beide Farben kommen sonst nirgends vor
