"""المشهد التجريبي 1: ساعة الجد على مكتب قديم ليلاً.
blender -b -P scenes/watch.py -- still 40 out/a.jpg [نسبة الدقة] [العينات]   |   -- anim out/f_ """
import bpy, sys, math, pathlib, random, time
from mathutils import Vector, Euler
R = pathlib.Path(__file__).resolve().parents[1]; A = sys.argv[sys.argv.index("--") + 1:]
FPS, N = 24, 192
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
def bring(name, loc, rot=(0, 0, 0), scale=1, lay=False, pick=None):
    """يجلب مجسماً ويضعه: مركزه فوق النقطة، وأسفله عليها تماماً."""
    with bpy.data.libraries.load(str(R / "assets" / name / (name + ".blend"))) as (a, b): b.objects = [o for o in a.objects]
    O = [o for o in b.objects if o and o.type in ("MESH", "EMPTY")]; O = [o for o in O if not o.name.endswith(("_LOD1", "_LOD2"))]
    if pick: O = [o for o in O if pick(o.name)]
    e = bpy.data.objects.new(name, None); C.objects.link(e)
    for o in O: C.objects.link(o)
    for o in O:
        if not o.parent or o.parent not in O: o.parent = e
    e.rotation_euler = Euler([math.radians(q) for q in rot]); e.scale = (scale,) * 3; bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in O if o.type == "MESH" for c in (v.co for v in o.data.vertices)]
    lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)])
    e.location = Vector(loc) - Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)); print("ASSET", name, [round(q, 3) for q in hi - lo], [o.name for o in O][:9]); return e, O
def book(i, loc, turn, scale=1):
    """كتاب واحد ممدد: أرق أضلاعه للأعلى."""
    n = f"book_encyclopedia_set_01_book{i:02d}"
    with bpy.data.libraries.load(str(R / "assets/book_encyclopedia_set_01/book_encyclopedia_set_01.blend")) as (a, b): b.objects = [n if n in a.objects else [q for q in a.objects if "book" in q][i % 20]]
    o = b.objects[0]; C.objects.link(o); o.parent = None; o.matrix_world.identity(); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (scale,) * 3; bpy.context.view_layer.update()
    d = list(o.dimensions); k = d.index(min(d)); q = Euler((0, math.pi / 2, 0) if k == 0 else (math.pi / 2, 0, 0) if k == 1 else (0, 0, 0)).to_matrix(); q = Euler((0, 0, math.radians(turn))).to_matrix() @ Euler((0, math.pi, 0)).to_matrix() @ q; o.rotation_euler = q.to_euler(); bpy.context.view_layer.update()
    P = [o.matrix_world @ v.co for v in o.data.vertices]; m = [(min(p[j] for p in P), max(p[j] for p in P)) for j in range(3)]
    o.location = Vector(loc) - Vector((sum(m[0]) / 2, sum(m[1]) / 2, m[2][0])); print("ASSET book", i, [round(v, 3) for v in d]); return loc[2] + m[2][1] - m[2][0]
