"""Stil 3, so geht es weiter: Das Ortsschild steht übergroß auf der Nachtkarte in Österreich, der Böller ist gerade davor gelandet."""
import SC2
from SC2 import *
from st_ort import OrtsschildAT
W0, W1_ = 14.3, 47.75                       # Standort auf der Karte (Länge, Breite)
def build(w, h, spp):
    po = SC2.build(w, h, spp); cam = po.cam; O = Vector(ort(W0, W1_, .3)); auf = (O - Vector((0, 0, -RE))).normalized()
    # örtliches Achsenkreuz: hoch = weg vom Erdmittelpunkt, vorn = Blick von Süden nach Norden
    nord = Vector(ort(W0, W1_ + .5)) - Vector(ort(W0, W1_)); nord = (nord - auf * nord.dot(auf)).normalized(); ost = nord.cross(auf).normalized(); M = Matrix((ost, nord, auf)).transposed()
    def an(x, y, z): return O + ost * x + nord * y + auf * z
    st = OrtsschildAT(gross=1.); g = 13. / st.masse[2]; st.wurzel.rotation_mode = 'QUATERNION'; st.wurzel.location = O; st.wurzel.rotation_quaternion = M.to_quaternion(); st.wurzel.scale = (g,) * 3
    ko = bpy.data.collections.new('nur_station')
    wu, sn, ku, ri = po.mov[1], po.mov[2], po.mov[4], po.mov[5]; rig = empty('rig'); rig.rotation_mode = 'QUATERNION'
    for q in (wu, sn, ku): q.parent = rig
    ri.hide_render = True; R_ = M @ Matrix.Rotation(-GI, 3, 'Z'); fuss = O_ + RE_ * R0; rig.rotation_quaternion = R_.to_quaternion(); rig.location = an(5.9, -4.2, 0) - R_ @ fuss
    for q in bpy.data.objects:
        if q.name.split('.')[0] in ('fl_nl', 'fl_de') or q.name.startswith(('fl_nl', 'fl_de', 'mast', 'fahne')): q.hide_render = True
    for q in st.wurzel.children_recursive + wu.children_recursive + sn.children_recursive:
        if q.type == 'MESH' and q.name not in ko.objects: ko.objects.link(q)
    for nme, p, gr, en, col in (('sv', (-10, -34, 22), 16, 15000, (1., .95, .88)), ('sl', (-26, -6, 15), 10, 9000, (.46, .66, 1.)), ('sr', (24, 10, 17), 9, 12000, (1., .72, .42))):
        l = bpy.data.lights.new(nme, 'AREA'); l.size = gr; l.energy = en; l.color = col; o = link(bpy.data.objects.new(nme, l)); o.location = an(*p); o.rotation_euler = (an(0, 0, 6) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.light_linking.receiver_collection = ko
    def pose(t):
        po(-.25); st.setze(**st.probe(t)); look(cam, an(.2, -32, 13.5), an(1.6, 0, 5.6)); 
    pose.netz = lambda t: po.netz(3.0 + .4 * t); pose.mov, pose.vals, pose.cam = [], [], cam; return pose
