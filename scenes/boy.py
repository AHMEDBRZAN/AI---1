"""المشهد 2: الولد وساعة الجد. شخصية أصلية مجسّمة: كرتون سينمائي.
لغة الشكل: دوائر (لطيف). لوحة: تركوازي وعسلي وبني. عدسة 85، مفتاح دافئ 45°، حافة باردة من الخلف."""
import sys, pathlib, random; sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.dont_write_bytecode = True
import kit; from kit import *
N = 120; S, C = start(N); random.seed(7); H = .118; HC = Vector((0, .255, .418))  # نصف قطر الرأس ومركزه
def g(v, c, r): return math.exp(-(v - Vector(c)).length_squared / (r * r))
# ---- الرأس: كرة تُنحت بدوال ناعمة
head = ball("head", sub=6); me = head.data
def shape(v):
    x, y, z = v; p = Vector((x * .95, y * .95, z * .98)); s = abs(x); q = Vector((s, y, z))
    if z < 0: p.x *= 1 - .20 * (-z) ** 1.4; p.y *= 1 - .06 * (-z)
    n = v.normalized(); p += n * (.085 * g(q, (.52, -.70, -.36), .34) - .085 * g(q, (.36, -.88, .07), .24) + .045 * g(v, (0, -.62, -.80), .26) + .03 * g(v, (0, -.90, -.46), .22)); p.y -= .165 * g(v, (0, -.985, -.17), .115); p.z -= .02 * g(v, (0, -.985, -.17), .12); return p
co = [v.co.copy() for v in me.vertices]; [setattr(v, "co", shape(c)) for v, c in zip(me.vertices, co)]
ca = me.color_attributes.new("skin", "FLOAT_COLOR", "POINT"); BASE, RED, LIP = Vector((.74, .43, .29)), Vector((.80, .24, .17)), Vector((.62, .17, .14))
for i, c in enumerate(co): q = Vector((abs(c.x), c.y, c.z)); k = .55 * g(q, (.56, -.74, -.30), .24) + .5 * g(c, (0, -.98, -.2), .13); w = BASE.lerp(RED, min(1, k)); ca.data[i].color = (*w, 1)
skinv = mat("skin_face", (1, 1, 1), .48, sss=.22, vcol="skin"); skin = mat("skin", tuple(BASE), .5, sss=.22); me.materials.append(skinv); head.scale = (H,) * 3; head.location = HC; bpy.context.view_layer.update()
def on(x, z, lift=0):
    ok, p, n, _ = head.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0))); return HC + (p + n * lift) * H
P = empty("HEAD", (0, .265, .325)); part = [head]
# ---- الأذنان
for s in (-1, 1):
    e = blob("ear", [(HC + Vector((s * .93, .06, -.06)) * H, (.013, .022, .031)), (HC + Vector((s * .92, .03, -.20)) * H, (.010, .013, .014))], skin, .0025, 6); part.append(e)
    i = ball("ear_in", mat("ear_in", (.62, .22, .16), .6, sss=.2), 3); i.scale = (.006, .012, .018); i.location = HC + Vector((s * 1.02, .02, -.05)) * H; part.append(i)
# ---- العينان: بياض وقزحية وبؤبؤ بحسب الزاوية، وجفون تدور
em = mat("eye", (1, 1, 1), .06, coat=1); T = em.node_tree; L = T.links; tc, sx, mr, cr = [T.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB")]
mr.inputs["From Min"].default_value = -1; mr.inputs["From Max"].default_value = -.7; L.new(tc.outputs["Object"], sx.inputs[0]); L.new(sx.outputs["Y"], mr.inputs["Value"]); L.new(mr.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], T.nodes["Principled BSDF"].inputs["Base Color"])
el = cr.color_ramp.elements; el[0].position = 0; el[0].color = (.004, .003, .003, 1); el[1].position = 1; el[1].color = (.86, .83, .79, 1)
for p, c in ((.135, (.004, .003, .003)), (.17, (.10, .035, .012)), (.38, (.38, .15, .04)), (.56, (.06, .02, .01)), (.62, (.80, .76, .72))): q = el.new(p); q.color = (*c, 1)
eyes, lids = [], []
for s in (-1, 1):
    c = HC + Vector((s * .345, -.70, .055)) * H; e = ball("eye", em, 5); e.scale = (.212 * H,) * 3; e.location = c; eyes.append(e); part.append(e)
    for up in (1, -1):
        l = ball("lid", skin, 5); import bmesh; b = bmesh.new(); b.from_mesh(l.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z * up < -.02], context="VERTS"); b.to_mesh(l.data); b.free(); k = l.modifiers.new("t", "SOLIDIFY"); k.thickness = .05; k.offset = 1
        l.scale = (.222 * H,) * 3; l.location = c; l.rotation_mode = "XYZ"; l.rotation_euler = (0, s * math.radians(-5 * up), 0); lids.append((l, up)); part.append(l)
