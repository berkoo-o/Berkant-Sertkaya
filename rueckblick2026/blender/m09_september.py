"""September: Wahlraum im Nachmittagslicht. Auf einem Eichentisch eine milchig-durchsichtige Wahlurne mit Metallkanten, in die alle 1,6 s ein gefalteter Stimmzettel gleitet;
daneben wächst von t = 1,2 bis 2,4 eine hellblaue Säule mit eingelassener Zahl „43,8 %“ aus der Tischplatte. Vordergrund etwa 1:1, Hintergrund (Kabinen, Fenster) kleiner: erzwungene Perspektive,
die Tischkante verdeckt den Übergang. Keine Parteizeichen, die Zettel sind außen unbedruckt."""
from rb import *
from netzbau import *                                # auch die Shader-Helfer mit Unterstrich
from stoffe import _stein, rech, xyz
TZ = .14                                             # Tischoberkante
UX, UY, UB, UT, UH = -.178, .56, .33, .235, .335     # Urne: Mitte, Breite, Tiefe, Höhe bis Deckelunterkante
DZ = TZ + .008 + UH; DO = DZ + .020                  # Deckel unten, oben
SX, SY, SB, RH, TIEF, HUB = .250, .600, .240, .165, .030, .605   # Säule: Mitte, Breite, starrer Kopfteil, Höhe über dem Tisch am Anfang, Hub
ZB, ZH = .186, .122                                  # gefalteter Zettel
TAKT = 1.6
# Umrisse von „43,8 %“ in Inter Tight ExtraBold (aus font_IT800.ttf, Tausendstel Geviert, x und z abwechselnd): saubere geschlossene Züge, weil die „4“ der Schrift aus zwei überlappenden Teilen besteht
ZAHL = [[30,121,30,258,329,728,550,728,550,259,637,259,637,121,550,121,550,0,382,0,382,121],[205,259,205,265,380,541,386,541,386,259],[966,-10,934,-9,903,-5,873,0,845,8,819,19,794,31,772,45,752,61,734,78,718,97,704,118,694,140,687,164,682,188,680,214,857,214,858,205,860,196,863,187,867,179,872,172,878,165,885,158,893,153,902,148,911,143,922,140,932,137,943,135,955,134,967,133,979,134,991,135,1002,137,1012,140,1022,144,1031,149,1040,154,1047,161,1054,167,1060,175,1064,183,1068,191,1071,200,1072,210,1073,220,1072,230,1071,240,1068,249,1063,258,1058,266,1052,273,1044,280,1036,286,1027,292,1016,296,1005,300,993,304,980,306,967,307,952,308,882,308,882,433,952,433,965,433,977,434,988,436,999,439,1009,443,1018,448,1027,453,1035,459,1041,466,1047,473,1052,481,1056,490,1059,499,1061,508,1061,518,1061,527,1059,536,1057,545,1054,553,1050,561,1044,568,1039,574,1032,580,1025,585,1017,590,1008,593,999,596,989,598,979,600,967,600,956,600,945,598,934,596,924,593,915,590,905,585,897,580,890,574,883,568,877,561,872,553,868,545,865,536,864,527,863,517,695,517,696,542,701,567,708,589,718,611,731,632,746,651,763,668,783,683,804,697,828,709,853,719,880,727,908,733,937,736,968,737,998,736,1027,733,1055,727,1081,720,1105,710,1128,698,1149,685,1167,670,1183,654,1198,635,1210,616,1219,596,1225,574,1229,552,1231,529,1229,505,1224,484,1216,464,1205,445,1191,428,1174,413,1155,401,1134,391,1112,384,1088,379,1088,374,1120,368,1148,360,1174,349,1196,335,1214,319,1230,300,1242,279,1250,257,1255,233,1257,207,1256,182,1251,158,1244,136,1233,115,1220,94,1204,76,1186,59,1165,43,1142,30,1117,18,1090,8,1061,0,1031,-5,999,-9],[1319,-201,1362,114,1530,114,1434,-201],[1935,-10,1901,-9,1870,-5,1840,0,1811,8,1784,17,1758,29,1735,42,1714,57,1696,73,1680,91,1666,110,1655,130,1648,151,1643,173,1642,196,1643,214,1645,231,1649,248,1655,264,1663,279,1672,294,1683,307,1695,320,1708,332,1722,342,1737,352,1753,360,1770,366,1787,371,1805,375,1805,379,1782,385,1760,394,1741,405,1723,419,1706,436,1693,455,1682,474,1674,495,1670,518,1668,541,1669,563,1674,584,1680,605,1690,624,1703,642,1717,659,1734,674,1753,688,1774,701,1797,712,1822,721,1849,728,1876,733,1905,736,1935,737,1965,736,1994,733,2021,728,2048,721,2072,712,2096,701,2117,688,2136,674,2153,659,2168,642,2180,623,2190,604,2197,584,2201,563,2202,541,2201,517,2196,495,2188,474,2177,454,2163,436,2147,419,2129,405,2109,394,2088,385,2066,379,2066,375,2083,371,2100,366,2117,360,2132,352,2148,342,2162,332,2175,320,2187,307,2197,294,2207,279,2215,264,2221,248,2225,231,2228,214,2229,196,2227,173,2223,151,2215,130,2204,110,2191,91,2175,73,2156,57,2135,42,2112,29,2087,17,2059,8,2030,0,2000,-5,1968,-9],[1935,114,1947,115,1960,116,1971,119,1982,122,1992,127,2001,132,2010,138,2017,145,2024,153,2030,161,2035,170,2039,180,2042,190,2044,200,2044,211,2044,222,2042,233,2039,243,2035,252,2030,261,2024,270,2017,277,2009,284,2001,290,1991,296,1981,300,1970,304,1959,306,1947,308,1935,308,1922,308,1911,306,1900,304,1889,300,1879,296,1869,290,1861,284,1853,277,1846,270,1840,261,1835,253,1831,243,1828,233,1826,222,1826,211,1826,200,1828,190,1831,180,1835,170,1840,161,1846,153,1853,145,1860,139,1869,132,1878,127,1888,122,1899,119,1910,116,1922,115],[1935,433,1946,433,1956,434,1966,437,1975,440,1984,444,1992,449,2000,454,2007,461,2013,468,2018,475,2022,484,2026,492,2028,502,2030,511,2030,521,2030,531,2028,541,2026,550,2022,558,2018,566,2013,574,2007,581,2000,587,1992,592,1984,597,1975,601,1966,604,1956,606,1946,607,1935,608,1924,607,1913,606,1904,604,1894,601,1885,597,1877,592,1870,587,1863,581,1857,574,1852,566,1847,558,1844,550,1841,541,1840,531,1839,521,1840,511,1841,502,1844,492,1847,484,1852,476,1857,468,1863,461,1870,455,1877,449,1886,444,1895,440,1904,437,1914,434,1924,433],[2857,137,2857,175,2858,193,2860,210,2864,226,2869,242,2876,258,2884,272,2894,286,2906,298,2918,309,2932,319,2948,327,2965,334,2983,338,3002,341,3023,342,3044,341,3064,338,3082,334,3099,327,3114,319,3128,309,3141,298,3152,286,3162,273,3170,258,3177,243,3182,227,3186,210,3188,193,3189,175,3189,137,3188,119,3186,102,3182,85,3177,69,3170,54,3161,39,3152,26,3140,13,3128,2,3113,-7,3098,-16,3081,-22,3063,-27,3043,-29,3023,-30,3002,-29,2982,-27,2964,-22,2947,-16,2932,-7,2918,2,2905,13,2894,26,2884,39,2876,54,2869,69,2864,85,2860,102,2858,119],[2970,175,2970,137,2970,128,2972,119,2974,110,2977,101,2981,93,2986,85,2993,79,3001,75,3011,73,3023,72,3034,73,3044,75,3052,79,3059,85,3064,92,3068,101,3071,109,3073,118,3074,127,3075,137,3075,175,3074,184,3073,193,3071,202,3068,211,3065,220,3060,227,3053,233,3045,237,3035,240,3023,240,3011,240,3002,237,2993,233,2987,227,2981,220,2977,211,2974,202,2972,193,2970,184],[2480,553,2480,591,2480,609,2483,626,2487,643,2492,659,2499,674,2508,689,2518,702,2529,714,2542,725,2556,735,2571,743,2588,750,2606,754,2625,757,2646,758,2667,757,2687,754,2705,750,2722,743,2737,735,2752,725,2764,714,2776,702,2785,689,2794,674,2800,659,2806,643,2809,626,2812,609,2812,591,2812,553,2812,535,2809,518,2806,501,2800,485,2793,469,2785,455,2775,442,2763,430,2751,419,2737,409,2721,401,2704,395,2686,391,2667,388,2646,387,2625,388,2605,391,2587,395,2570,402,2555,410,2541,420,2528,430,2517,443,2507,456,2499,470,2492,486,2487,502,2483,518,2480,535],[2594,591,2594,553,2595,543,2596,534,2598,525,2601,517,2605,508,2610,501,2617,495,2625,491,2635,489,2646,488,2657,489,2667,491,2675,495,2682,501,2687,508,2691,517,2694,525,2696,534,2697,543,2697,553,2697,591,2697,600,2696,609,2694,618,2691,627,2688,636,2683,643,2676,649,2668,654,2658,656,2646,657,2634,656,2625,653,2616,649,2610,643,2605,635,2601,626,2598,618,2596,609,2595,600],[2533,0,3033,728,3131,728,2631,0]]