def mat(name, color, rough=.6, metal=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*color, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def key(o, path, ks, idx=-1):
    for f, v in ks: setattr(o, path, v); o.keyframe_insert(path, index=idx, frame=f)
# ---- الطاولة
bpy.ops.mesh.primitive_plane_add(size=1); T = bpy.context.object; T.scale = (1.6, 1.0, 1); T.name = "table"
try:
    with bpy.data.libraries.load(str(R / "assets/wood_table_001/wood_table_001.blend")) as (a, b): b.materials = a.materials[:1]
    T.data.materials.append(b.materials[0])
except Exception as e: print("TABLE", e); T.data.materials.append(mat("wood", (.12, .05, .025), .35))
# ---- الجدار الخلفي داكن
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 1.3, 1), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(mat("wall", (.035, .045, .07), .9))
# ---- الأشياء
watch, W = bring("vintage_pocket_watch", (.0, -.05, .0), (-17, 0, 10))
lantern, L = bring("wooden_lantern_01", (-.13, .30, 0), (0, 0, 24), .72)
z = 0
for i, t, x in ((3, 3, .045), (9, -2, .05), (14, 5, .062)): z = book(i, (x, .043 + z * .15, z), t, .8)
# ---- العقارب: ثانية كل 24 إطاراً، بنقرة قصيرة
for o in W:
    k = {"second": 6, "minute": .1, "hour": 1 / 120}.get(next((q for q in ("second", "minute", "hour") if q in o.name), ""), 0)
    if k:
        o.rotation_mode = "XYZ"; a0 = o.rotation_euler.y
        for q in range(N // FPS + 1): o.rotation_euler.y = a0 + math.radians(k * q); o.keyframe_insert("rotation_euler", index=1, frame=1 + q * FPS); o.keyframe_insert("rotation_euler", index=1, frame=q * FPS + FPS - 2)
# ---- الضوء: شعلة دافئة ترتجف، وقمر بارد من الخلف
def light(kind, loc, power, color, size=.1, aim=None):
    d = bpy.data.lights.new(kind, kind); d.energy = power; d.color = color
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new(kind, d); C.objects.link(o); o.location = loc
    if aim: o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
flame = light("POINT", (-.17, .02, .22), 3.2, (1, .62, .32), .012)
random.seed(4)
for f in range(1, N + 1, 3): flame.data.energy = 3.2 * (1 + .10 * math.sin(f * .31) + .07 * random.uniform(-1, 1)); flame.data.keyframe_insert("energy", frame=f)
light("AREA", (.7, .65, .8), 60, (.42, .60, 1), .5, (0, 0, .03))
light("AREA", (-.5, -.55, .5), 12, (1, .84, .66), .5, (0, 0, .03))
light("POINT", (-.13, .30, .205), .9, (1, .55, .22), .008)
fm = mat("fire", (1, .42, .10), .5, 0, 45); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.006, location=(-.13, .30, .182)); bpy.context.object.scale = (1, 1, 2.6); bpy.context.object.data.materials.append(fm)
# ---- غبار يسبح في الضوء
dm = mat("dust", (1, .72, .42), .9, 0, 1.2); bpy.ops.mesh.primitive_uv_sphere_add(segments=6, ring_count=4, radius=.0005); D0 = bpy.context.object; D0.data.materials.append(dm); D0.location.z = -5
for i in range(70):
    o = bpy.data.objects.new("d", D0.data); C.objects.link(o); p = Vector((random.uniform(-.3, .3), random.uniform(-.15, .35), random.uniform(.02, .4))); v = Vector((random.uniform(-.03, .03), random.uniform(-.02, .02), random.uniform(.0, .04))); o.scale = (random.uniform(.5, 1.3),) * 3
    key(o, "location", [(1, p), (N, p + v)])
W0 = bpy.data.worlds.new("w"); S.world = W0; W0.use_nodes = True; W0.node_tree.nodes["Background"].inputs[0].default_value = (.01, .015, .03, 1); W0.node_tree.nodes["Background"].inputs[1].default_value = .6
# ---- الكاميرا: اقتراب بطيء بعدسة طويلة وعزل
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); C.objects.link(cam); S.camera = cam; cd.lens = 62; cd.sensor_width = 36; cd.sensor_fit = "VERTICAL"
aim = bpy.data.objects.new("aim", None); C.objects.link(aim); c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
key(cam, "location", [(1, (.16, -.72, .34)), (N, (-.03, -.36, .22))]); key(aim, "location", [(1, (0, .10, .085)), (N, (0, -.02, .025))])
cd.dof.use_dof = True; fo = bpy.data.objects.new("focus", None); C.objects.link(fo); fo.location = (0, -.06, .015); cd.dof.focus_object = fo; cd.dof.aperture_fstop = 1.6; cd.clip_start = .01
# ---- الإخراج
S.frame_start, S.frame_end, S.render.fps = 1, N, FPS; r = S.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = 1080, 1920; y = S.cycles
y.device = "CPU"; y.use_adaptive_sampling = True; y.adaptive_threshold = .05; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"; y.max_bounces = 5; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transparent_max_bounces = 12; y.sample_clamp_indirect = 4; y.caustics_reflective = y.caustics_refractive = False
r.use_persistent_data = True; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 93
S.view_settings.exposure = .25
if "eevee" in A: A.remove("eevee"); r.engine = "BLENDER_EEVEE_NEXT"; S.eevee.taa_render_samples = 24; S.eevee.use_raytracing = True; S.eevee.use_shadows = True
if "gpu" in A:
    A.remove("gpu"); pr = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try: pr.compute_device_type = kind; pr.get_devices()
        except Exception: continue
        if any(d.type == kind for d in pr.devices): break
    for d in pr.devices: d.use = d.type != "CPU"
    y.device = "GPU"; print("TIME device", pr.compute_device_type, [d.name for d in pr.devices if d.use])
if A[0] == "still":
    fr = [int(q) for q in A[1].split(",")]; r.resolution_percentage = int(A[3]) if len(A) > 3 else 50; y.samples = int(A[4]) if len(A) > 4 else 48
    for f in fr: S.frame_set(f); r.filepath = str(R / A[2].replace("%", str(f))); t = time.time(); bpy.ops.render.render(write_still=True); print("TIME", f, round(time.time() - t, 1), "s")
else: r.resolution_percentage = int(A[2]) if len(A) > 2 else 100; y.samples = int(A[3]) if len(A) > 3 else 48; r.filepath = str(R / A[1]); r.use_overwrite = False; bpy.ops.render.render(animation=True)