# ---- الحاجبان والفم
hairm = mat("hair", (.030, .014, .008), .42, sheen=.3, bump=(260, .35)); brows = []
for s in (-1, 1): b = tube("brow", [on(s * x, z, .035) for x, z in ((.13, .405), (.27, .440), (.42, .425), (.56, .340))], .0050, hairm, (.7, 1.1, 1, .45)); brows.append(b); part.append(b)
part.append(tube("mouth", [on(x, -.50 + .95 * x * x, .004) for x in (-.215, -.15, -.07, 0, .07, .15, .215)], .0021, mat("lip", (.20, .035, .03), .5), (.5, .9, 1.15, 1.2, 1.15, .9, .5)))
part.append(tube("lower_lip", [on(x, -.565 + .5 * x * x, .0) for x in (-.09, 0, .09)], .0030, mat("lip2", tuple(LIP * .9), .4, sss=.2), (.5, 1, .5)))
# ---- الشعر: خصلات مكوّرة تُدمج
K = []
for i in range(420):
    z = 1 - 2 * (i + .5) / 420; t = i * 2.39996; r = math.sqrt(1 - z * z); v = Vector((r * math.cos(t), r * math.sin(t), z)); line_z = .60 if v.y < -.45 else .60 - (v.y + .45) * 1.15 if v.y < .35 else -.32
    if v.z > max(-.38, line_z): j = random.uniform(.105, .165); K.append((HC + v * H * random.uniform(1.0, 1.09), j * H))
for x, z, r in ((-.38, .66, .17), (-.18, .70, .19), (.04, .69, .20), (.27, .69, .18), (.46, .61, .15), (-.10, .56, .11), (.16, .57, .12)): K.append((on(x, z, .07), r * H))
part.append(blob("hair", K, hairm, .0028, 3))
for o in part: hang(o, P)
# ---- الجسم: كنزة صوف
wool = mat("wool", (.035, .22, .23), .9, sheen=.6, bump=(420, .55)); cuff = mat("cuff", (.025, .16, .17), .92, sheen=.5, bump=(900, .7, 0))
B = [((0, .30 - .018 * i / 9, -.06 + .23 * i / 9), (.107 - .009 * i / 9, .095 - .019 * i / 9, .10 - .025 * i / 9)) for i in range(10)] + [((0, .280, .215), (.066, .060, .042)), ((0, .277, .238), (.054, .050, .022))]
for s in (-1, 1): B += line((s * .070, .282, .205), (s * .118, .272, .178), .050, .045, 6) + line((s * .118, .27, .178), (s * .168, .15, .058), .045, .040, 12) + line((s * .168, .15, .055), (s * .072, .058, .082), .040, .029, 12)
body = blob("sweater", B, wool, .0045, 10)
for s in (-1, 1): o = blob("cuff", line((s * .080, .064, .080), (s * .060, .048, .086), .0315, .0305, 5), cuff, .003, 5)
hang(blob("collar", [((math.cos(t) * .047, .272 + math.sin(t) * .044, .250 - .006 * math.sin(t)), .0175) for t in [i * math.tau / 26 for i in range(26)]], cuff, .003, 5), body); blob("neck", line((0, .275, .24), (0, .262, .335), .046, .041, 8), skin, .004, 5)
# ---- اليدان تحتضنان الساعة
for s in (-1, 1):
    Q = line((s * .058, .044, .088), (s * .036, .018, .092), .020, .0235, 5) + [((s * .030, .004, .090), (.024, .024, .013))]
    for i, (x, y) in enumerate(((.044, -.022), (.031, -.033), (.017, -.036), (.004, -.033))): Q += line((s * (x * .75 + .008), -.006, .088), (s * x, y, .090), .0088, .0082, 5) + line((s * x, y, .090), (s * x * .96, y - .009, .1035), .0082, .0070, 4)
    Q += line((s * .050, .022, .095), (s * .047, .006, .112), .0100, .0088, 5) + line((s * .047, .006, .112), (s * .036, -.004, .1185), .0088, .0076, 4); blob("hand", Q, skin, .0021, 5)
