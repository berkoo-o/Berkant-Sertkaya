# Stilbild: Totale und Nahaufnahme der neuen Karte (nur zum Ansehen)
from karte_hell import *; import karte_hell as KH
def licht():
    world(color='#e9eef2', strength=.62); r = Vector((-.62, -.40, .68)).normalized(); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 3.6; l.angle = math.radians(3.); l.color = (1., .945, .87); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = r.to_track_quat('Z', 'Y').to_euler()
def orb(z, d, az, el): az, el = math.radians(az), math.radians(el); return Vector(z) + d * Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
def build(w, h, spp):
    s = reset(w, h, spp); s.view_settings.view_transform = os.environ.get('VT', 'Khronos PBR Neutral'); s.view_settings.look = 'None'; licht(); KH.karte(float(os.environ.get('DETAIL', 1))); cam = camera(50, 1.8)
    def pose(t):
        z, d, az, el, l = (((-.62, .42, .1), 5.6, 0, 48, 50), ((-1.10, .15, .25), 2.3, -8, 28, 50), ((-.62, 1.2, .3), 1.9, 10, 27, 50), ((-1.4, -1.1, .2), 1.7, -6, 27, 50), ((-1., -.1, .2), 2.2, -25, 14, 35))[int(t)]; cam.data.lens = l; look(cam, orb(z, d, az, el), z)
        for k in GR: GR[k].location.z = 0
    pose.mov, pose.vals = list(GR.values()) + [cam], []; return pose
