"""Gorro de Papá Noel 3D (terciopelo rojo, ribete y borla de pelo blanco) colocado sobre la cabeza
del oso en coordenadas de píxel del cartel v09. Render con fondo transparente.
Uso: python3 gorro_navidad.py SALIDA.png MUESTRAS
"""
import sys, math, random
import bpy, bmesh, addon_utils
from mathutils import Vector, Matrix

OUT, SPP = sys.argv[1], int(sys.argv[2])
addon_utils.enable("cycles", default_set=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
cd = bpy.data.cameras.new("cam"); cd.lens = 50; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -1.6, 0); cam.rotation_euler = (math.radians(90), 0, 0)
PX = (2 * 1.6 * 18 / 50) / 1350.0
def W(p):   # punto en píxeles (x, y-imagen, profundidad) -> mundo
    return Vector(((p[0] - 540) * PX, p[2] * PX, (675 - p[1]) * PX))
def link(o): sc.collection.objects.link(o); return o
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")

# ---------- materiales ----------
m, nt, out = mat("terciopelo")
b = nt.nodes.new("ShaderNodeBsdfPrincipled")
b.inputs["Base Color"].default_value = (0.45, 0.008, 0.014, 1); b.inputs["Roughness"].default_value = 0.55
b.inputs["Sheen Weight"].default_value = 0.35; b.inputs["Sheen Roughness"].default_value = 0.35
b.inputs["Sheen Tint"].default_value = (1.0, 0.3, 0.3, 1)
tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 900
nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15
nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
nt.links.new(b.outputs[0], out.inputs[0]); M_ROJO = m

m, nt, out = mat("pelo")
b = nt.nodes.new("ShaderNodeBsdfPrincipled")
b.inputs["Base Color"].default_value = (0.90, 0.89, 0.86, 1); b.inputs["Roughness"].default_value = 0.9
b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Sheen Weight"].default_value = 0.8
tc = nt.nodes.new("ShaderNodeTexCoord"); v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 2600
v.feature = "F1"; nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 300; n2.inputs["Detail"].default_value = 10
nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "ADD"
nt.links.new(v.outputs["Distance"], mx.inputs[0]); nt.links.new(n2.outputs["Fac"], mx.inputs[1])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9
nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
nt.links.new(b.outputs[0], out.inputs[0]); M_PELO = m

# ---------- geometría (en píxeles de cartel) ----------
C = Vector((655, 595, 0)); A, B, T = 112, 88, 21
th, el = math.radians(-25), math.radians(14)
u = Vector((math.cos(th), 0, -math.sin(th)))        # dirección del ribete en imagen (x, y-abajo, prof.)
u = Vector((math.cos(th), -math.sin(th), 0))         # (x, y imagen) ; lado derecho más bajo
U = Vector((u.x, u.y, 0))
Wd = Vector((0, -math.sin(el), math.cos(el)))        # profundidad: la parte de atrás del aro se ve más arriba
N = Vector((math.sin(-th), -math.cos(-th), 0))        # eje del gorro (hacia arriba, inclinado a la derecha)
N = Vector((-U.y, U.x, 0)) * -1 if Vector((-U.y, U.x, 0)).y > 0 else Vector((-U.y, U.x, 0))
rnd = random.Random(23)

def ring_pt(phi, r_extra=0.0, scale=1.0):
    return C + U * (A * scale + r_extra) * math.cos(phi) + Wd * (B * scale + r_extra) * math.sin(phi)

# cuerpo: secciones a lo largo de una curva Bézier que sube y cae hacia la derecha
P0, P1, P2, P3 = Vector((655, 595, 0)), Vector((684, 533, 0)), Vector((765, 462, 10)), Vector((866, 518, 0))
def bez(t): return (1-t)**3*P0 + 3*(1-t)**2*t*P1 + 3*(1-t)*t**2*P2 + t**3*P3
bm = bmesh.new(); rows = []
NS, NR = 64, 48
for i in range(NS + 1):
    t = i / NS
    c = bez(t); tg = (bez(min(1, t + 0.01)) - bez(max(0, t - 0.01))).normalized()
    a2 = Wd - tg * Wd.dot(tg); a2.normalize(); a1 = tg.cross(a2).normalized()
    k = (1 - t) ** 0.85
    ra, rb = A * k + 5, B * k + 5
    row = []
    for j in range(NR):
        ph = 2 * math.pi * j / NR
        wr = 1 + 0.06 * math.sin(11 * t * math.pi + 1.7 * math.cos(ph)) * math.sin(math.pi * t) + rnd.uniform(-0.012, 0.012)
        p = c + a1 * ra * wr * math.cos(ph) + a2 * rb * wr * math.sin(ph)
        row.append(bm.verts.new(W(p)))
    rows.append(row)
for i in range(NS):
    for j in range(NR):
        bm.faces.new((rows[i][j], rows[i][(j+1) % NR], rows[i+1][(j+1) % NR], rows[i+1][j]))
me = bpy.data.meshes.new("cuerpo"); bm.to_mesh(me); bm.free()
o = link(bpy.data.objects.new("cuerpo", me)); o.data.materials.append(M_ROJO)
for p in o.data.polygons: p.use_smooth = True

# ribete: tubo de pelo alrededor de la base, con volumen irregular
bm = bmesh.new(); NP, NQ = 120, 20; rows = []
for i in range(NP):
    phi = 2 * math.pi * i / NP
    c = ring_pt(phi); tg = (ring_pt(phi + 0.01) - ring_pt(phi - 0.01)).normalized()
    up = N - tg * N.dot(tg); up.normalize(); rad = tg.cross(up).normalized()
    if rad.dot(c - C) < 0: rad = -rad
    row = []
    for j in range(NQ):
        q = 2 * math.pi * j / NQ
        rr = T * (1 + 0.14 * math.sin(7 * phi + 3 * q) + rnd.uniform(-0.08, 0.08))
        row.append(bm.verts.new(W(c + rad * rr * math.cos(q) + up * rr * 1.05 * math.sin(q))))
    rows.append(row)
for i in range(NP):
    for j in range(NQ):
        bm.faces.new((rows[i][j], rows[i][(j+1) % NQ], rows[(i+1) % NP][(j+1) % NQ], rows[(i+1) % NP][j]))
me = bpy.data.meshes.new("ribete"); bm.to_mesh(me); bm.free()
o = link(bpy.data.objects.new("ribete", me)); o.data.materials.append(M_PELO)
for p in o.data.polygons: p.use_smooth = True

# borla
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=27 * PX)
for vv in bm.verts:
    vv.co += vv.normal * PX * (rnd.uniform(-1.0, 1.0) + 1.2 * math.sin(vv.co.x * 900) * math.sin(vv.co.z * 900))
me = bpy.data.meshes.new("borla"); bm.to_mesh(me); bm.free()
o = link(bpy.data.objects.new("borla", me)); o.location = W(P3 + Vector((8, 10, -10))); o.data.materials.append(M_PELO)
for p in o.data.polygons: p.use_smooth = True

# ---------- luz de estudio parecida a la del oso ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.52, 0.60, 1)
def luz(loc, e, size, col=(1, 1, 1)):
    ld = bpy.data.lights.new("l", "AREA"); ld.energy = e; ld.size = size; ld.color = col
    o = link(bpy.data.objects.new("l", ld)); o.location = loc
    o.rotation_euler = (W(Vector((700, 560, 0))) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
luz((-0.6, -1.4, 0.9), 45, 1.4, (1.0, 0.95, 0.9))
luz((0.8, -1.0, 0.0), 18, 1.2, (0.9, 0.92, 1.0))
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OK", OUT)
