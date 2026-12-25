import bpy, numpy as np, colorsys
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
import kzlib as K
def maske(p, N=1600, rand=0):
    """Alphakanal, auf den Inhalt beschnitten, laengere Seite = N. Rueckgabe: Feld 0..1 (Zeile 0 oben)"""
    im = Image.open(p).convert('RGBA'); a = im.getchannel('A'); 
    if np.asarray(a).min() > 250: a = Image.fromarray(255 - np.asarray(im.convert('L')))
    a = a.crop(a.point(lambda v: 255 if v > 20 else 0).getbbox()); f = N / max(a.size); a = a.resize((max(1, round(a.width*f)), max(1, round(a.height*f))), Image.LANCZOS)
    return np.asarray(a, np.float32) / 255
def lum(h): c = K.srgb(h); return .2126*c[0] + .7152*c[1] + .0722*c[2]
def stoff(h):
    """Stoffe sind nie ganz schwarz oder weiss"""
    c = np.array(K.srgb(h)[:3]); return tuple(np.clip(c*.80 + .0085, 0, .80)) + (1,)
def garnf(h): c = np.array(K.srgb(h)[:3]); return tuple(np.clip(c*.90 + .010, 0, .86)) + (1,)
def bild(arr, name, cs='Non-Color'):
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True); im.colorspace_settings.name = cs
    a = np.ones((h, w, 4), np.float32); a[..., :3] = arr[..., None] if arr.ndim == 2 else arr; im.pixels.foreach_set(a[::-1].ravel()); im.update(); return im
def szene(g, spp, thr=.03):
    s = K.reset(g, g, spp); s.cycles.adaptive_threshold = thr; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 2; s.render.use_persistent_data = False
    s.view_settings.look = 'AgX - Medium High Contrast'; s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.3; return s
def tone(aus): 
    s = bpy.context.scene; s.render.filepath = aus; bpy.ops.render.render(write_still=True)
class N:
    """Kurzschreibweise fuer Knoten"""
    def __init__(s, nt): s.nt = nt
    def __call__(s, typ, inp={}, **kw):
        n = s.nt.nodes.new('ShaderNode' + typ)
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in inp.items():
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n
    def m(s, op, a, b=0., c=0.): return s('Math', {0: a, 1: b, 2: c}, operation=op).outputs[0]
    def mix(s, f, a, b): return s('Mix', {0: f, 6: a, 7: b}, data_type='RGBA').outputs[2]
    def tex(s, im, uv, inter='Cubic', ext='EXTEND'): n = s('TexImage', {0: uv}, interpolation=inter, extension=ext); n.image = im; return n.outputs[0]
