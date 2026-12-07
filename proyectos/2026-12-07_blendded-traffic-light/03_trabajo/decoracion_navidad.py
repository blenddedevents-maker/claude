"""Bodegón navideño para las esquinas del cartel: ramas de abeto con escarcha y nieve,
bolas roja / dorada / plateada (los colores del semáforo) y microluces cálidas.
Se renderiza con fondo transparente al tamaño del cartel y se compone sobre la foto.
Uso: python3 decoracion_navidad.py SALIDA.png ANCHO ALTO MUESTRAS
"""
import sys, math, random
import bpy, bmesh, addon_utils
from mathutils import Vector, Matrix

OUT = sys.argv[1]; W = int(sys.argv[2]); H = int(sys.argv[3]); SPP = int(sys.argv[4])
addon_utils.enable("cycles", default_set=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "16"

# ---------- cámara: plano y=0 = plano del cartel ----------
cd = bpy.data.cameras.new("cam"); cd.lens = 50; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -1.6, 0); cam.rotation_euler = (math.radians(90), 0, 0)
cd.dof.use_dof = True; cd.dof.focus_distance = 1.6; cd.dof.aperture_fstop = 5.6
PX = (2 * 1.6 * 18 / 50) / 1350.0          # metros por píxel de cartel en el plano y=0
def P(px, py, depth=0.0):
    """Punto del cartel (píxeles 1080x1350) -> mundo, con profundidad (+ = más lejos)."""
    s = (1.6 + depth) / 1.6
    return Vector(((px - 540) * PX * s, depth, (675 - py) * PX * s))

def link(o): sc.collection.objects.link(o); return o
def mesh_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me))
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")

# ---------- materiales ----------
def m_aguja():
    m, nt, out = mat("aguja")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    oi = nt.nodes.new("ShaderNodeObjectInfo")      # variación por rama
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 18
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.016, 0.050, 0.022, 1)
    ramp.color_ramp.elements[1].color = (0.050, 0.130, 0.050, 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    b.inputs["Subsurface Weight"].default_value = 0.0
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (0.03, 0.12, 0.03, 1)
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.12
    nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0]); return m
def m_simple(name, col, rough, metal=0.0, sss=0.0, coat=0.0):
    m, nt, out = mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Coat Weight"].default_value = coat
    nt.links.new(b.outputs[0], out.inputs[0]); return m
def m_emit(name, col, s):
    m, nt, out = mat(name)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*col, 1); e.inputs["Strength"].default_value = s
    nt.links.new(e.outputs[0], out.inputs[0]); return m
