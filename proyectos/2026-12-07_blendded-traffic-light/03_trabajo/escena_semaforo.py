"""Escena fotográfica: cabeza de semáforo urbano de noche, con lluvia.
Uso: python3 escena_semaforo.py SALIDA.png ANCHO ALTO MUESTRAS
"""
import sys, math, random
import bpy, bmesh, addon_utils
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else "render.png"
W = int(sys.argv[2]) if len(sys.argv) > 2 else 540
H = int(sys.argv[3]) if len(sys.argv) > 3 else 675
SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 64
CAPA = len(sys.argv) > 5 and sys.argv[5] == "capa"   # solo primer plano navideño, fondo transparente
random.seed(7)
import os
LENS = float(os.environ.get("LENS", "70")); SHX = float(os.environ.get("SHX", "-0.17")); SHY = float(os.environ.get("SHY", "0"))
RAIN_N = 750
SNOW_N = 110

addon_utils.enable("cycles", default_set=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = False
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_depth = "16"

# ---------- materiales ----------
def nodes_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out

def plastic(name, col, rough, noise_scale=180.0):
    m, nt, out = nodes_mat(name)
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*col, 1)
    # rugosidad irregular (polvo, desgaste) para que no parezca CG limpio
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = noise_scale
    n.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - 0.15; mr.inputs["To Max"].default_value = rough + 0.2
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0005
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m

def led_emitter(name, col, strength):
    """Disco emisor con matriz de LEDs (señal moderna)."""
    m, nt, out = nodes_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    # rejilla escalonada (filas alternas desplazadas)
    pitch = 0.0078
    sx = nt.nodes.new("ShaderNodeMath"); sx.operation = "DIVIDE"; sx.inputs[1].default_value = pitch
    sy = nt.nodes.new("ShaderNodeMath"); sy.operation = "DIVIDE"; sy.inputs[1].default_value = pitch * 0.866
    nt.links.new(sep.outputs["X"], sx.inputs[0]); nt.links.new(sep.outputs["Y"], sy.inputs[0])
    rowf = nt.nodes.new("ShaderNodeMath"); rowf.operation = "FLOOR"; nt.links.new(sy.outputs[0], rowf.inputs[0])
    half = nt.nodes.new("ShaderNodeMath"); half.operation = "MULTIPLY"; half.inputs[1].default_value = 0.5
    nt.links.new(rowf.outputs[0], half.inputs[0])
    off = nt.nodes.new("ShaderNodeMath"); off.operation = "ADD"; nt.links.new(sx.outputs[0], off.inputs[0]); nt.links.new(half.outputs[0], off.inputs[1])
    fx = nt.nodes.new("ShaderNodeMath"); fx.operation = "FRACT"; nt.links.new(off.outputs[0], fx.inputs[0])
    fy = nt.nodes.new("ShaderNodeMath"); fy.operation = "FRACT"; nt.links.new(sy.outputs[0], fy.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(fx.outputs[0], comb.inputs[0]); nt.links.new(fy.outputs[0], comb.inputs[1])
    sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0)
    nt.links.new(comb.outputs[0], sub.inputs[0])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(sub.outputs[0], ln.inputs[0])
    dot = nt.nodes.new("ShaderNodeMapRange")
    dot.inputs["From Min"].default_value = 0.42; dot.inputs["From Max"].default_value = 0.12
    nt.links.new(ln.outputs["Value"], dot.inputs["Value"])
    # variación de brillo entre LEDs + caída hacia el borde
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 60
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nmr = nt.nodes.new("ShaderNodeMapRange"); nmr.inputs["To Min"].default_value = 0.75; nmr.inputs["To Max"].default_value = 1.1
    nt.links.new(noise.outputs["Fac"], nmr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(dot.outputs["Result"], mul.inputs[0]); nt.links.new(nmr.outputs["Result"], mul.inputs[1])
    base = nt.nodes.new("ShaderNodeMath"); base.operation = "ADD"; base.inputs[1].default_value = 0.32
    nt.links.new(mul.outputs[0], base.inputs[0])
    st = nt.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = strength
    nt.links.new(base.outputs[0], st.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    nt.links.new(st.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m

def lens_glass(name, tint):
    m, nt, out = nodes_mat(name)
    g = nt.nodes.new("ShaderNodeBsdfPrincipled")
    g.inputs["Base Color"].default_value = (*tint, 1)
    g.inputs["Transmission Weight"].default_value = 1.0
    g.inputs["Roughness"].default_value = 0.06
    g.inputs["IOR"].default_value = 1.49
    # anillos de Fresnel moldeados en el policarbonato
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"
    wv.rings_direction = "Z"; wv.inputs["Scale"].default_value = 9.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], g.inputs["Normal"])
    nt.links.new(g.outputs[0], out.inputs[0])
    return m

def water(name):
    m, nt, out = nodes_mat(name)
    g = nt.nodes.new("ShaderNodeBsdfPrincipled")
    g.inputs["Base Color"].default_value = (1, 1, 1, 1)
    g.inputs["Transmission Weight"].default_value = 1.0
    g.inputs["Roughness"].default_value = 0.0
    g.inputs["IOR"].default_value = 1.33
    nt.links.new(g.outputs[0], out.inputs[0])
    return m

def emit(name, col, s):
    m, nt, out = nodes_mat(name)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*col, 1); e.inputs["Strength"].default_value = s
    nt.links.new(e.outputs[0], out.inputs[0]); return m