# ---------- Stoffe ----------
def o_vek(nt, sc=(1, 1, 1), rot=(0, 0, 0), loc=(0, 0, 0)): return _map(nt, sc, loc, 'Object', rot)
def dielen(name, c1, c2, fuge, lang, breit, rough=.42, coat=.15, bump=.5, fein=1.):
    """Dielen längs x: jede Diele anderer Ton, Maserung in Längsrichtung"""
    def f(nt, b):
        L = nt.links; o = o_vek(nt); q = _stein(nt, o, .37, Scale=1., Brick_Width=lang, Row_Height=breit, Mortar_Size=breit * .012, Mortar_Smooth=.1, Bias=0., Color1=c1, Color2=c2, Mortar=fuge)
        g = _rau(nt, o_vek(nt, (2.2 * fein, 34 * fein, 34 * fein)), 1.6, 8, .30, .70, .62, 1.18, .8); k = _mal(nt, _mal(nt, q.outputs['Color'], g), _rau(nt, o_vek(nt, (1.2, 5, 5)), 1.3, 4, .3, .7, .82, 1.1)); L.new(k, b.inputs['Base Color'])
        L.new(_rau(nt, o, 5, 5, .3, .7, rough - .10, rough + .12), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .22
        L.new(_bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), bump, .004, _bump(nt, g, .12, .002)), b.inputs['Normal'])
    return G_(name, f)