def m_bola_mate(name, col):
    """Bola de cristal lacado mate/satinado con micro-purpurina (acabado típico)."""
    m, nt, out = mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 900
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.18; mr.inputs["To Max"].default_value = 0.42
    nt.links.new(v.outputs["Distance"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.08
    nt.links.new(b.outputs[0], out.inputs[0]); return m

M_AGUJA = m_aguja()
M_TALLO = m_simple("tallo", (0.06, 0.035, 0.02), 0.7)
M_NIEVE = m_simple("nieve", (0.92, 0.94, 0.97), 0.55, sss=0.6)
M_ESCARCHA = m_simple("escarcha", (0.85, 0.9, 0.96), 0.25, sss=0.3)
M_ROJA = m_bola_mate("bola_roja", (0.62, 0.012, 0.010))
M_ORO = m_simple("bola_oro", (1.0, 0.72, 0.36), 0.24, metal=1.0, coat=0.3)
if __import__("os").environ.get("MODO", "") == "v08":   # fondo claro: oro más saturado para que no vire a rosa
    M_ORO = m_simple("bola_oro", (1.0, 0.55, 0.12), 0.20, metal=1.0, coat=0.3)
M_PLATA = m_simple("bola_plata", (0.92, 0.93, 0.95), 0.18, metal=1.0)
M_CAPUCHON = m_simple("capuchon", (0.85, 0.66, 0.36), 0.3, metal=1.0)
M_CABLE = m_simple("cable", (0.02, 0.05, 0.02), 0.5)
M_BOMBILLA = m_emit("bombilla", (1.0, 0.42, 0.10), 1.6)

# ---------- generador de rama de abeto (Nordmann: agujas planas, densas, en cepillo) ----------
def rama(p0, p1, seed, needle=0.022, twig_every=0.05, depth_level=0, bend=0.06):
    r = random.Random(seed)
    bm = bmesh.new()
    axis = p1 - p0; L = axis.length; ax = axis.normalized()
    side = ax.cross(Vector((0, 1, 0)))
    if side.length < 1e-3: side = ax.cross(Vector((1, 0, 0)))
    side.normalize(); up = side.cross(ax).normalized()
    def curve(t):   # ligera curvatura natural (la punta cae)
        return p0 + axis * t - up * (bend * L * t * t) * 0.0 + Vector((0, 0, -bend * L * t * t))
    # tallo
    nseg = 12
    for i in range(nseg):
        a, b = curve(i / nseg), curve((i + 1) / nseg)
        d = (b - a); mtx = Matrix.Translation((a + b) / 2) @ d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        rad = 0.0035 * (1 - 0.7 * i / nseg) * (0.7 if depth_level else 1)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=rad, radius2=rad * 0.9, depth=d.length, matrix=mtx)
    # agujas
    n = int(L / 0.0022)
    for i in range(n):
        t = i / n
        c = curve(t); tang = (curve(min(1, t + 0.01)) - curve(max(0, t - 0.01))).normalized()
        sd = tang.cross(Vector((0, 1, 0)))
        if sd.length < 1e-3: sd = tang.cross(Vector((1, 0, 0)))
        sd.normalize(); upv = sd.cross(tang).normalized()
        ln = needle * (0.55 + 0.45 * min(1, (1 - t) * 5)) * r.uniform(0.85, 1.12)
        for k in range(6):
            # dos filas laterales y una "cresta" superior, ninguna hacia abajo (envés)
            base = r.choice((0.0, math.pi, 0.0, math.pi, math.pi * 0.5, math.pi * 0.5))
            a = base + r.gauss(0, 0.32)
            ang = math.radians(r.uniform(55, 75))
            d = (sd * math.cos(a) + upv * math.sin(a) * 0.8 + Vector((0, -0.25, 0))) * math.sin(ang) + tang * math.cos(ang)
            d.normalize()
            ctr = c + d * ln / 2
            mt = Matrix.Translation(ctr) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1.0, 0.45, 1.0, 1.0))
            bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.00085, radius2=0.00012, depth=ln, matrix=mt)
    o = mesh_obj("abeto", bm); o.data.materials.append(M_AGUJA)
    for p in o.data.polygons: p.use_smooth = True
    # ramitas secundarias
    if depth_level == 0:
        tt = 0.12
        k = 0
        while tt < 0.86:
            c = curve(tt)
            sgn = 1 if k % 2 == 0 else -1
            tang = (curve(tt + 0.01) - curve(tt - 0.01)).normalized()
            sd = tang.cross(Vector((0, 1, 0))).normalized()
            dirv = (tang * 0.75 + sd * sgn * 0.65 + Vector((0, -0.12, 0))).normalized()
            ln = L * 0.42 * (1 - tt * 0.75) * r.uniform(0.85, 1.1)
            rama(c, c + dirv * ln, seed * 31 + k, needle * 0.92, depth_level=1, bend=bend * 0.6)
            tt += twig_every / L * r.uniform(0.8, 1.2); k += 1
    return curve

def nieve_sobre(curve, n, seed, size=0.008):
    """Grumos de nieve y escarcha apoyados en la parte superior de la rama."""
    r = random.Random(seed)
    for i in range(n):
        t = r.uniform(0.05, 0.9)
        c = curve(t) + Vector((r.uniform(-0.02, 0.02), r.uniform(-0.02, 0.01), r.uniform(0.001, 0.007)))
        sz = size * r.uniform(0.35, 0.9)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=sz)
        ph = [r.uniform(0, 6.28) for _ in range(3)]
        for v in bm.verts:   # superficie grumosa (no esfera perfecta)
            n_ = math.sin(v.co.x / sz * 3.1 + ph[0]) * math.sin(v.co.y / sz * 2.7 + ph[1]) * math.sin(v.co.z / sz * 3.3 + ph[2])
            v.co += v.normal * (n_ * 0.35 + r.uniform(-0.12, 0.12)) * sz
        o = mesh_obj("nieve", bm); o.location = c
        o.scale = (r.uniform(0.9, 1.4), r.uniform(0.8, 1.2), r.uniform(0.6, 0.85))
        o.rotation_euler = (r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0, 3.14))
        o.data.materials.append(M_NIEVE)
        for p in o.data.polygons: p.use_smooth = True
    # escarcha: cristales diminutos dispersos
    for i in range(n * 10):
        t = r.uniform(0.0, 1.0)
        c = curve(t) + Vector((r.uniform(-0.03, 0.03), r.uniform(-0.03, 0.0), r.uniform(-0.01, 0.02)))
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r.uniform(0.0007, 0.0016))
        o = mesh_obj("escarcha", bm); o.location = c; o.data.materials.append(M_ESCARCHA)