watch, W = bring("vintage_pocket_watch", (0, -.004, .0985), (-62, 0, 0), 1.12)
for o in W:
    k = 6 if "second" in o.name else .1 if "minute" in o.name else 0
    if k: a0 = o.rotation_euler.y; [key(o, "rotation_euler", [(1 + q * 24, a0 + math.radians(k * q)), (q * 24 + 22, a0 + math.radians(k * q))], 1) for q in range(N // 24 + 1)]
# ---- المكان
table((2, 1.2), (0, .1, 0)); bring("wooden_lantern_01", (-.31, .34, 0), (0, 0, 24), .72); z = 0
for i, t, x in ((3, 6, .30), (9, -8, .31), (14, 10, .295)): z = book(i, (x, .27, z), t)
fire = ball("flame", mat("fire", (1, .42, .10), .5, emit=45), 3); fire.scale = (.006, .006, .016); fire.location = (-.31, .34, .182)
wall = mat("wall", (.045, .060, .085), .9); bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 1.5, 1), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(wall)
pane = mat("moon", (.20, .36, .75), .5, emit=1.6)
for x in (.20, .40):
    for h in (.52, .80): bpy.ops.mesh.primitive_plane_add(size=1, location=(x, 1.47, h), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (.175, .25, 1); o.data.materials.append(pane)
light("AREA", "LGT_Key", (-.75, -.75, .95), 26, (1, .80, .60), .55, (0, .2, .36)); light("AREA", "LGT_Fill", (.9, -.7, .45), 5, (.62, .76, 1), .9, (0, .2, .33)); light("AREA", "LGT_Rim", (.65, .95, .85), 34, (.45, .62, 1), .35, (0, .25, .42)); light("POINT", "LGT_Candle", (-.30, .30, .215), 1.4, (1, .55, .22), .01)
gl = light("POINT", "LGT_Watch", (0, -.01, .165), .05, (1, .66, .28), .02); key(gl.data, "energy", [(1, .05), (24, .10), (60, .42), (N, .36)]); world((.012, .018, .035), .8)
# ---- الأداء: ينظر إلى الساعة، يرمش، ثم يرفع عينيه مبتسماً
key(P, "rotation_euler", [(1, rad(17, 0, 0)), (40, rad(18, 0, 3)), (66, rad(2, 0, -3)), (92, rad(-1, 3, -5)), (N, rad(0, 4, -5))])
for e in eyes: key(e, "rotation_euler", [(1, rad(20, 0, 0)), (44, rad(21, 0, 0)), (54, rad(4, 0, 3)), (N, rad(1, 0, 4))])
for l, up in lids:
    def th(o): return math.radians(-o if up > 0 else o * .95 + 4)  # درجة الفتح
    key(l, "rotation_euler", [(1, th(14)), (40, th(13)), (47, th(-14 if up > 0 else 12)), (54, th(36)), (90, th(33)), (94, th(-14 if up > 0 else 14)), (99, th(33)), (N, th(33))], 0)
for b in brows: z0 = b.location.z; key(b, "location", [(1, z0), (46, z0 - .001), (60, z0 + .0065), (N, z0 + .004)], 2)
key(body, "scale", [(1, (1, 1, 1)), (30, (1.006, 1.012, 1.004)), (62, (1, 1, 1)), (92, (1.007, 1.014, 1.005)), (N, (1, 1, 1))])
camera(80, (.07, -1.36, .53), (.02, -1.18, .47), (0, .18, .285), (0, .18, .305), (0, .165, .40), 3.2, N); run(.15)
