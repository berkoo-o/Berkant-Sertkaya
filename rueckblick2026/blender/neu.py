# Gemeinsames für die neuen Einstiegs-Stile (n1_erde, n2_druck, n3_see). Der Zeitplan ist derselbe wie im fertigen Video (filmplan.py), die Monatsszenen bleiben, wie sie sind.
# Teststrecken: A = 0 … 6,55 s (Einstieg, taucht am Ende in die Januar-Szene), B = 15,85 … 17,00 s (Wechsel Berlin → Februar)
import os; from rb import *
import filmplan as P
A0, A1, B0, B1 = 0., 6.55, 15.85, 17.0
SZ = '/tmp/claude-0/s/292135342584/scratchpad/kal/szene/'                                   # textfreie Bilder der Szenen, 608 × 1080
BILD = {'januar': 'i_m01_januar/t06.55.png', 'berlin': 'i_m01b_berlin/t15.85.png', 'februar': 'i_m02_februar/t17.00.png', 'zapf': 'i_m02b_zapfsaeule/t21.85.png', 'maerz': 'i_m03_maerz/t25.00.png', 'april': 'i_m04_april/t30.00.png',
        'mai': 'i_m05_mai/t36.50.png', 'juni': 'i_m06_juni/t41.00.png', 'juli': 'i_m07_juli/t44.50.png', 'kerzen': 'i_m07b_kerzen/t48.80.png', 'august': 'i_m08_august/t53.00.png', 'september': 'i_m09_september/t61.00.png',
        'oktober': 'i_m10_oktober/t69.00.png', 'laden': 'i_m10b_laden/t74.25.png', 'november': 'i_m11_november/t76.80.png', 'dezember': 'i_m12_dezember/t80.00.png'}
ZWOELF = ['januar', 'februar', 'maerz', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'dezember']
def pfad(k): return SZ + BILD[k]
_L = None
def _kurve():
    """Umkehrung der Bildkurve (AgX, Medium High Contrast) für Grautöne: Tabelle Bildwert → szenenlineare Helligkeit"""
    global _L
    if _L is None:
        x = np.logspace(-4.5, 1.6, 512); n = len(x); im = bpy.data.images.new('nk', n, 1, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.stack([x, x, x, np.ones(n)], 1).astype(np.float32).ravel()); im.update()
        S = bpy.data.scenes.new('nk'); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_depth = '16'; p = f'/tmp/claude-0/s/292135342584/scratchpad/kal/nk_{os.getpid()}.png'; im.save_render(p, scene=S)
        q = bpy.data.images.load(p); q.colorspace_settings.name = 'Non-Color'; b = np.zeros(n * q.channels, np.float32); q.pixels.foreach_get(b); _L = (b.reshape(n, -1)[:, 0].astype(float), x); os.remove(p)
    return _L
def lin(rgb):
    """sRGB-Bild (0 … 1) → szenenlineare Werte, die nach der Bildkurve wieder fast genau so aussehen (Helligkeit genau, Farbe über das Verhältnis, leicht kräftiger)"""
    y, x = _kurve(); o = np.argsort(y); y, x = y[o], x[o]; m = rgb.max(-1, keepdims=True); L = np.interp(m, y, x); s = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4); k = s / np.maximum(s.max(-1, keepdims=True), 1e-6); return L * k ** 1.12
def bildtextur(k, name=None):
    """Szenenbild k (Schlüssel aus BILD oder Dateipfad) als lineare Blender-Textur; mit Emission der Stärke 1 sieht es im fertigen Bild wie das Original aus"""
    n = name or 'n_' + os.path.basename(k); 
    if n in bpy.data.images: return bpy.data.images[n]
    q = bpy.data.images.load(pfad(k) if k in BILD else k, check_existing=False); q.colorspace_settings.name = 'Non-Color'; w, h = q.size; b = np.zeros(w * h * q.channels, np.float32); q.pixels.foreach_get(b); b = b.reshape(h, w, -1)[..., :3].astype(float); bpy.data.images.remove(q)
    im = bpy.data.images.new(n, w, h, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.concatenate([lin(b), np.ones((h, w, 1))], 2).astype(np.float32).ravel()); im.update(); return im
def abstand(hoehe, linse=43.5):
    """Abstand, aus dem eine Tafel der Höhe `hoehe` (9:16) mit senkrechtem Sensor 36 mm genau das ganze Bild füllt"""
    return hoehe / (36. / linse)