def bola(pc, radius, material, hang_to=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=radius)
    o = mesh_obj("bola", bm); o.location = pc; o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    # capuchón metálico y cordón
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=radius * 0.24, radius2=radius * 0.22, depth=radius * 0.22)
    c = mesh_obj("capuchon", bm); c.location = pc + Vector((0, 0, radius * 1.02)); c.data.materials.append(M_CAPUCHON)
    for p in c.data.polygons: p.use_smooth = True
    if hang_to is not None:
        a = pc + Vector((0, 0, radius * 1.1)); d = hang_to - a
        mtx = Matrix.Translation((a + hang_to) / 2) @ d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0006, radius2=0.0006, depth=d.length, matrix=mtx)
        mesh_obj("cordon", bm).data.materials.append(M_CAPUCHON)

def guirnalda(points, n, seed):
    """Cable de microluces cálidas siguiendo una polilínea."""
    r = random.Random(seed)
    segs = list(zip(points[:-1], points[1:]))
    total = sum((b - a).length for a, b in segs)
    for i in range(n):
        dist = total * (i + 0.5) / n; acc = 0
        for a, b in segs:
            l = (b - a).length
            if acc + l >= dist:
                p = a.lerp(b, (dist - acc) / l); break
            acc += l
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.0032)
        o = mesh_obj("bombilla", bm); o.location = p + Vector((0, -0.004, 0))
        o.scale = (1, 1, 1.4); o.data.materials.append(M_BOMBILLA)
    for a, b in segs:
        d = b - a; mtx = Matrix.Translation((a + b) / 2) @ d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0007, radius2=0.0007, depth=d.length, matrix=mtx)
        mesh_obj("cable", bm).data.materials.append(M_CABLE)

# =================== COMPOSICIÓN DE ESQUINAS (coordenadas en píxeles del cartel) ===================
import os
DY_SUP = int(os.environ.get("DY_SUP", "0"))        # desplaza el grupo superior (px)
ESPEJO = os.environ.get("ESPEJO_SUP", "0") == "1"  # repite el grupo superior en la esquina izquierda
def _grupo_sup(P):
    # Arriba derecha: dos ramas que entran desde el borde, por encima del semáforo
    c1 = rama(P(1150, -40, 0.06), P(790, 70, 0.0), 1, needle=0.024, bend=0.05)
    c2 = rama(P(1130, 120, 0.10), P(905, 175, 0.04), 2, needle=0.022, bend=0.08)
    c3 = rama(P(905, -60, 0.12), P(840, 40, 0.08), 3, needle=0.020, bend=0.0)
    nieve_sobre(c1, 40, 11); nieve_sobre(c2, 26, 12); nieve_sobre(c3, 12, 13)
    bola(P(905, 120, -0.03), 0.040, M_ROJA, hang_to=P(905, 60, 0.0))
    bola(P(1000, 165, -0.01), 0.031, M_ORO, hang_to=P(995, 120, 0.02))
    bola(P(820, 100, 0.0), 0.022, M_PLATA, hang_to=P(825, 62, 0.0))
    guirnalda([P(1090, 20, -0.04), P(990, 80, -0.05), P(880, 70, -0.05), P(800, 95, -0.03)], 14, 21)

_P = P
_grupo_sup(lambda px, py, d=0.0: _P(px, py + DY_SUP, d))
if ESPEJO:
    M_ROJA, M_ORO = M_ORO, M_ROJA          # la esquina izquierda no repite la misma combinación
    _grupo_sup(lambda px, py, d=0.0: _P(1080 - px + 55, py + DY_SUP + 5, d + 0.02))
    M_ROJA, M_ORO = M_ORO, M_ROJA