def eiche(name, c1, c2, rough=.42, coat=.2, achse=0):
    """massives Holz, Maserung längs einer Achse, jede Bohle (eigenes Objekt) mit eigenem Ausschnitt und Ton"""
    def f(nt, b):
        N, L = nt.nodes, nt.links; oi = N.new('ShaderNodeObjectInfo'); tc = N.new('ShaderNodeTexCoord'); va = N.new('ShaderNodeVectorMath'); va.operation = 'ADD'; cb = N.new('ShaderNodeCombineXYZ')
        for i, q in enumerate((3.7, 9.1, 5.3)): L.new(rech(nt, 'MULTIPLY', oi.outputs['Random'], q), cb.inputs[i])
        L.new(tc.outputs['Object'], va.inputs[0]); L.new(cb.outputs[0], va.inputs[1])
        def mp(sc): q = N.new('ShaderNodeMapping'); sc = list(sc); sc[0], sc[achse] = sc[achse], sc[0]; q.inputs['Scale'].default_value = sc; L.new(va.outputs[0], q.inputs[0]); return q.outputs[0]
        jahr = _rau(nt, mp((.9, 11, 11)), 1.5, 5, .25, .75, 0., 1., 1.6); ring = N.new('ShaderNodeMath'); ring.operation = 'PINGPONG'; ring.inputs[1].default_value = .5; L.new(rech(nt, 'MULTIPLY', jahr, 5.), ring.inputs[0]); g = rech(nt, 'MULTIPLY', ring.outputs[0], 2.); pore = _rau(nt, mp((5., 260, 260)), 1.4, 3, .50, .66, 1., .60)
        k = _misch(nt, _bereich(nt, g, .0, 1., 0., 1.), c1, c2); k = _mal(nt, k, pore); k = _mal(nt, k, rech(nt, 'MULTIPLY_ADD', oi.outputs['Random'], .24, .88)); L.new(_mal(nt, k, _rau(nt, mp((1.5, 4, 4)), 1.3, 4, .3, .7, .84, 1.08)), b.inputs['Base Color'])
        L.new(_rau(nt, mp((4, 6, 6)), 1.2, 5, .3, .7, rough - .08, rough + .14), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .25; L.new(_bump(nt, pore, .25, .0012), b.inputs['Normal'])
    return G_(name, f)
def putzwand(name, c, dunkel=.90):
    def f(nt, b):
        L = nt.links; o = o_vek(nt); k = _misch(nt, _rau(nt, o, 2.4, 5, .32, .70), c, tuple(x * dunkel for x in srgb(c)[:3]) + (1,)); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .88; b.inputs['Specular IOR Level'].default_value = .2
        L.new(_bump(nt, _rau(nt, o, 90, 4, .3, .7), .25, .0015), b.inputs['Normal'])
    return G_(name, f)
def buerste(name, c, rough=.30, achse=0): m = bpy.data.materials.get(name); return m or brushed(name, c, rough, achse, .08, (3., 260, 260), .010)
def papier(name='m09_papier'):
    def f(nt, b):
        N, L = nt.nodes, nt.links; g = N.new('ShaderNodeNewGeometry'); k = _misch(nt, g.outputs['Random Per Island'], '#f4f1e8', '#dfdcd2'); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; b.inputs['Specular IOR Level'].default_value = .25
        t = N.new('ShaderNodeBsdfTranslucent'); L.new(k, t.inputs[0]); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .28; a = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], a.inputs[0])
        L.new(_bump(nt, _rau(nt, o_vek(nt), 160, 3, .3, .7), .10, .0006), b.inputs['Normal'])
    return G_(name, f)
def milchglas(name='m09_milchglas', milch=.36):
    """dünne Acrylscheibe ohne Brechung: ein Teil läuft gerade durch (Zettel bleiben erkennbar), ein Teil streut (milchiger Schleier), dazu Spiegelung nach Blickwinkel"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); a = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.93, .955, .96, 1)
    d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = srgb('#e3e9ea'); tr = N.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = srgb('#eef3f4'); mi = N.new('ShaderNodeMixShader'); mi.inputs[0].default_value = .60; L.new(d.outputs[0], mi.inputs[1]); L.new(tr.outputs[0], mi.inputs[2])
    m1 = N.new('ShaderNodeMixShader'); L.new(_rau(nt, o_vek(nt), 6, 4, .3, .7, milch - .05, milch + .06), m1.inputs[0]); L.new(t.outputs[0], m1.inputs[1]); L.new(mi.outputs[0], m1.inputs[2])
    g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .16; lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .32; m2 = N.new('ShaderNodeMixShader'); L.new(rech(nt, 'MULTIPLY_ADD', lw.outputs['Fresnel'], .55, .015), m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(g.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], a.inputs[0]); return m
def bild(name, arr, st):
    """leuchtendes Bild auf Objektkoordinaten x −0,5…0,5, z 0…1,25 (Ausblick aus den Fenstern)"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L = nt.links; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(arr, name); t.extension = 'EXTEND'; s = xyz(nt, o_vek(nt)); c = nt.nodes.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'ADD', s[0], .5), c.inputs[0]); L.new(rech(nt, 'DIVIDE', s[2], H), c.inputs[1]); L.new(c.outputs[0], t.inputs[0])
    b.inputs['Base Color'].default_value = (.01, .01, .01, 1); L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = st; return m
def ausblick():
    """unscharfer Schulhof im September: heller Dunst, tiefe Sonne links, Baumkronen mit ersten gelben Blättern"""
    r = np.random.default_rng(5); h, w = 480, 384; z = np.linspace(1, 0, h)[:, None]; x = np.linspace(0, 1, w)[None]; im = np.ones((h, w, 3)) * (np.array([.98, .90, .74]) * (1 - z[..., None]) + np.array([.80, .86, .90]) * z[..., None])
    im += np.exp(-(((x - .10) / .28) ** 2 + ((z - .62) / .16) ** 2))[..., None] * np.array([.5, .34, .10])
    for (cx, cz, rr, f) in [(.02, .30, .16, (.42, .45, .20)), (.20, .26, .13, (.55, .50, .20)), (.38, .33, .17, (.36, .42, .22)), (.55, .24, .12, (.66, .52, .20)), (.72, .32, .18, (.40, .44, .22)), (.95, .30, .17, (.60, .48, .20))]:
        for _ in range(60):
            a, q = r.random() * TAU, rr * r.random() ** .5; px, pz, k = cx + q * math.cos(a), cz + q * math.sin(a) * .8, .018 + .03 * r.random(); g = np.exp(-(((x - px) / k) ** 2 + ((z - pz) / (k * .8)) ** 2)); im = im * (1 - .30 * g[..., None]) + .30 * g[..., None] * np.array(f) * (.8 + .5 * r.random())
    im[z[:, 0] < .16] *= .62; return np.clip(np.stack([gaussian_filter(im[..., c], 5) for c in range(3)], -1), 0, 1)

