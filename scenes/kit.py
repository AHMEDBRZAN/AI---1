"""أدوات مشتركة للمشاهد: مجسمات، كتل عضوية، خامات، إضاءة، مفاتيح حركة، وإخراج."""
import bpy, sys, math, pathlib, time
from mathutils import Vector, Euler, Matrix
R = pathlib.Path(__file__).resolve().parents[1]; A = sys.argv[sys.argv.index("--") + 1:]
def start(n, fps=24):
    global S, C; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection; S.frame_start, S.frame_end, S.render.fps = 1, n, fps; return S, C
def rad(*q): return [math.radians(v) for v in q]
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); C.objects.link(e); e.location = loc
    if parent: hang(e, parent)
    return e
def hang(o, p): bpy.context.view_layer.update(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); return o
def mat(name, color, rough=.6, metal=0, emit=0, sss=0, sheen=0, coat=0, vcol=None, bump=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = (*color, 1); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal; I["Sheen Weight"].default_value = sheen; I["Coat Weight"].default_value = coat
    if emit: I["Emission Color"].default_value = (*color, 1); I["Emission Strength"].default_value = emit
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (1, .32, .16); I["Subsurface Scale"].default_value = .012
    if vcol: a = T.nodes.new("ShaderNodeVertexColor"); a.layer_name = vcol; T.links.new(a.outputs[0], I["Base Color"])
    if bump:  # (مقياس، قوة)
        c, w, d = T.nodes.new("ShaderNodeTexCoord"), T.nodes.new("ShaderNodeTexNoise" if len(bump) < 3 else "ShaderNodeTexWave"), T.nodes.new("ShaderNodeBump"); w.inputs["Scale"].default_value = bump[0]; d.inputs["Strength"].default_value = bump[1]; d.inputs["Distance"].default_value = .002
        if len(bump) > 2: w.inputs["Distortion"].default_value = bump[2]; w.bands_direction = "Z"
        T.links.new(c.outputs["Object"], w.inputs["Vector"]); T.links.new(w.outputs[0], d.inputs["Height"]); T.links.new(d.outputs[0], I["Normal"])
    return m
def obj(name, me, m=None, smooth=True):
    o = bpy.data.objects.new(name, me); C.objects.link(o)
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o
def ball(name, m=None, sub=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object; o.name = name
    if m: o.data.materials.append(m)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def line(a, b, r1, r2, n=10):
    """سلسلة كرات بين نقطتين: أساس الأطراف."""
    a, b = Vector(a), Vector(b); return [(a.lerp(b, i / (n - 1)), r1 + (r2 - r1) * i / (n - 1)) for i in range(n)]
def blob(name, parts, m, voxel=.004, smooth=8):
    """يدمج كرات كثيرة في جسم واحد ناعم. parts: (مركز، نصف قطر أو ثلاثة)."""
    import bmesh
    bm = bmesh.new()
    for p, r in parts:
        r = r if hasattr(r, "__len__") else (r, r, r); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.Translation(Vector(p)) @ Matrix.Diagonal((*r, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = obj(name, me); g = o.modifiers.new("r", "REMESH"); g.mode = "VOXEL"; g.voxel_size = voxel
    if smooth: k = o.modifiers.new("s", "SMOOTH"); k.iterations = smooth; k.factor = .5
    bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; me2.materials.clear(); me2.materials.append(m); me2.polygons.foreach_set("use_smooth", [True] * len(me2.polygons)); return o
def tube(name, pts, r, m, taper=None):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True; s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for i, (b, p) in enumerate(zip(s.bezier_points, pts)): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"; b.radius = taper[i] if taper else 1
    o = bpy.data.objects.new(name, c); C.objects.link(o); c.materials.append(m); return o
def bring(name, loc, rot=(0, 0, 0), scale=1):
    with bpy.data.libraries.load(str(R / "assets" / name / (name + ".blend"))) as (a, b): b.objects = list(a.objects)
    O = [o for o in b.objects if o and o.type == "MESH" and not o.name.startswith("Sphere_stash")]; e = empty(name); [C.objects.link(o) for o in O]
    for o in O:
        if not o.parent or o.parent not in O: o.parent = e
    e.rotation_euler = Euler(rad(*rot)); e.scale = (scale,) * 3; bpy.context.view_layer.update(); P = [o.matrix_world @ v.co for o in O for v in o.data.vertices]
    B = [(min(p[i] for p in P), max(p[i] for p in P)) for i in range(3)]; e.location = Vector(loc) - Vector((sum(B[0]) / 2, sum(B[1]) / 2, B[2][0])); return e, O
def book(i, loc, turn, scale=.8):
    n = f"book_encyclopedia_set_01_book{i:02d}"
    with bpy.data.libraries.load(str(R / "assets/book_encyclopedia_set_01/book_encyclopedia_set_01.blend")) as (a, b): b.objects = [n]
    o = b.objects[0]; C.objects.link(o); o.parent = None; o.location = (0, 0, 0); o.rotation_euler = Euler((0, 0, math.radians(turn))).to_matrix().__matmul__(Euler((0, math.pi * 1.5, 0)).to_matrix()).to_euler(); o.scale = (scale,) * 3; bpy.context.view_layer.update()
    P = [o.matrix_world @ v.co for v in o.data.vertices]; B = [(min(p[j] for p in P), max(p[j] for p in P)) for j in range(3)]; o.location = Vector(loc) - Vector((sum(B[0]) / 2, sum(B[1]) / 2, B[2][0])); return loc[2] + B[2][1] - B[2][0]
def table(size=(1.8, 1.1), loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); T = bpy.context.object; T.scale = (*size, 1)
    with bpy.data.libraries.load(str(R / "assets/wood_table_001/wood_table_001.blend")) as (a, b): b.materials = a.materials[:1]
    T.data.materials.append(b.materials[0]); return T
def light(kind, name, loc, power, color, size=.1, aim=None):
    d = bpy.data.lights.new(name, kind); d.energy = power; d.color = color
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); C.objects.link(o); o.location = loc
    if aim: o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
def key(o, path, ks, i=-1):
    for f, v in ks:
        if i >= 0: getattr(o, path)[i] = v
        else: setattr(o, path, v)
        o.keyframe_insert(path, index=i, frame=f)
def camera(lens, a, b, aim_a, aim_b, focus, fstop, n):
    cd = bpy.data.cameras.new("CAM"); cam = bpy.data.objects.new("CAM", cd); C.objects.link(cam); S.camera = cam; cd.lens = lens; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.clip_start = .01
    t = empty("CAM_target"); c = cam.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"; key(cam, "location", [(1, Vector(a)), (n, Vector(b))]); key(t, "location", [(1, Vector(aim_a)), (n, Vector(aim_b))])
    cd.dof.use_dof = True; cd.dof.focus_object = empty("CAM_focus", focus); cd.dof.aperture_fstop = fstop; return cam
def world(color, k=1): w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"].inputs; b[0].default_value = (*color, 1); b[1].default_value = k
def run(exposure=0, look="AgX - Medium High Contrast"):
    r, y = S.render, S.cycles if hasattr(S, "cycles") else None; r.engine = "CYCLES"; y = S.cycles; r.resolution_x, r.resolution_y = 1080, 1920; y.device = "CPU"; y.use_adaptive_sampling = True; y.adaptive_threshold = .05; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"
    y.max_bounces, y.diffuse_bounces, y.glossy_bounces, y.transparent_max_bounces = 5, 2, 3, 10; y.sample_clamp_indirect = 4; y.caustics_reflective = y.caustics_refractive = False; r.use_persistent_data = True
    S.view_settings.view_transform = "AgX"; S.view_settings.look = look; S.view_settings.exposure = exposure; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 93
    if "gpu" in A:
        A.remove("gpu"); pr = bpy.context.preferences.addons["cycles"].preferences
        for k in ("OPTIX", "CUDA"):
            pr.compute_device_type = k; pr.get_devices()
            if any(d.type == k for d in pr.devices): break
        for d in pr.devices: d.use = d.type != "CPU"
        y.device = "GPU"
    r.resolution_percentage = int(A[3]) if len(A) > 3 else 50; y.samples = int(A[4]) if len(A) > 4 else 32
    for f in [int(q) for q in A[1].split(",")]: S.frame_set(f); r.filepath = str(R / A[2].replace("%", str(f))); t = time.time(); bpy.ops.render.render(write_still=True); print("TIME", f, round(time.time() - t, 1), "s", flush=True)
