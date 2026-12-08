# Blender (bpy): logo "MARC PADILLA" extruido en 3D, rojo metálico, render con alpha.
# Uso: python3 logo3d.py <svg> <salida.png> <ancho> <alto> <samples>
import sys, math, bpy, addon_utils
svg, out, W, H, SPP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
addon_utils.enable("cycles"); addon_utils.enable("io_curve_svg")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

bpy.ops.import_curve.svg(filepath=svg)
curves = [o for o in sc.objects if o.type == "CURVE"]
for c in curves:
    c.select_set(True)
bpy.context.view_layer.objects.active = curves[0]
if len(curves) > 1:
    bpy.ops.object.join()
logo = bpy.context.view_layer.objects.active
logo.data.dimensions = "2D"
logo.data.fill_mode = "BOTH"
bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
logo.location = (0, 0, 0)
s = 10.0 / logo.dimensions.x          # 10 unidades de ancho
logo.scale = (s, s, s)
logo.data.extrude = 0.045 / s
logo.data.bevel_depth = 0.018 / s
logo.data.bevel_resolution = 4
logo.rotation_euler = (math.radians(90), 0, 0)   # de pie, mirando a -Y

# Material: rojo lacado/metálico con bisel brillante
m = bpy.data.materials.new("rojo_cromo"); m.use_nodes = True
bsdf = m.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.75, 0.02, 0.01, 1)
bsdf.inputs["Metallic"].default_value = 0.85
bsdf.inputs["Roughness"].default_value = 0.22
bsdf.inputs["Coat Weight"].default_value = 1.0
bsdf.inputs["Coat Roughness"].default_value = 0.05
logo.data.materials.clear(); logo.data.materials.append(m)

# Cámara ligeramente por debajo -> se ven los cantos
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 50
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam)
cam.location = (0, -17.5, -0.9)
cam.rotation_euler = (math.radians(93), 0, 0)
sc.camera = cam

def luz(nombre, tipo, loc, energia, color, size=1.0, rot=(0, 0, 0)):
    d = bpy.data.lights.new(nombre, tipo); d.energy = energia; d.color = color
    if tipo == "AREA": d.size = size
    o = bpy.data.objects.new(nombre, d); o.location = loc; o.rotation_euler = rot
    sc.collection.objects.link(o)

luz("key", "AREA", (-4, -6, 5), 2500, (1, 0.85, 0.8), 4, (math.radians(50), 0, math.radians(-30)))
luz("rim", "AREA", (5, 3, 4), 3000, (1, 0.25, 0.1), 3, (math.radians(-40), 0, math.radians(140)))
luz("bajo", "AREA", (0, -5, -4), 900, (1, 0.4, 0.2), 6, (math.radians(140), 0, 0))
luz("tira", "AREA", (0, -8, 2.2), 1500, (1, 1, 1), 0.3, (math.radians(75), 0, 0))

# Entorno: estudio oscuro rojizo para que el metal refleje algo
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.02, 0.01, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