# ---------- Körper ----------
def wand_loch(N, x0, x1, z0, z1, L, y0, y1, m, mi=None):
    """Wand in der Ebene y0 mit rechteckigen Löchern [(xa, xb, za, zb)] und Laibungen bis y1"""
    X = sorted({x0, x1, *[v for a in L for v in a[:2]]}); Z = sorted({z0, z1, *[v for a in L for v in a[2:]]})
    for i in range(len(X) - 1):
        for j in range(len(Z) - 1):
            cx, cz = (X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2
            if not any(a < cx < b and c < cz < d for a, b, c, d in L): N.flach([(X[i], y0, Z[j]), (X[i + 1], y0, Z[j]), (X[i + 1], y0, Z[j + 1]), (X[i], y0, Z[j + 1])], m)
    for a, b, c, d in L:
        for P in ([(a, c), (a, d)], [(b, d), (b, c)], [(a, d), (b, d)], [(b, c), (a, c)]): N.flach([(P[0][0], y0, P[0][1]), (P[1][0], y0, P[1][1]), (P[1][0], y1, P[1][1]), (P[0][0], y1, P[0][1])], mi or m)
def ringe(N, R, m, unten=True, oben=True):
    """gleich lange geschlossene Ringe zu einem Körper; glatt nur in der Rundung (scharfe Kanten setzt kante())"""
    n = len(R[0]); K = len(R); N.add(np.concatenate(R), [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(K - 1) for i in range(n)] + ([tuple(range(n))[::-1]] if unten else []) + ([tuple(range((K - 1) * n, K * n))] if oben else []), m, True)
def rr(w, h, r, z, n=5, cx=0., cy=0.): return np.array([(cx + x, cy + y, z) for x, y in rrect_poly(w, h, r, n)])
def kante(me, grad=32): me.set_sharp_from_angle(angle=math.radians(grad)); return me
def zettel_netz(auf=0., krumm=0., wellig=0.):
    """gefalteter Zettel, Falz unten, in der Ebene XZ, Mitte im Ursprung; auf = Spreizung oben, krumm = Durchbiegung"""
    nx, nz = 8, 6; V = []; F = []
    for s in (-1, 1):
        for j in range(nz + 1):
            q = j / nz
            for i in range(nx + 1): x = -1 + 2 * i / nx; V.append((x * ZB / 2, s * (.0011 * q ** .5 + auf * q) + krumm * (x * x - .35) * .5 + wellig * math.sin(q * 3.1) * .5 + .0016 * abs(x), (q * (1.045 if s > 0 else 1.) - .5) * ZH))
    n = nx + 1
    for l in range(2):
        for j in range(nz):
            for i in range(nx): a = l * n * (nz + 1) + j * n + i; F.append((a, a + 1, a + n + 1, a + n) if l == 0 else (a + n, a + n + 1, a + 1, a))
    b = n * (nz + 1); F += [(i + 1, i, b + i, b + i + 1) for i in range(nx)]; return np.array(V), F
def haufen(N, m, n=170, hoch=.205):
    """Zettelhaufen: jeder Zettel legt sich auf die Höhenkarte der darunterliegenden (Neigung aus der Unterlage), alle bleiben innerhalb der Scheiben"""
    r = np.random.default_rng(11); bx, by = UB / 2 - .020, UT / 2 - .020; g = 60; X, Y = np.meshgrid(np.linspace(-bx, bx, g), np.linspace(-by, by, g)); Z = np.zeros_like(X); top = 0.
    for i in range(n):
        V, F = zettel_netz(.0012 + .008 * r.random() ** 3, .0035 * r.normal(), .0015 * r.normal()); V = V[:, [0, 2, 1]] * [1, -1, 1]; a = r.random() * TAU if r.random() < .5 else r.normal() * .5; c, s = math.cos(a), math.sin(a); V = V @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T
        e = np.abs(V[:, :2]).max(0); k = max(0., bx - e[0]), max(0., by - e[1]); px, py = (2 * r.random(2) - 1) * k; u, v = (X - px) * c + (Y - py) * s, -(X - px) * s + (Y - py) * c; M_ = (np.abs(u) < ZB / 2) & (np.abs(v) < ZH / 2)
        if e[0] > bx or e[1] > by: q = min(bx / e[0], by / e[1]); V[:, :2] *= q                                            # Ecken knicken an der Scheibe leicht um
        A = np.stack([X[M_] - px, Y[M_] - py, np.ones(M_.sum())], 1); w = np.linalg.lstsq(A, Z[M_], rcond=None)[0]; gx, gy = np.clip(w[:2] * .8 + r.normal(size=2) * .035, -.30, .30); E = A[:, 0] * gx + A[:, 1] * gy; z0 = np.quantile(Z[M_] - E, .86) + .0008
        if z0 > hoch: continue
        V[:, 2] += V[:, 0] * gx + V[:, 1] * gy + z0; V[:, 2] = np.maximum(V[:, 2], .001); Z[M_] = np.maximum(Z[M_], z0 + E + .0024); N.add(V + [px, py, 0], F, m, True)
    return Z.max()

def raum(m):
    wand = putzwand('m09_wand', '#c9c7be'); sockel = putzwand('m09_sockel', '#8f9a92', .93); leiste = M('m09_leiste', '#6f7a73', .5); weiss = M('m09_rahmen', '#e9e6dd', .42); heiz = M('m09_heiz', '#d9d6cc', .45); boden = dielen('m09_boden', '#b07c48', '#93622f', '#3c2612', .34, .038, .36, .3)
    huelle(m, wand, boden, rund=.012); B = m.glut(bild('m09_ausblick', ausblick(), 2.6)); N = Netz('m09_aussen'); N.flach([(-.485, 1.186, .02), (.485, 1.186, .02), (.485, 1.186, 1.23), (-.485, 1.186, 1.23)], B); m.an(N.fertig())
    N = Netz('m09_raum'); F = [(x - .098, x + .098, .30, .900) for x in (-.415, -.058, .299)]; yw = 1.080
    wand_loch(N, -.488, .488, .25, 1.249, F, yw, yw + .045, wand); N.flach([(-.488, yw - .006, 0.001), (.488, yw - .006, 0.001), (.488, yw - .006, .25), (-.488, yw - .006, .25)], sockel); N.box((.976, .012, .010), (0, yw - .008, .253), leiste, .002); N.box((.976, .010, .030), (0, yw - .011, .016), leiste, .002)
    for a, b, c, d in F:                                                                                                       # Fenster: Blendrahmen, Kämpfer, Sprossen, Fensterbank, Heizkörper
        x, yf = (a + b) / 2, yw + .032; w, t = b - a, .012
        for q in (a + t / 2, b - t / 2, x): N.box((t, .012, d - c), (q, yf, (c + d) / 2), weiss, .0015)
        zk = c + (d - c) * .70
        for q in (c + t / 2, d - t / 2, zk): N.box((w, .013, t if q != zk else .016), (x, yf - .0005, q), weiss, .0015)
        for sx in (-1, 1):
            for q in (.235, .47): N.box((w / 2 - t, .007, .0055), (x + sx * w / 4, yf, c + (d - c) * q), weiss, .001)
            N.box((.0055, .007, d - zk), (x + sx * w / 4, yf, (zk + d) / 2), weiss, .001)
        N.box((w + .036, .044, .010), (x, yw + .000, c - .004), weiss, .003); [N.box((.014, .010, d - c + .02), (x + sx * (w / 2 + .010), yw - .004, (c + d) / 2 + .006), weiss, .002) for sx in (-1, 1)]; N.box((w + .048, .013, .018), (x, yw - .005, d + .013), weiss, .003)
        for i in range(11): N.box((.0115, .020, .150), (x - .075 + i * .015, yw - .024, .135), heiz, .004)
        [N.zyl((x - .085, yw - .024, z), (x + .085, yw - .024, z), .004, heiz, 8) for z in (.075, .195)]
    for sx in (-1, 1): N.box((.006, 1.07, .25), (sx * .4965, .538, .126), sockel); N.box((.010, 1.07, .010), (sx * .492, .538, .256), leiste, .002)
    N.box((.990, .060, .165), (0, .405, 1.166), wand, .004); N.box((.990, .010, .014), (0, .372, 1.090), weiss, .003); N.box((.976, .018, .030), (0, yw - .010, 1.215), weiss, .006)             # Unterzug: dahinter kommen die Zettel herein; Stuckleiste
    m.an(N.fertig())
def kabine_netz():
    """Wahlkabine: schmaler Tisch mit Stahlrohrbeinen, darauf dreiteiliger Sichtschutz, Stift an der Schnur, Hocker davor"""
    g = M('m09_schirm', '#c9ccca', .7, noise=.05); k = M('m09_kante', '#5f6668', .4, .6); h = eiche('m09_kabinenholz', '#b08150', '#9c6d3f', .45, .1); s = M('m09_rohr', '#8e9496', .3, 1.); N = Netz('m09_kabine'); w, t, z = .182, .112, .190
    N.box((w, t, .007), (0, 0, z - .0035), h, .0015)
    for x in (-1, 1):
        for y in (-1, 1): N.zyl((x * (w / 2 - .010), y * (t / 2 - .010), .001), (x * (w / 2 - .010), y * (t / 2 - .010), z - .007), .0032, s, 10)
        N.zyl((x * (w / 2 - .010), -t / 2 + .010, .035), (x * (w / 2 - .010), t / 2 - .010, .035), .0025, s, 8)
    hs = .152; N.box((w - .006, .004, hs), (0, t / 2 - .008, z + hs / 2 + .0008), g, .0008); N.box((w - .004, .006, .004), (0, t / 2 - .008, z + hs + .002), k, .001)
    for x in (-1, 1): N.box((.004, t - .016, hs), (x * (w / 2 - .005), -.002, z + hs / 2 + .0008), g, .0008); N.box((.006, t - .012, .004), (x * (w / 2 - .005), -.002, z + hs + .002), k, .001)
    N.zyl((.03, -.02, z + .002), (.065, -.004, z + .002), .0014, k, 8); N.box((.05, .036, .0008), (-.012, -.012, z + .0012), M('m09_blatt', '#f0ede4', .8))
    return N.netz()
def tisch(m):
    P = eiche('m09_eiche', '#b08a57', '#8f6a3e', .40, .22); z = eiche('m09_zarge', '#a17b4b', '#7f5d36', .46, .12); N = Netz('m09_tisch'); K = [.110, .231, .352, SY - SB / 2 - .006, SY, SY + SB / 2 + .006, .800]; xb = .462; r = np.random.default_rng(3); O = []
    for i in range(len(K) - 1):
        a, b = K[i] + .0006, K[i + 1] - .0006; T = [(-xb, xb)] if not 3 <= i <= 4 else [(-xb, SX - SB / 2 - .006), (SX + SB / 2 + .006, xb)]
        for x0, x1 in T: Q = Netz(f'm09_bohle{i}'); Q.box((x1 - x0, b - a, .028), (0, 0, 0), P, .0022); o = Q.fertig(((x0 + x1) / 2, (a + b) / 2, TZ - .014)); o.rotation_euler.x = math.pi * (i % 2); m.an(o)                     # eigenes Objekt je Bohle: andere Maserung
    N.box((2 * xb - .05, .018, .062), (0, .142, TZ - .060), z, .003); N.box((2 * xb - .05, .018, .062), (0, .770, TZ - .060), z, .003); [N.box((.018, .60, .062), (sx * (xb - .034), .456, TZ - .060), z, .003) for sx in (-1, 1)]
    for sx in (-1, 1):
        for y in (.145, .766): N.box((.048, .048, TZ - .029), (sx * (xb - .036), y, (TZ - .029) / 2), z, .004)
    stahl = buerste('m09_stahl', '#a9aeb2', .28); w, d = SB + .034, .017
    for s in (-1, 1): N.box((w, d - .006, .004), (SX, SY + s * (SB / 2 + .0092), TZ + .0021), stahl, .0012); N.box((d - .006, SB + .0066, .004), (SX + s * (SB / 2 + .0092), SY, TZ + .0021), stahl, .0012)                    # Stahlkragen um die Säule
    m.an(N.fertig())
def ziffern(gr, inset=0.):
    """Umrisse der Zahl, Breite gr, Mitte im Ursprung; inset > 0 zieht jeden Umriss um dieses Maß nach innen (Schattenfuge)"""
    L = [np.array(l, float).reshape(-1, 2) for l in ZAHL]; A = np.concatenate(L); lo, hi = A.min(0), A.max(0); k = gr / (hi[0] - lo[0]); zm = 727 / 2; L = [(l - [(lo[0] + hi[0]) / 2, zm]) * k for l in L]
    if inset:
        aus = []
        for i, l in enumerate(L):
            fl = .5 * np.sum(l[:, 0] * np.roll(l[:, 1], -1) - np.roll(l[:, 0], -1) * l[:, 1]); q = l[0]; tief = sum(_drin(q, o) for j, o in enumerate(L) if j != i); vz = (1 if fl > 0 else -1) * (-1 if tief % 2 else 1)      # Loch im Zeichen: nach außen
            T1 = l - np.roll(l, 1, 0); T2 = np.roll(l, -1, 0) - l; T1 /= np.linalg.norm(T1, axis=1)[:, None] + 1e-12; T2 /= np.linalg.norm(T2, axis=1)[:, None] + 1e-12; n1, n2 = np.stack([-T1[:, 1], T1[:, 0]], 1), np.stack([-T2[:, 1], T2[:, 0]], 1); n = n1 + n2; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; aus.append(l + n * (vz * inset / np.clip((n * n1).sum(1), .45, 1))[:, None])
        L = aus
    return L
def _drin(p, P):
    c = False
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: c = not c
    return c
def flaeche(L):
    """geschlossene Züge gerade-ungerade gefüllt: (Punkte (x, z), Flächen)"""
    cu = bpy.data.curves.new('fl', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    for l in L: sp = cu.splines.new('POLY'); sp.points.add(len(l) - 1); sp.points.foreach_set('co', [c for x, z in l for c in (x * 10, z * 10, 0, 1)]); sp.use_cyclic_u = True
    o = link(bpy.data.objects.new('fl', cu)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)[:, :2] / 10; F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me); return V, F
def saeule(m):
    """starrer Kopf mit eingelassener Zahl; der Schaft darunter wird über einen Shape Key länger, das untere Ende bleibt über dem Fachboden"""
    blau = bpy.data.materials.get('m09_blau') or mat('m09_blau', '#1E9BD7', .34, 0., .35, .05, 14, coat_rough=.12); weiss = M('m09_inlay', '#f7f8f6', .40); fuge = M('m09_fuge', '#0b3a54', .6); N = Netz('m09_saeule'); f, r_, n, zt = .0035, .007, 6, -.086; q = lambda e, z: rr(SB - 2 * e, SB - 2 * e, r_ - e * .8, z, n); yf = -SB / 2
    R = [q(0, -RH), q(0, -RH + .002), q(0, -f)] + [q(f * (1 - math.cos(a)), -f + f * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)[1:]]; k_ = len(R[0]); vorn = 3 * (n + 1) - 1
    N.add(np.concatenate(R), [(k * k_ + i, k * k_ + (i + 1) % k_, (k + 1) * k_ + (i + 1) % k_, (k + 1) * k_ + i) for k in range(len(R) - 1) for i in range(k_) if not (k == 1 and i == vorn)] + [tuple(range((len(R) - 1) * k_, len(R) * k_))], blau, True)
    L = ziffern(.205); xr = SB / 2 - r_; rand = np.array([(-xr, -RH + .002 - zt), (xr, -RH + .002 - zt), (xr, -f - zt), (-xr, -f - zt)]); V, F = flaeche([rand] + L); N.add([(x, yf, z + zt) for x, z in V], F, blau)
    for l in L: c = len(l); N.add([(x, yf, z + zt) for x, z in l] + [(x, yf + .004, z + zt) for x, z in l], [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)], blau)
    N.flach([(-xr, yf + .004, zt - .05), (xr, yf + .004, zt - .05), (xr, yf + .004, zt + .05), (-xr, yf + .004, zt + .05)], fuge)
    J = ziffern(.205, .00055); V, F = flaeche(J); N.add([(x, yf + .0010, z + zt) for x, z in V], F, weiss)                    # weiße Einlage, 1 mm tiefer als die Fläche, feine Schattenfuge rundum
    for l in J: c = len(l); N.add([(x, yf + .0010, z + zt) for x, z in l] + [(x, yf + .0040, z + zt) for x, z in l], [(i, (i + 1) % c, c + (i + 1) % c, c + i) for i in range(c)], weiss)
    me = N.netz(); kante(me); k = link(bpy.data.objects.new('m09_saeule', me)); k.location = (SX, SY, TZ + TIEF); m.an(k, bewegt=True)
    k.shape_key_add(name='Basis'); s = k.shape_key_add(name='lang'); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).copy(); v[v[:, 2] < -RH + 1e-4, 2] -= HUB; s.data.foreach_set('co', v.ravel()); s.value = 0.; m.vals.append((s, 'value')); return k, s
