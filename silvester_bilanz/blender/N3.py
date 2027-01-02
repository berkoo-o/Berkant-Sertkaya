"""Stil 3 „Röntgenbild“: dunkler Untersuchungsraum, Leuchtkasten an der Wand, davor eine Figur im Kittel."""
from sa_teile import *
from figuren import mensch
from PIL import Image as PI
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .1; world(color='#05080c', strength=1.); cam = camera(50, 2.8)
    # Wand: glatter Putz in dunklem Blaugrün, unten Kachelsockel
    wa = mat('wand', '#3b545c', .62, noise=.08, nscale=5, bump=.15, bscale=160); box('wand', (6, .1, 4), (0, .05, 2), wa); bo = mat('boden', '#1a2226', .22, coat=.4, noise=.1, nscale=4); box('boden', (6, 6, .1), (0, -3, -.05), bo)
    # Leuchtkasten: Gehäuse, Diffusor, Klemmleiste, zwei Aufnahmen
    Z = 1.50; BW, BH = 1.06, 1.42; al = brushed('alu', '#a9b0b6', .30, axis=0); dk = mat('dkl', '#15191c', .45)
    for q, (sx, sz, x, z) in enumerate([(BW + .08, .04, 0, Z + BH / 2 + .02), (BW + .08, .10, 0, Z - BH / 2 - .05), (.04, BH, -BW / 2 - .02, Z), (.04, BH, BW / 2 + .02, Z)]): box(f'rahmen{q}', (sx, .11, sz), (x, -.055, z), al, .006)
    box('leiste', (BW, .018, .045), (0, -.085, Z + BH / 2 - .012), al, .004)
    for i in range(3): cyl(f'knopf{i}', .010, .012, (BW / 2 - .06 - .045 * i, -.115, Z - BH / 2 - .05), dk if i else mat('gruen', '#47d07a', .4, emit=3.), (math.pi / 2, 0, 0), 32, .002)
    m = bpy.data.materials.new('kasten'); nt, b = nodes(m); N, L = nt.nodes, nt.links; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = .22; b.inputs['Specular IOR Level'].default_value = .25; A = np.asarray(PI.open(f'{D}/xr.png').convert('L'), np.float32) / 255
    # Bild des Kastens: helle Fläche, darauf der Film
    px = 1500; W_, H_ = round(BW * px), round(BH * px); B = np.ones((H_, W_, 3), np.float32) * np.array([.86, .95, 1.], np.float32) * .95; yy, xx = np.mgrid[0:H_, 0:W_]; rand = 1 - .30 * np.exp(-np.minimum.reduce([xx, W_ - xx, yy, H_ - yy]) / 70.); B *= rand[..., None]
    fh = round(H_ * .955); fw = round(fh * A.shape[1] / A.shape[0]); fw = min(fw, round(W_ * .97)); fh = round(fw * A.shape[0] / A.shape[1]); F = np.asarray(PI.fromarray((A * 255).astype(np.uint8)).resize((fw, fh), PI.LANCZOS), np.float32) / 255; x0 = (W_ - fw) // 2; y0 = round(.018 * H_); T = F[..., None] ** 1.05 * np.array([.80, .93, 1.], np.float32) + np.array([.006, .010, .016], np.float32); B[y0:y0 + fh, x0:x0 + fw] = T * B[y0:y0 + fh, x0:x0 + fw]
    t = N.new('ShaderNodeTexImage'); t.image = img_to_blender(B, 'kastenbild'); t.interpolation = 'Cubic'; L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.7
    uvflaeche('schirm', [(-BW / 2, -.062, Z - BH / 2), (BW / 2, -.062, Z - BH / 2), (BW / 2, -.062, Z + BH / 2), (-BW / 2, -.062, Z + BH / 2)], m)
    # Klammern
    for x in (-.30, .30): box('klammer', (.05, .012, .06), (x, -.100, Z + BH / 2 - .03), dk, .004)
    f = mensch('p3', 'steht2', (-.50, -1.10, -.02), math.radians(180 - 30)); f.data = f.data.copy(); f.data.materials.clear(); f.data.materials.append(mat('kittel', '#22343d', .85, sheen=.4))
    a = area('kante', (1.9, -.9, 2.5), (-.4, -1., 1.4), .5, 9, (.55, .78, 1.)); area('tuer', (-2.4, -3.2, 2.0), (0, 0, 1.2), .8, 10, (1., .74, .48)); area('decke', (0, -2.2, 3.4), (0, -.2, 1.), 1.6, 5, (.7, .86, 1.))
    def pose(t): look(cam, (.30 - .02 * t, -4.72 + .05 * t, 1.42), (.02, 0, 1.475), focus=(0, -.06, 1.5))
    pose.mov = [cam]; pose.vals = []; pose.cam = cam; return pose
