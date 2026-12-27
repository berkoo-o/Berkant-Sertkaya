// Vorläufiger Zeitplan (nur Bewegungstest, bis Toms Stimme aufgenommen ist)
export const L = 65.4545, FPS = 50, N = Math.round(L * FPS);
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, s5 = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10);};