MODO = os.environ.get("MODO", "")
BX, BY = int(os.environ.get("BX", "720")), int(os.environ.get("BY", "1280"))   # posición de las tres bolas (v08)
if MODO == "v08":
    # ---- v08 (base: cartel del usuario) ----
    M_VERDE = m_bola_mate("bola_verde", (0.015, 0.30, 0.08))
    # laterales a media altura: ramas que entran desde los bordes, por fuera de los semáforos
    for (x0, y0, x1, y1, sd, flip) in [(-120, 520, 205, 610, 71, False), (-120, 700, 150, 660, 72, False),
                                       (1200, 540, 875, 625, 73, True), (1200, 720, 930, 680, 74, True)]:
        cc = rama(P(x0, y0, 0.06), P(x1, y1, 0.0), sd, needle=0.026, bend=0.04)
        nieve_sobre(cc, 22, sd + 100)
    bola(P(150, 680, -0.03), 0.034, M_ROJA, hang_to=P(150, 615, 0.0))
    bola(P(75, 735, 0.0), 0.026, M_PLATA, hang_to=P(75, 665, 0.0))
    bola(P(930, 700, -0.03), 0.034, M_ORO, hang_to=P(930, 630, 0.0))
    bola(P(1015, 760, 0.0), 0.026, M_ROJA, hang_to=P(1015, 690, 0.0))
    guirnalda([P(-20, 560, -0.05), P(90, 600, -0.06), P(200, 615, -0.05)], 8, 81)
    guirnalda([P(1100, 580, -0.05), P(990, 615, -0.06), P(880, 628, -0.05)], 8, 82)
    # los tres puntos del cartel original pasan a ser tres bolas: roja, dorada y verde
    bola(P(BX, BY, -0.05), 0.0205, M_ROJA)
    bola(P(BX + 52, BY + 14, -0.05), 0.0205, M_ORO)
    bola(P(BX + 104, BY, -0.05), 0.0205, M_VERDE)
    # relleno de las dos esquinas superiores
    for i, (ex, ey, sd) in enumerate([(1000, 10, 61), (1060, 90, 62)]):
        cc = rama(P(1180, -60, 0.08 + 0.02 * i), P(ex, ey - 20, 0.03), sd, needle=0.024, bend=0.0)
        nieve_sobre(cc, 8, sd + 100)
        cc = rama(P(-100, -60, 0.08 + 0.02 * i), P(1080 - ex, ey - 20, 0.03), sd + 5, needle=0.024, bend=0.0)
        nieve_sobre(cc, 8, sd + 105)
else:
    # ---- v06/v07: esquinas inferiores y borde derecho ----
    c4 = rama(P(1180, 1460, 0.06), P(905, 1318, 0.0), 4, needle=0.026, bend=-0.03)
    c5 = rama(P(1180, 1460, 0.09), P(1075, 1185, 0.04), 5, needle=0.024, bend=0.02)
    c7 = rama(P(1180, 1460, 0.12), P(990, 1290, 0.06), 7, needle=0.024, bend=0.0)
    nieve_sobre(c4, 30, 14); nieve_sobre(c5, 16, 15); nieve_sobre(c7, 16, 17)
    bola(P(1035, 1318, -0.04), 0.036, M_ROJA)
    bola(P(948, 1336, 0.0), 0.024, M_PLATA)
    bola(P(1072, 1250, 0.02), 0.022, M_ORO)
    guirnalda([P(1100, 1300, -0.05), P(1010, 1290, -0.06), P(915, 1325, -0.05)], 8, 22)
    c6 = rama(P(-110, 1470, 0.06), P(175, 1325, 0.0), 6, needle=0.024, bend=-0.02)
    c8 = rama(P(-110, 1470, 0.10), P(30, 1250, 0.04), 8, needle=0.022, bend=0.02)
    nieve_sobre(c6, 20, 16); nieve_sobre(c8, 12, 18)
    bola(P(22, 1322, -0.03), 0.030, M_ORO)
    bola(P(112, 1338, 0.0), 0.020, M_ROJA)
    for i, (ex, ey, sd) in enumerate([(1010, 1340, 41), (1120, 1290, 42), (960, 1370, 43), (1060, 1380, 44)]):
        cc = rama(P(1170, 1440, 0.05 + 0.02 * i), P(ex, ey, 0.01 * i), sd, needle=0.024, bend=0.0)
        nieve_sobre(cc, 8, sd + 100)
    for i, (ex, ey, sd) in enumerate([(120, 1360, 51), (-10, 1300, 52), (190, 1385, 53)]):
        cc = rama(P(-90, 1450, 0.05 + 0.02 * i), P(ex, ey, 0.01 * i), sd, needle=0.024, bend=0.0)
        nieve_sobre(cc, 8, sd + 100)
    for i, (ex, ey, sd) in enumerate([(1000, 10, 61), (1060, 90, 62)]):
        cc = rama(P(1180, -60, 0.08 + 0.02 * i), P(ex, ey, 0.03), sd, needle=0.024, bend=0.0)
        nieve_sobre(cc, 8, sd + 100)
    c9 = rama(P(1200, 1150, 0.06), P(930, 1205, 0.0), 9, needle=0.026, bend=0.05)
    c10 = rama(P(1200, 1215, 0.10), P(1060, 1185, 0.05), 10, needle=0.022, bend=0.02)
    nieve_sobre(c9, 26, 19); nieve_sobre(c10, 12, 20)
    bola(P(985, 1215, -0.03), 0.028, M_ROJA, hang_to=P(985, 1170, 0.0))
    guirnalda([P(1090, 1150, -0.05), P(1000, 1185, -0.06), P(930, 1180, -0.05)], 7, 23)

