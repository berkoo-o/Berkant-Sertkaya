# Fallrohr: gemeinsames Verbindungsstück aller Szenen. Der Schnitt liegt immer tief im Rohr; Ringe, Licht, Tempo und Brennweite sind auf beiden Seiten gleich,
# dadurch ist er unsichtbar. Bild oben ist immer +Y, die Kamera schaut im Rohr senkrecht nach unten.
from krlib import *
RR, RAB, VF, LIN, BL = .52, .80, 8.0, 30., 5.6     # Rohrradius, Ringabstand, Tempo am Schnitt (m/s), Brennweite, Blende am Schnitt
TIEF, REST = 4.4, 4.8                              # Kamera am Schnitt: so tief unter dem Boden (Szene davor), so hoch über der Decke (Szene danach)
def blick(cam, pos, wink, gier=0., roll=0.):
    """Kamera schaut in die Richtung Gier (0 = +Y, links positiv) und Neigung (0 = waagerecht, 90 = senkrecht nach oben, -90 = nach unten); ohne Sprung am Zenit"""
    a, g = math.radians(wink), math.radians(gier); f = Vector((-math.sin(g) * math.cos(a), math.cos(g) * math.cos(a), math.sin(a))); u = Vector((math.sin(g) * math.sin(a), -math.cos(g) * math.sin(a), math.cos(a))); r = f.cross(u); m = Matrix((r, u, -f)).transposed(); q = m.to_quaternion() @ Euler((0, 0, roll)).to_quaternion()
    if cam.rotation_mode == 'QUATERNION' and q.dot(cam.rotation_quaternion) < 0: q.negate()
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q; cam.location = pos
def kurve(keys, t):
    """weiche Zahlenkurve durch [(t, wert), …]"""
    return spline([(a, (b, 0, 0)) for a, b in keys], t).x
def hermite(t, t0, z0, v0, t1, z1, v1):
    h = t1 - t0; u = cl((t - t0) / h); return z0 * (2*u**3 - 3*u**2 + 1) + v0 * h * (u**3 - 2*u**2 + u) + z1 * (-2*u**3 + 3*u**2) + v1 * h * (u**3 - u**2)
def _rohrmat():
    m = bpy.data.materials.get('rohrbeton')
    if m: return m
    m = mat('rohrbeton', '#8d877d', .82, bump=.35, bscale=16, noise=.22, nscale=2.2); return m
def rohr(x, y, zu, zo, zcut, hals=None):
    """Betonringe von zu (unten) bis zo (oben); Fugen liegen fest zur Schnitthöhe zcut. hals = (Halsradius, Höhe): oben verjüngt wie ein Schachtkonus"""
    m = _rohrmat(); fu = M('rohrfuge', '#2a2723', .95); st = M('steigeisen', '#8a8177', .42, metal=1., noise=.2, nscale=9); k0 = math.floor((zu - zcut) / RAB) - 1; z = zcut + k0 * RAB; zr = zo - (hals[1] if hals else 0); O = []
    while z < zr:
        a, b = max(z + .012, zu), min(z + RAB - .012, zr)
        if b > a + .02: o = lathe('ring', [(RR + .015, a), (RR, a + .018), (RR, b - .018), (RR + .015, b)], [m], 96); o.location = (x, y, 0); O.append(o)
        if zu < z < zr: f = lathe('fuge', [(RR + .016, z - .014), (RR + .016, z + .014)], [fu], 96); f.location = (x, y, 0); O.append(f)
        for d in (.20, .60):
            zz = z + d
            if zu + .1 < zz < zr - .1:       # Steigeisen: Bügel an der Wand gegenüber (+Y)
                bx = box('eisen', (.30, .022, .022), (x, y + RR - .115, zz), st, .010, 3); O.append(bx); O += [box('eisen', (.022, .12, .022), (x + q * .139, y + RR - .055, zz), st, .010, 3) for q in (-1, 1)]
        z += RAB
    if hals: hr, hh = hals; o = lathe('konus', [(RR, zr), (RR - .01, zr + .04), (hr, zo - .16), (hr, zo)], [m], 96); o.location = (x, y, 0); O.append(o)
    ka = M('rohrkabel', '#15171a', .5); O += [cyl('kabel', .016, zr - zu, (x + dx, y - RR + .03, (zu + zr) / 2), ka, verts=12) for dx in (-.05, .0, .05)]; return O