M_BODY = plastic("carcasa", (0.02, 0.021, 0.023), 0.22)
M_VISOR = plastic("visera", (0.012, 0.012, 0.013), 0.4, 260)
M_METAL = plastic("poste", (0.06, 0.062, 0.065), 0.35, 90)
M_WATER = water("agua")

EMIT = {"rojo": 3.6, "ambar": 2.3, "verde": 2.5}
RED = (1.0, 0.018, 0.006); AMB = (1.0, 0.36, 0.015); GRN = (0.02, 1.0, 0.42)

def link(o):
    bpy.context.collection.objects.link(o); return o

def mesh_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me))

# ---------- carcasa ----------
HW, HD, HH = 0.32, 0.24, 1.0          # ancho, fondo, alto (m)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(HW, HD, HH), verts=bm.verts)
body = mesh_obj("carcasa", bm); body.data.materials.append(M_BODY)
bv = body.modifiers.new("bev", "BEVEL"); bv.width = 0.025; bv.segments = 5
for p in body.data.polygons: p.use_smooth = True
body.modifiers.new("ws", "WEIGHTED_NORMAL")

# junta entre módulos (tres cuerpos atornillados)
for z in (-HH/6, HH/6):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(HW + 0.004, HD + 0.004, 0.006), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, z), verts=bm.verts)
    o = mesh_obj("junta", bm); o.data.materials.append(M_VISOR)

LENS_R = 0.105
lens_z = [HH/3, 0.0, -HH/3]
cols = [RED, AMB, GRN]
front_y = -HD/2
visors = []
for z, col, nm in zip(lens_z, cols, ("rojo", "ambar", "verde")):
    # emisor LED
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=LENS_R*0.93, segments=96)
    em = mesh_obj("led_"+nm, bm)
    em.rotation_euler = (math.radians(90), 0, 0)
    em.location = (0, front_y - 0.004, z)
    em.data.materials.append(led_emitter("m_led_"+nm, col, EMIT[nm]))
    # lente exterior (casquete esférico)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=0.32)
    cut = 0.32 - 0.018
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut - 1e-4], context="VERTS")
    lens = mesh_obj("lente_"+nm, bm)
    for p in lens.data.polygons: p.use_smooth = True
    lens.rotation_euler = (math.radians(90), 0, 0)
    lens.scale = (LENS_R/math.sqrt(0.32**2-cut**2),)*2 + (1,)
    lens.location = (0, front_y - 0.006 + cut, z)
    lens.data.materials.append(lens_glass("m_lente_"+nm, tuple(0.25 + 0.75*c for c in col)))
    sol = lens.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.003
    # aro
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=LENS_R+0.004, radius2=LENS_R+0.004, depth=0.03)
    ring = mesh_obj("aro_"+nm, bm); ring.rotation_euler = (math.radians(90), 0, 0)
    ring.location = (0, front_y - 0.012, z); ring.data.materials.append(M_VISOR)
    ring.modifiers.new("s", "SOLIDIFY").thickness = 0.026
    for p in ring.data.polygons: p.use_smooth = True
    # visera: media caña abierta por abajo, algo más larga arriba
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=LENS_R+0.026, radius2=LENS_R+0.032, depth=0.20)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.004], context="VERTS")
    vis = mesh_obj("visera_"+nm, bm)
    for p in vis.data.polygons: p.use_smooth = True
    vis.rotation_euler = (math.radians(90 + 4), 0, 0)
    vis.location = (0, front_y - 0.10, z + 0.004)
    vis.data.materials.append(M_VISOR)
    vis.modifiers.new("s", "SOLIDIFY").thickness = 0.004
    vb = vis.modifiers.new("b", "BEVEL"); vb.width = 0.0015; vb.segments = 2
    visors.append(vis)