# =================== LUZ (coherente con la foto) ===================
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
wn = w.node_tree; bgn = wn.nodes["Background"]
tcw = wn.nodes.new("ShaderNodeTexCoord")
vor = wn.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 7.0
wn.links.new(tcw.outputs["Generated"], vor.inputs["Vector"])
spot = wn.nodes.new("ShaderNodeMapRange"); spot.inputs["From Min"].default_value = 0.16; spot.inputs["From Max"].default_value = 0.06
wn.links.new(vor.outputs["Distance"], spot.inputs["Value"])
mixc = wn.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
mixc.inputs["A"].default_value = (0.012, 0.012, 0.016, 1); mixc.inputs["B"].default_value = (2.2, 1.25, 0.55, 1)
if MODO == "v08":   # fondo claro (lila): entorno de estudio luminoso para reflejos y relleno
    mixc.inputs["A"].default_value = (0.42, 0.38, 0.50, 1); mixc.inputs["B"].default_value = (1.6, 1.3, 1.1, 1)
wn.links.new(spot.outputs["Result"], mixc.inputs["Factor"])
wn.links.new(mixc.outputs["Result"], bgn.inputs["Color"])
bgn.inputs["Strength"].default_value = 1.0
def luz(name, kind, loc, col, e, size=0.3, target=Vector((0, 0, 0))):
    ld = bpy.data.lights.new(name, kind); ld.energy = e; ld.color = col
    if kind == "AREA": ld.size = size
    else: ld.shadow_soft_size = size
    o = link(bpy.data.objects.new(name, ld)); o.location = loc
    o.rotation_euler = (target - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
# luz cálida general de las guirnaldas de la calle (desde delante-izquierda)
luz("calida", "AREA", (-0.8, -1.2, 0.4), (1.0, 0.72, 0.45), 90, 1.0)
# contraluz frío alto (farola) que perfila agujas y nieve
luz("contra", "AREA", (0.3, 0.8, 1.4), (0.85, 0.9, 1.0), 160, 1.2)
# relleno cálido suave en cada esquina (bombillas fuera de cuadro)
for px, py in ((960, 60), (1000, 1330), (60, 1330)):
    luz("rell", "POINT", tuple(P(px, py, -0.35)), (1.0, 0.7, 0.42), 9, 0.15)
# reflejo rojo del semáforo sobre las ramas de arriba, verde sobre las de abajo
luz("rojo", "POINT", tuple(P(820, 330, -0.2)), (1.0, 0.05, 0.02), 25, 0.1)
luz("verde", "POINT", tuple(P(820, 1050, -0.2)), (0.05, 1.0, 0.35), 25, 0.1)
# "softboxes" invisibles para que las bolas tengan reflejos de estudio nocturno
for loc, col, s in [((-0.6, -1.0, 0.8), (1.0, 0.75, 0.5), 3.0), ((0.9, -0.8, -0.2), (0.7, 0.8, 1.0), 1.5)]:
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.25)
    o = mesh_obj("softbox", bm); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(m_emit("sb", col, s)); o.visible_camera = False

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OK", OUT)