def stanzen(o, x, y, z=0., r=.50, dicke=.3):
    """rundes Loch in einen Boden oder eine Decke (Fläche oder Platte) schneiden; Flächen bekommen vorher Dicke nach unten"""
    if dicke and not any(q.type == 'SOLIDIFY' for q in o.modifiers) and min(o.dimensions) < 1e-4: o.modifiers.new('s', 'SOLIDIFY').thickness = dicke
    c = cyl('stanze', r, 3.0 if not dicke else dicke * 3, (x, y, z), o.data.materials[0], verts=96); c.hide_render = True; b = o.modifiers.new('b', 'BOOLEAN'); b.object = c; b.solver = 'EXACT'; b.operation = 'DIFFERENCE'; return c
def kopflampe(cam, s):
    """kleine Lampe an der Kamera; an(k) stellt die Helligkeit so, dass sie bei jeder Belichtung gleich hell wirkt"""
    l = bpy.data.lights.new('kopflampe', 'POINT'); l.color = (1., .92, .80); l.shadow_soft_size = .10; o = link(bpy.data.objects.new('kopflampe', l)); o.parent = cam; o.location = (.0, .10, .10)
    def an(k): l.energy = 26. * k / 2 ** s.view_settings.exposure
    return l, an
class Abstieg:
    """Ausgang nach unten: runde Luke im Boden (Mitte x, y, Höhe zf). Taucht von td (Höhe h0 über dem Boden, Tempo v0) bis zum Schnitt tc ein."""
    def __init__(self, x, y, zf, td, tc, h0=.9, v0=0., hals=.42):
        self.x, self.y, self.zf, self.td, self.tc, self.h0, self.v0 = x, y, zf, td, tc, h0, v0; zc = zf - TIEF; self.zc = zc; rohr(x, y, zc - REST, zf - .001, zc, (hals, .62)); g = bpy.data.materials.get('guss') or mat('guss', '#4b4642', .40, metal=.85, noise=.16, nscale=7, bump=.16, bscale=70); cyl('zu', RR + .02, .08, (x, y, zc - REST - .04), g, verts=64)
    def z(self, t):
        if t >= self.tc: return self.zc - VF * (t - self.tc)
        return hermite(t, self.td, self.zf + self.h0, -self.v0, self.tc, self.zc, -VF)
    def lampe(self, t): return ss(self.zf + .1, self.zf - 1.4, self.z(t)) if t > self.td else 0.
class Ankunft:
    """Eingang aus der Decke (Unterkante zd bei x, y): am Schnitt t0 fällt die Kamera im Rohr, der Deckel unten schiebt sich zur Seite, dann bremst sie auf Höhe h1 ab."""
    def __init__(self, x, y, zd, t0, h1, brems=None):
        self.x, self.y, self.zd, self.t0, self.h1 = x, y, zd, t0, h1; self.zc = zd + REST; rohr(x, y, zd, self.zc + 5, self.zc); cyl('oben', RR + .3, .1, (x, y, self.zc + 5), M('schwarz', '#000000', 1.), verts=48); self.ta = t0 + REST / VF; self.te = self.ta + (brems or 2.15 * (zd - h1) / VF)
        g = bpy.data.materials.get('guss') or mat('guss', '#4b4642', .40, metal=.85, noise=.16, nscale=7, bump=.16, bscale=70); self.d = cyl('zu', RR + .02, .08, (x, y, zd - .04 + .0), g, verts=64)
    def z(self, t): return self.zc - VF * (t - self.t0) if t <= self.ta else hermite(t, self.ta, self.zd, -VF, self.te, self.h1, 0.)
    def deckel(self, t): w = s5(self.t0 + .02, self.t0 + .42, t); self.d.location = (self.x + 1.25 * w, self.y, self.zd + .045)
    def lampe(self, t): return 1 - ss(self.ta - .22, self.ta + .05, t)
def raumdecke_schlitz(an): """Der Deckel gleitet oberhalb der Decke (z = zd … zd + 0,09) nach +X weg; dort darf nichts stehen, was man von unten sieht."""
