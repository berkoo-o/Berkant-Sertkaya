# Motive fürs Thumbnail (Galerie A), freigestellt: thumb.py <nudeln|milch> <px> <spp> <ausgabe.png>
import sys; from stationen import *
art, px, spp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; s = reset(px, px, spp); world('apartment', .42, 1.2)
area('l1', (-5, -6, 7), (0, 0, 1.6), 4, 430, (1., .96, .90)); area('l2', (6, -3, 5), (0, 0, 1.6), 3, 170, (.88, .94, 1.)); area('l3', (0, -8, 2), (0, 0, 1.6), 5, 70)
if art == 'nudeln':
    P = nudelpack2(); P.location = (-.62, 0, 0); P.rotation_euler = (0, 0, .20); E = glassym('e', 2.35); E.location = (1.02, -.95, 1.00); E.rotation_euler = (-.06, 0, -.16); r = np.random.RandomState(6)
    for x, y, q in ((-1.72, -.95, .4), (-1.10, -1.30, 1.35), (-.35, -1.05, 2.3), (1.95, -.75, .8)): o = link(bpy.data.objects.new('p', bpy.data.meshes[f'pn{r.randint(3)}'])); o.location = (x, y, .08); o.rotation_euler = (math.pi / 2, 0, q)
else:
    M = milchkarton(); M.location = (-.75, .1, 0); M.rotation_euler = (0, 0, .24); m2 = milchkarton(True); m2.location = (.98, .55, 0); m2.rotation_euler = (0, 0, -.22); E = glassym('oval', 1.62, extr=.15); E.location = (.16, -1.05, .92); E.rotation_euler = (-.05, 0, .04)
lack = mat('lack', '#d3101c', .34, coat=.3); [o.data.materials.__setitem__(i, lack) for o in E.children if o.name.startswith('teil') and o.data.materials[0].name != 'ovalrot' for i in range(2)]      # Glas wäre freigestellt nur blass
cam = camera(94, .0); cam.data.dof.use_dof = False; look(cam, (.9, -13.2, 3.6), (.08, 0, 1.70 if art == 'nudeln' else 1.75)); s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.use_motion_blur = False
c = s.cycles; c.denoising_use_gpu = False; bpy.context.view_layer.update(); print(round(render(out), 1), 's')