def urne(m):
    alu, stahl, dunkel, blei = buerste('m09_alu', '#b9bec1', .30), buerste('m09_stahl', '#a9aeb2', .28), M('m09_dunkel', '#0c0d0f', .6), M('m09_blei', '#80858a', .42, .9, noise=.1, nscale=300, bump=.3, bscale=300); acryl = milchglas(); N = Netz('m09_urne'); x0, y0, z0 = UX, UY, TZ + .008
    for sx in (-1, 1):
        for sy in (-1, 1): N.dreh([(.0, 0), (.010, 0), (.0105, .002), (.0095, .008), (0, .008)], (x0 + sx * (UB / 2 - .022), y0 + sy * (UT / 2 - .022), TZ + .0003), dunkel, 20); N.box((.013, .013, UH - .012), (x0 + sx * (UB / 2 - .0065), y0 + sy * (UT / 2 - .0065), z0 + .012 + (UH - .012) / 2), alu, .0022)
    N.box((UB + .004, UT + .004, .013), (x0, y0, z0 + .0065), alu, .0025)
    for sy in (-1, 1): N.box((UB - .026, .010, .010), (x0, y0 + sy * (UT / 2 - .0065), DZ - .006), alu, .0015)
    for sx in (-1, 1): N.box((.010, UT - .026, .010), (x0 + sx * (UB / 2 - .0065), y0, DZ - .006), alu, .0015)
    # Deckel mit echtem Schlitz
    w, d, sb, sd, e = UB + .018, UT + .018, .206, .0135, .003; R_ = lambda a, z: rr(w - 2 * a, d - 2 * a, .014 - a, z, 6, x0, y0); S_ = lambda a, z: rr(sb + 2 * a, sd + 2 * a, sd / 2 + a - 1e-4, z, 6, x0, y0)
    ringe(N, [S_(0, DZ + .0005), R_(0, DZ + .0005), R_(0, DO - e), R_(e * .3, DO - e * .3), R_(e, DO), S_(.011, DO)], alu, False, False); ringe(N, [S_(.011, DO), S_(.0105, DO + .0030), S_(.0095, DO + .0038), S_(.0022, DO + .0038), S_(.0004, DO + .0028), S_(0, DO + .001), S_(0, DZ + .0005)], stahl, False, False)
    for sx in (-1, 1):
        for sy in (-1, 1): N.dreh([(.0062, 0), (.0062, .0012), (.0050, .0022), (.0026, .0022), (.0022, .0008), (0, .0008)], (x0 + sx * (w / 2 - .018), y0 + sy * (d / 2 - .018), DO), stahl, 20)
        gx = x0 + sx * (UB / 2 + .0005); zg = DZ - .075; N.zug([(gx, y0 - .055, zg), (gx + sx * .018, y0 - .055, zg), (gx + sx * .024, y0 - .049, zg), (gx + sx * .024, y0 + .049, zg), (gx + sx * .018, y0 + .055, zg), (gx, y0 + .055, zg)], .0042, stahl, 10); N.box((.004, .135, .024), (gx, y0, zg), alu, .001)           # Griffe auf Riegeln
    # Überwurf, Draht und Plombe
    yv = y0 - UT / 2 - .009; N.box((.030, .0028, .056), (x0, yv - .0020, DO - .034), stahl, .0010); N.box((.030, .020, .0028), (x0, yv + .0075, DO + .0016), stahl, .0010); N.zug([(x0 - .007, yv + .004, DZ - .022), (x0 - .007, yv - .010, DZ - .022), (x0 - .0045, yv - .0125, DZ - .022), (x0 + .0045, yv - .0125, DZ - .022), (x0 + .007, yv - .010, DZ - .022), (x0 + .007, yv + .004, DZ - .022)], .0021, stahl, 10)
    zp = DZ - .062; A = [(x0 + .0075 * math.sin(q) * (1 + .35 * math.cos(q)), yv - .0075 + .0012 * math.sin(3 * q), zp + .025 + .021 * -math.cos(q)) for q in np.linspace(0, TAU, 40, endpoint=False)]; N.zug(A, .0009, M('m09_draht', '#b98a4a', .3, 1.), 6, True)
    N.dreh([(0, -.0030), (.0098, -.0030), (.0112, -.0016), (.0112, .0016), (.0098, .0030), (.0080, .0030), (.0076, .0022), (0, .0022)], (x0, yv - .0075, zp), blei, 30, (0, -1, 0)); [N.box((.0095 - abs(k) * .0022, .0010, .0010), (x0, yv - .0101, zp + k * .0024), blei) for k in (-1, 0, 1)]
    m.an(kopf_glatt(N)); S = Netz('m09_scheiben')
    a, b, c, d_ = x0 - UB / 2 + .0065, x0 + UB / 2 - .0065, y0 - UT / 2 + .0065, y0 + UT / 2 - .0065; zu, zo = z0 + .013, DZ - .002
    for P in ([(a, c), (b, c)], [(b, c), (b, d_)], [(b, d_), (a, d_)], [(a, d_), (a, c)]): S.flach([(*P[0], zu), (*P[1], zu), (*P[1], zo), (*P[0], zo)], acryl)
    m.an(S.fertig()); Q = Netz('m09_haufen'); Q.X = lage((x0, y0, z0 + .0135)); top = haufen(Q, papier()); m.an(Q.fertig())
    t = text3d('WAHLURNE', .0265, M('m09_aufdruck', '#2a2e31', .5), .0004, 0., 'font_IT600.ttf', space=1.16); t.location = (x0, y0 - UT / 2 + .0040, z0 + .070); m.an(t); return z0 + .0135 + top