# ---------- soporte y poste ----------
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.055, radius2=0.055, depth=6.0)
pole = mesh_obj("poste", bm); pole.location = (0.34, 0.12, -1.6); pole.data.materials.append(M_METAL)
for p in pole.data.polygons: p.use_smooth = True
for z in (0.3,):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.22, 0.05, 0.05), verts=bm.verts)
    o = mesh_obj("brazo", bm); o.location = (0.24, 0.08, z); o.data.materials.append(M_METAL)

# ---------- gotas de lluvia sobre las lentes (la visera protege la mitad superior) ----------
drop_count = 0
for z, nm in zip(lens_z, ("rojo", "ambar", "verde")):
    for k in range(70):
        ang = random.uniform(0, 2*math.pi); rad = LENS_R * math.sqrt(random.uniform(0, 1)) * 0.95
        x, zz = math.cos(ang)*rad, math.sin(ang)*rad
        if zz > LENS_R*0.15 and random.random() < 0.85: continue
        bulge = 0.018 * (1 - (rad/LENS_R)**2)
        r = random.choice([random.uniform(0.0008, 0.002)]*3 + [random.uniform(0.002, 0.0045)])
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=r)
        d = mesh_obj("gota", bm)
        d.scale = (random.uniform(0.85, 1.2), 0.35, random.uniform(1.0, 1.5))
        d.location = (x, front_y - 0.006 - bulge - 0.003 - r*0.2, z + zz)
        d.data.materials.append(M_WATER)
        for p in d.data.polygons: p.use_smooth = True
        drop_count += 1
print("gotas", drop_count)

# ---------- fondo urbano nocturno (bokeh) ----------
# fachada oscura muy lejana para que el negro tenga cuerpo
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60)
o = mesh_obj("fachada", bm); o.rotation_euler = (math.radians(90), 0, 0); o.location = (0, 50, 0)
o.data.materials.append(plastic("fachada_m", (0.02, 0.02, 0.022), 0.8, 2))

