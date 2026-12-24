"""Alle Stücke eines Hauses in wenige Netze gießen: Statt tausender Objekte bewegt sich ein einziges Netz, dessen Eckpunkte numpy in die Lage des Bildes bringt. Das Bild bleibt gleich, die Verwaltung je Bild fällt weg.
    g = Guss(H, eltern); g.stelle(X, f)  wie stk.stellen(H, X, f)"""
from umfeld import *
def _quelle(m):
    """hängt das Material an Objektkoordinaten oder Objektnummer? Dann müssen seine Stücke eigene Objekte bleiben"""
    if not m or not m.use_nodes: return False
    for l in m.node_tree.links:
        n = l.from_node
        if (n.type == 'TEX_COORD' and l.from_socket.name in ('Object', 'Generated')) or n.type == 'OBJECT_INFO': return True
    return False
class Guss:
    def __init__(s, H, eltern):
        bpy.context.view_layer.update(); s.n = len(H.teile); nr = {o: i for i, o in enumerate(H.teile)}; alle = [(o, nr[o], None) for o in H.teile]; s.rest = []; s.netze = []; merk = {}
        for k in H.kinder:
            if k.parent in nr: alle.append((k, nr[k.parent], np.array(k.matrix_local)))
        grp = {}
        for o, i, M_ in alle:
            if o.type != 'MESH' or len(o.children) and any(c not in H.kinder for c in o.children) or o.modifiers or any(merk.setdefault(m, _quelle(m)) for m in o.data.materials): s.rest.append((o, i)); continue
            grp.setdefault((o.visible_shadow, o.hide_render), []).append((o, i, M_))
        for (schatten, aus), L in grp.items():
            if aus: continue
            V, OR, LV, LS, MI, SM, UV, K, ms, mi_ = [], [], [], [], [], [], [], [], [], {}; nv = nl = 0; hatuv = any(o.data.uv_layers for o, *_ in L)
            for o, i, M_ in L:
                me = o.data; n = len(me.vertices); v = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
                if M_ is not None: v = v @ M_[:3, :3].T + M_[:3, 3]
                a = me.attributes.get('ort'); w = np.zeros(n * 3, np.float32)
                if a: a.data.foreach_get('vector', w)
                l = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', l); p = len(me.polygons); ls = np.zeros(p, np.int32); me.polygons.foreach_get('loop_start', ls); mi = np.zeros(p, np.int32); me.polygons.foreach_get('material_index', mi); sm = np.zeros(p, bool); me.polygons.foreach_get('use_smooth', sm); ix = []
                for m in me.materials:
                    if m not in mi_: mi_[m] = len(ms); ms.append(m)
                    ix.append(mi_[m])
                if hatuv:
                    u = np.zeros(len(l) * 2, np.float32)
                    if me.uv_layers: me.uv_layers.active.data.foreach_get('uv', u)
                    UV.append(u)
                V.append(v); OR.append(w); LV.append(l + nv); LS.append(ls + nl); MI.append(np.array(ix or [0], np.int32)[np.clip(mi, 0, max(0, len(ix) - 1))]); SM.append(sm); K.append(np.full(n, i, np.int32)); nv += n; nl += len(l)
            me = bpy.data.meshes.new('guss'); me.vertices.add(nv); me.loops.add(nl); LS = np.concatenate(LS); me.polygons.add(len(LS)); me.vertices.foreach_set('co', np.concatenate(V).astype(np.float32).ravel()); me.loops.foreach_set('vertex_index', np.concatenate(LV)); me.polygons.foreach_set('loop_start', LS); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index', np.concatenate(MI)); me.polygons.foreach_set('use_smooth', np.concatenate(SM)); me.attributes.new('ort', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate(OR))
            if hatuv: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(UV))
            me.update(calc_edges=True); assert not me.validate(), 'Netz war fehlerhaft'; o = link(bpy.data.objects.new('guss', me)); o.parent = eltern; o.visible_shadow = schatten; s.netze.append((me, np.concatenate(V).astype(np.float32), np.concatenate(K)))
        s.weg = [o for L in grp.values() for o, *_ in L]; s.zahl = (len(s.weg), len(s.rest), sum(len(k) for _, _, k in s.netze))
        r_ = {o for o, _ in s.rest}; daten = {o.data for o in s.weg}
        for k, _ in s.rest:
            if k.parent in nr and k.parent not in r_: k.parent = eltern
        bpy.data.batch_remove(s.weg)          # alle auf einmal: einzeln geht Blender bei jedem Stück die ganze Stadt durch (zehn Minuten statt Sekunden)
        bpy.data.batch_remove([d for d in daten if d.users == 0])
    def stelle(s, X, f):
        f = max(0., min(len(X) - 1., f)); i = min(int(f), len(X) - 2); q = f - i; A, B = X[i], X[i + 1]; T = A[:, :3] * (1 - q) + B[:, :3] * q; a, b = A[:, 3:], B[:, 3:]; b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b); r = a * (1 - q) + b * q; r = r / np.linalg.norm(r, axis=1, keepdims=True); w, x, y, z = r.T
        R = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], 1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], 1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], 1)], 1).astype(np.float32); T = T.astype(np.float32)
        for me, V, K in s.netze: P = np.einsum('nij,nj->ni', R[K], V) + T[K]; me.vertices.foreach_set('co', P.ravel()); me.update()
        for o, k in s.rest: o.rotation_mode = 'QUATERNION'; o.location = T[k]; o.rotation_quaternion = r[k]
