# Eine Miniatur ansehen: python zeig.py <modul> <ansicht> <breite> <strahlen> <ordner> <t> [<t> …]
# ansicht: fach (Blick von vorn auf das ganze Fach mit neutralem Rahmen), oder ein Name aus mini.kam (nah, innen, match …). mit :0.2 dahinter wird das Fachlicht auf 0,2 gestellt (z. B. fach:0)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from rb import *
mod, an, w, spp, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; Z = [float(x) for x in sys.argv[6:]]; an, k = (an.split(':') + ['1'])[:2]; os.makedirs(out, exist_ok=True); P = platz(); t0 = time.time()
s = reset(w, round(w * (16 / 9 if an != 'fach' else 1.32)), spp); s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.cycles.adaptive_threshold = .03
mini = laden(MODULE.index(mod) + 1); world(None, .10, color='#8a93a3'); mini.licht(float(k)); cam = camera(43.5)
if an == 'fach':
    r = M('rahmen', '#23262b', .6)
    for a in ((2.4, .06, .9, 0, -.45), (2.4, .06, .9, 0, H + .45), (.7, .06, H + 1.8, -.85, H / 2), (.7, .06, H + 1.8, .85, H / 2)): box('rahmen', (a[0], a[1], a[2]), (a[3], -.031, a[4]), r)
    cam.data.sensor_fit = 'VERTICAL'; cam.data.lens = 85
nf = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'); print('Aufbau', round(time.time() - t0, 1), 's', len(bpy.data.objects), 'Objekte', nf, 'Flächen', flush=True)
for t in Z:
    mini.pose(t); bpy.context.view_layer.update()
    if an == 'fach': blick(cam, (0, -3.35, H / 2 + .10), (0, 0, H / 2))
    else:
        ok, E = passt(mini, an, t)
        if not ok: print(f'!! Kamera {an} bei t={t}: Bildecken an der Öffnung außerhalb des Fachs {E}')
        p, z, u, l = kam_welt(mini, an, t); blick(cam, p, z, u, l)
    f = os.path.abspath(f'{out}/{mod}_{an}_{t:05.2f}.png'); print('Bild', f, round(render(f), 1), 's', flush=True)