def kopf_glatt(N): me = N.netz(); kante(me, 38); return link(bpy.data.objects.new(N.name, me))

def bau():
    m = Mini(9); raum(m); kab = kabine_netz(); [m.an(kopie(kab, (x, .965, 0), rz, 1., 'm09_kabine')) for x, rz in ((.098, .05), (.330, -.06))]; tisch(m); sk, sl = saeule(m); zh = urne(m)
    # Kleinigkeiten auf dem Tisch: Wählerverzeichnis mit Lineal, Stift
    N = Netz('m09_klein'); N.X = lage((-.352, .270, TZ + .0004), (0, 0, .30)); N.box((.150, .108, .0045), (0, 0, .0023), M('m09_mappe', '#39444d', .55, bump=.2, bscale=400), .0012); N.box((.146, .102, .007), (.001, 0, .0081), M('m09_seiten', '#e8e4d8', .85), .0006); N.box((.150, .108, .003), (0, 0, .0133), M('m09_mappe', '#39444d', .55), .0012); N.X = lage((-.352, .270, TZ + .0156), (0, 0, .30)); N.box((.080, .030, .0006), (0, .012, .0003), M('m09_etikett', '#e9e5da', .8))
    s = M('m09_stift', '#23272b', .3, coat=.4); ch = M('m09_chrom', '#c5c9cc', .2, 1.); N.X = lage((-.225, .225, TZ + .0046), (0, 0, -.42)); N.zyl((-.064, 0, 0), (.040, 0, 0), .0040, s, 16); N.zyl((.040, 0, 0), (.056, 0, 0), .0040, ch, 16, .0012); N.zyl((-.074, 0, 0), (-.064, 0, 0), .0024, ch, 12); N.box((.036, .0016, .0010), (-.046, 0, .0050), ch, .0004); m.an(N.fertig())
    # fliegende Zettel
    V, F = zettel_netz(0., 0.); Z = []
    for k in range(4):
        N = Netz(f'm09_zettel{k}'); N.add(V, F, papier(), True); o = m.an(N.fertig((UX, UY, 1.17)), bewegt=True); o.shape_key_add(name='Basis'); a = o.shape_key_add(name='auf'); a.data.foreach_set('co', zettel_netz(.016, .0)[0].ravel()); b = o.shape_key_add(name='krumm'); b.data.foreach_set('co', zettel_netz(0., .030, .008)[0].ravel()); b.slider_min = -1.; m.vals += [(a, 'value'), (b, 'value')]; Z.append((o, a, b, k))
    # Licht: tiefe Sonne von links mit Fensterschatten, Himmelslicht aus den hinteren Fenstern, weiches Raumlicht von vorn oben
    G = Netz('m09_gobo'); sp, sz = Vector((-.455, .10, 1.10)), Vector((.12, .62, .26)); ri = (sz - sp).normalized(); L_ = ri.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); L_.translation = sp + ri * .20; G.X = L_; g = M('m09_dunkel', '#0c0d0f', .6); w, h = .150, .230
    for s_ in (-1, 1): G.box((.24, .62, .003), (s_ * (w / 2 + .12), 0, 0), g); G.box((w + .4, .20, .003), (0, s_ * (h / 2 + .10), .004), g)
    for q in (0.,): G.box((.0085, h, .003), (q, 0, 0), g)
    for q in (-.055, .0, .055): G.box((w, .0055, .003), (0, q, 0), g)
    go = m.an(G.fertig()); go.visible_camera = go.visible_glossy = go.visible_diffuse = go.visible_transmission = False
    m.lampe(sp, sz, .004, 185., '#ffca92', art='SPOT', kegel=74., weich=.3)
    m.lampe((0, 1.045, .66), (0, .45, .10), .90, 5., '#fff0dc', .44); m.lampe((.12, .02, .98), (.02, .62, .34), .50, 3.6, '#d3e0f3', .14)
    m.lampe((-.178, .74, 1.05), (UX, UY, TZ), .10, 1.6, '#fff0da')
    def bewegung(t):
        q = s5(1.2, 2.4, t); sk.location.z = TZ + TIEF + HUB * q; sl.value = q
        for o, a, b, k in Z:
            T = TAKT * 4; u = (t + k * TAKT) % T; e = 1 - s5(.7, 2.15, u); ph = 1.9 * k; sw = math.sin(2.55 * u + ph); sg = (-1) ** k
            zz = _bahn(u, zh); o.location = (UX + .055 * e * sw * min(1., u * 1.4) + sg * .012 * s5(3.05, 3.6, u), UY + .030 * e * math.cos(2.55 * u + ph) - .0 + sg * .018 * s5(3.05, 3.6, u), zz)
            fall = s5(3.02, 3.58, u); o.rotation_euler = (1.42 * e + .22 * e * math.cos(2.55 * u + ph + .6) + sg * 1.50 * fall, .30 * e * math.cos(2.55 * u + ph), (.55 * e * (1 if k % 2 else -1)) + .35 * sg * fall)
            a.value = lerp(.10, 1., e); b.value = .55 * e * sw + .10 * fall; s_ = s5(.06, .16, u) * (1 - s5(5.55, 6.15, u)); o.scale = (max(1e-4, s_),) * 3
    m.bewegung = bewegung; bewegung(0.)
    def fahrt(t): k = .5 + .5 * math.tanh((t - 1.6) / 2.6); return (lerp(-.055, .050, k), lerp(-1.18, -1.09, k), lerp(.70, .670, k)), (.014, .58, .505), 43.5
    m.kam['nah'] = fahrt; m.kam['innen'] = lambda t: ((-.01, -.12, .64), (-.01, .9, .46), 43.5); return m
_BK = None
def _bahn(u, zh):
    """Höhe der Zettelmitte: sinkt weich, setzt über dem Schlitz an, gleitet hinein, legt sich auf den Haufen, sinkt langsam ein"""
    global _BK
    if _BK is None or _BK[0] != zh:
        from scipy.interpolate import PchipInterpolator
        _BK = (zh, PchipInterpolator([0, .5, 1.7, 2.25, 2.55, 3.05, 3.55, 4.2, 5.4, 6.4], [1.170, 1.080, .700, DO + ZH / 2 + .016, DO + ZH / 2 - .004, zh + ZH / 2 + .004, zh + .008, zh + .004, zh - .018, zh - .040]))
    return float(_BK[1](u))