# ---------- luz ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.0045, 0.006, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
# farola alta detrás-izquierda: recorta la silueta
ld = bpy.data.lights.new("farola", "AREA"); ld.energy = 260; ld.size = 1.2; ld.color = (1.0, 0.82, 0.62)
lo = link(bpy.data.objects.new("farola", ld)); lo.location = (-2.2, 3.0, 3.2)
lo.rotation_euler = (Vector((0, 0, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
# relleno frío desde la calle (muy débil)
ld2 = bpy.data.lights.new("relleno", "AREA"); ld2.energy = 6; ld2.size = 3; ld2.color = (0.7, 0.8, 1.0)
lo2 = link(bpy.data.objects.new("relleno", ld2)); lo2.location = (-2.5, -3.0, -2.0)
lo2.rotation_euler = (Vector((0, 0, 0)) - lo2.location).to_track_quat("-Z", "Y").to_euler()

# ---------- cámara ----------
cd = bpy.data.cameras.new("cam"); cd.lens = LENS; cd.sensor_width = 36; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
cam = link(bpy.data.objects.new("cam", cd)); sc.camera = cam
cam.location = Vector((-0.95, -2.55, -0.85))
target = Vector((0.0, -0.1, 0.02))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.rotation_euler.y += math.radians(-3.0)   # ligera inclinación (cámara en mano)
cd.shift_x = SHX; cd.shift_y = SHY
cd.dof.use_dof = True
cd.dof.focus_distance = (Vector((0, front_y - 0.1, 0.0)) - cam.location).length
cd.dof.aperture_fstop = 1.4
cd.dof.aperture_blades = 7
cd.dof.aperture_rotation = math.radians(12)


# ---------- elementos colocados en el espacio de cámara ----------
bpy.context.view_layer.update()
CM = cam.matrix_world
H0, CX0, CY0 = 18/70, -0.17*2*18/70, 0.0          # encuadre original (lens 70)
H1 = 18/LENS; CX1, CY1 = SHX*2*H1, SHY*2*H1        # encuadre actual
def cam_point(u, v, d):
    # u, v en coordenadas del encuadre original; se reescalan al encuadre actual
    u = CX1 + (u - CX0) * H1 / H0; v = CY1 + (v - CY0) * H1 / H0
    return CM @ Vector((u*d, v*d, -d))
# farolas de sodio de una calle que se aleja (en diagonal) + ventanas sueltas
bk = []
for i in range(4):
    t = i/3
    bk.append((cam_point(-0.32 + 0.12*t, -0.20 + 0.06*t, 16 + 20*t), (1.0, 0.5, 0.16), 5 - 2*t, 0.24))
for i in range(16):
    warm = random.random() < 0.55
    bk.append((cam_point(random.uniform(-0.34, 0.16), random.uniform(-0.30, 0.30), random.uniform(16, 45)),
               (1.0, 0.66, 0.36) if warm else (0.78, 0.86, 1.0), random.uniform(0.4, 3.0), random.uniform(0.05, 0.16)))
for i,(loc, col, s_, r) in enumerate(bk):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
    o = mesh_obj("bokeh", bm); o.location = loc
    o.data.materials.append(emit("e%d" % i, col, s_))
    o.visible_shadow = False

# ---------- Navidad: alumbrado de calle real ----------
M_BULB = emit("bombilla", (1.0, 0.70, 0.40), 1.0)
def bulb(loc, r, strength, name="bombilla"):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
    o = mesh_obj(name, bm); o.location = loc
    o.data.materials.append(emit("b", (1.0, 0.70, 0.40), strength)); o.visible_shadow = False
    return o
# guirnaldas colgadas de fachada a fachada, a varias profundidades (catenarias)
for (u1, v1, u2, v2, d, sag, n, st) in [(-0.44, 0.30, 0.26, 0.36, 12, 2.2, 21, 2.4),
                                         (-0.42, 0.14, 0.22, 0.22, 20, 3.6, 25, 1.7),
                                         (-0.40, 0.00, 0.20, 0.08, 31, 5.0, 29, 1.3)]:
    p1, p2 = cam_point(u1, v1, d), cam_point(u2, v2, d)
    for k in range(n):
        t = k / (n - 1)
        p = p1.lerp(p2, t) + Vector((0, 0, -sag * 4 * t * (1 - t)))
        bulb(p, 0.028 * d / 11, st * random.uniform(0.75, 1.15))
# tira de microluces enrollada al poste
px, py = 0.34, 0.12
z = -1.6; a = 0.0
while z < 0.62:
    a += 0.26; z += 0.0105 + random.uniform(-0.002, 0.002)
    if random.random() < 0.12: continue
    bulb(Vector((px + math.cos(a)*0.062, py + math.sin(a)*0.062, z)), 0.0038, 9 * random.uniform(0.6, 1.2))

# lluvia: trazos finos (exposición ~1/50 s), iluminados por farola y semáforo
m, nt, out = nodes_mat("lluvia")
g = nt.nodes.new("ShaderNodeBsdfPrincipled")
g.inputs["Base Color"].default_value = (0.9, 0.92, 0.95, 1); g.inputs["Roughness"].default_value = 0.15
g.inputs["Transmission Weight"].default_value = 0.85; g.inputs["IOR"].default_value = 1.33
nt.links.new(g.outputs[0], out.inputs[0]); M_RAIN = m
wind = Vector((0.12, 0.0, -1.0)).normalized()
for i in range(RAIN_N):
    d = random.uniform(0.9, 5.0)
    loc = cam_point(random.uniform(-0.32, 0.14), random.uniform(-0.30, 0.30), d)
    L = random.uniform(0.05, 0.14)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0006, radius2=0.0006, depth=L)
    o = mesh_obj("lluvia", bm); o.location = loc
    o.rotation_euler = wind.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(M_RAIN); o.visible_shadow = False

# ---------- capa de primer plano navideño (render aparte, misma cámara y luz) ----------
if CAPA:
    rng = random.Random(1223)
    escena = list(sc.objects)
    from mathutils import Matrix
    M_FIR = plastic("abeto", (0.010, 0.030, 0.014), 0.38, 400)
    def fir_branch(p0, p1, needle_len, density, seed):
        r = random.Random(seed)
        bm = bmesh.new()
        axis = (p1 - p0); L = axis.length; ax = axis.normalized()
        # tallo
        mtx = Matrix.Translation((p0 + p1) / 2) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0028, radius2=0.0012, depth=L, matrix=mtx)
        # base ortonormal
        side = ax.cross(Vector((0, 0, 1))).normalized(); up = ax.cross(side).normalized()
        n = int(L * density)
        for i in range(n):
            t = i / n
            c = p0 + axis * t
            ln = needle_len * (0.75 + 0.25 * min(1, (1 - t) * 4)) * r.uniform(0.85, 1.1)
            for k in range(4):
                # abeto: agujas planas en dos filas laterales, algo levantadas, inclinadas hacia la punta
                a = r.choice((0.0, math.pi)) + r.gauss(0, 0.28) + (0.25 if k % 2 else -0.05)
                ang = math.radians(r.uniform(62, 78))
                d = (side * math.cos(a) + up * math.sin(a)) * math.sin(ang) + ax * math.cos(ang)
                d.normalize()
                ctr = c + d * ln / 2
                m = Matrix.Translation(ctr) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
                bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.0013, radius2=0.0003, depth=ln, matrix=m)
        o = mesh_obj("abeto", bm); o.data.materials.append(M_FIR)
        return o
    # (rama de abeto en primer plano probada y descartada: a f/1.4 se lee como mancha, no como abeto)
    # microluces navideñas a 4-7 m (bokeh pequeño): tira cálida arriba a la derecha y cortina en el borde izquierdo
    def tira(p1, p2, sag, n, col, st, r, name):
        for k in range(n):
            t = k / (n - 1)
            p = p1.lerp(p2, t) + Vector((0, 0, -sag * 4 * t * (1 - t)))
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=r)
            o = mesh_obj(name, bm); o.location = p
            o.data.materials.append(emit("mf", col, st * rng.uniform(0.6, 1.2))); o.visible_shadow = False
    ORO, PLATA = (1.0, 0.66, 0.34), (0.82, 0.89, 1.0)
    tira(cam_point(-0.06, 0.262, 5.5), cam_point(0.20, 0.222, 5.5), 0.22, 12, ORO, 42, 0.009, "tira_oro")
    tira(cam_point(-0.02, 0.215, 6.8), cam_point(0.20, 0.178, 6.8), 0.18, 11, PLATA, 18, 0.009, "tira_plata")
    for j, uu in enumerate((-0.300, -0.288, -0.276)):     # cortina vertical, tres hilos
        tira(cam_point(uu, 0.27 - j*0.02, 6.0 + j*0.6), cam_point(uu + 0.002, -0.27, 6.0 + j*0.6), 0.0, 11, ORO if j != 1 else PLATA, 9, 0.009, "cortina")
    # v05: rama de abeto retirada (se leía ambigua y competía con la guirnalda cercana)
    if False:
        d0 = 2.72
        A = cam_point(0.128, 0.285, d0); B = cam_point(0.030, 0.222, d0 - 0.03)
        fir_branch(A, B, 0.026, 1300, 11)
        for (t, du, dv, ln, sd) in [(0.12, -0.02, -0.06, 0.13, 12), (0.24, 0.02, 0.07, 0.12, 13), (0.38, -0.025, -0.05, 0.11, 14), (0.5, 0.02, 0.06, 0.1, 15), (0.64, -0.02, -0.05, 0.08, 16), (0.78, 0.015, 0.05, 0.06, 17)]:
            P = A.lerp(B, t); Q = P + (cam_point(0.10 + du, 0.27 + dv, d0) - cam_point(0.10, 0.27, d0)).normalized() * ln
            fir_branch(P, Q, 0.022, 1300, sd)
        lb = bpy.data.lights.new("contra_rama", "POINT"); lb.energy = 5.0; lb.shadow_soft_size = 0.08; lb.color = (1.0, 0.72, 0.42)
        lob = link(bpy.data.objects.new("contra_rama", lb)); lob.location = cam_point(0.07, 0.27, d0 + 0.30)
        for k in range(5):   # microluces sobre la rama (nítidas: destellos dorados)
            P = A.lerp(B, 0.12 + k * 0.19) + Vector((rng.uniform(-0.012, 0.012), rng.uniform(-0.012, 0.012), rng.uniform(-0.01, 0.01)))
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.0026)
            o = mesh_obj("microluz_rama", bm); o.location = P
            o.data.materials.append(emit("mr", (1.0, 0.72, 0.42), 22)); o.visible_shadow = False
    # algunos copos (aguanieve de diciembre): pocos, la mayoría desenfocados
    m, nt, out = nodes_mat("nieve")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (0.92, 0.94, 0.97, 1)
    b.inputs["Roughness"].default_value = 0.6
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (0.95, 0.96, 1.0, 1)
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.55
    nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    for i in range(SNOW_N + 40):
        if i < SNOW_N:
            u = rng.uniform(-0.29, 0.115); v = rng.uniform(-0.25, 0.25)
            d = rng.choice([rng.uniform(0.8, 1.6), rng.uniform(1.6, 3.4), rng.uniform(1.6, 3.4)])
        else:   # delante de las lentes: se tiñen de rojo, ámbar y verde
            u = rng.uniform(-0.06, 0.0); v = rng.uniform(-0.20, 0.17); d = rng.uniform(2.1, 2.5)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rng.uniform(0.0018, 0.0034))
        o = mesh_obj("copo", bm); o.location = cam_point(u, v, d)
        o.scale = (1, rng.uniform(0.5, 1), rng.uniform(0.6, 1)); o.rotation_euler = (rng.random()*3, rng.random()*3, 0)
        o.data.materials.append(m)
    # v05 · guirnalda muy cerca del objetivo (discos cálidos grandes) en la franja superior derecha
    rng5 = random.Random(2412)      # generador propio: no altera nieve ni abeto ya aprobados
    p1, p2 = cam_point(0.000, 0.262, 1.0), cam_point(0.150, 0.215, 1.0)
    for k in range(5):
        t = k / 4
        p = p1.lerp(p2, t) + Vector((0, 0, -0.03 * 4 * t * (1 - t)))
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.0065)
        o = mesh_obj("guirnalda_cerca", bm); o.location = p
        o.data.materials.append(emit("gc", (1.0, 0.40, 0.10), 3.0 * rng5.uniform(0.8, 1.15))); o.visible_shadow = False
        o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False; o.visible_volume_scatter = False
    # v05 · destellos dorados sueltos cerca del plano de foco (pequeños, entre texto y semáforo)
    for k in range(16):
        u = rng5.uniform(-0.15, -0.05); v = rng5.uniform(-0.22, 0.22); d = rng5.uniform(3.4, 4.6)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=0.004)
        o = mesh_obj("destello_oro", bm); o.location = cam_point(u, v, d)
        o.data.materials.append(emit("do", (1.0, 0.45, 0.12), 9 * rng5.uniform(0.5, 1.1))); o.visible_shadow = False
        o.visible_diffuse = False; o.visible_glossy = False
    for o in escena:
        if o.type == "MESH":
            if o.name.startswith(("bokeh", "bombilla", "lluvia", "fachada")) or o.data.materials and o.data.materials[0].name.startswith(("e", "b")) and o.name.startswith("bokeh"):
                o.visible_camera = False          # luces de fondo ya presentes en la foto
            else:
                o.is_holdout = True               # semáforo, poste, viseras... tapan lo nuevo
    # capa de luz sobre negro: se suma a la foto en modo trama (screen), como una doble exposición
    sc.render.film_transparent = False
    sc.render.image_settings.color_mode = "RGB"

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OK", OUT)
