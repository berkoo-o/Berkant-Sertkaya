# kleinste mögliche Stil-Datei (Muster für s1, s2, s3)
from rb import *
import zeiten as Z
def build(w, h, spp):
    reset(w, h, spp, 25); world(None, .12, color='#5a6680'); cam = camera(43.5); G = []
    PX, PZ = 1.14, 1.39                                   # Rastermaß der Fächer
    for i in range(12): m = laden(i + 1); m.wurzel.location = ((i % 3 - 1) * PX, 0, (3 - i // 3) * PZ); G.append(m)
    for x in range(4): box('steg', (PX - W, .06, 4 * PZ), ((x - 1.5) * PX, -.031, 2 * PZ - .07), M('steg', '#2a2d33', .5))
    for z in range(5): box('riegel', (3 * PX + .14, .06, PZ - H), (0, -.032, z * PZ - .07), M('steg', '#2a2d33', .5))
    bpy.context.view_layer.update(); april = G[3]
    def pose(t):
        for m in G: m.licht(Z.hell(m.nr, t)); m.pose(t - Z.APRIL0 if m.nr == 4 else t - 3. * m.nr)
        q = s5(0, 2.4, t); p0 = Vector((0, lerp(-5.2, -8.2, q), lerp(3.3, 2.7, q))); z0 = Vector((0, 0, 2.7)); k = s5(*Z.FLUG, t)
        if k > 0: p, z, u, l = kam_welt(april, 'nah', t - Z.APRIL0); p0 = p0.lerp(p, k); z0 = z0.lerp(z, k)
        blick(cam, p0, z0, linse=43.5)
    pose(0); return sammeln(pose, G, [cam])
