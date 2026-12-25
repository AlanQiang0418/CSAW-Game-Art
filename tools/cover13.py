"""Rebuild the version 13 game artwork in Blender 4.3.2.

Run this script from the downloaded archive in Blender background mode.
The two packaged projects are left intact. All output goes into a fresh
directory under renders/. Geometry values refer to artwork coordinates.
"""

from pathlib import Path
from collections import Counter
from math import cos, sin, pi, radians
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
import bpy as b
import bmesh
import numpy as np
import json, math, hashlib, struct, zlib, tempfile

if not b.app.background:
    raise RuntimeError("Use Blender background mode to keep the open document intact.")
ROOT = Path(__file__).resolve().parents[1]
SOURCE = next(
    f
    for f in (ROOT / "models" / "CSAW_12.blend", ROOT / "Models" / "CSAW_12.blend")
    if f.is_file()
)
b.ops.wm.open_mainfile(filepath=str(SOURCE), use_scripts=False)
assert Path(b.data.filepath).resolve() == SOURCE.resolve()
out = ROOT / "renders"
out.mkdir(exist_ok=True)
D = Path(tempfile.mkdtemp(prefix="cover13-", dir=str(out)))
dst = D / "surface"
dst.mkdir()


# 1 · Generate the three seamless texture signals from a fixed seed.

N = 1024
rng = np.random.default_rng(1037349)


def field(a, b=None):
    b = b or a
    seed = rng.standard_normal((a, b))

    def blend(k):
        t = (np.arange(N) + 0.5) * k / N
        d = t - np.floor(t)
        v = d * d * (3 - 2 * d)
        return np.floor(t).astype(int) % k, v

    i, u = blend(a)
    j, v = blend(b)
    x = seed[:, j] * (1 - v) + seed[:, (j + 1) % b] * v
    return x[i, :] * (1 - u[:, None]) + x[(i + 1) % a, :] * u[:, None]


def norm(x):
    return (x - x.mean()) / x.std()


def png(name, a):
    def chunk(k, data):
        return (
            struct.pack(">I", len(data))
            + k
            + data
            + struct.pack(">I", zlib.crc32(k + data))
        )

    raw = np.clip(np.round(a), 0, 255).astype(np.uint8)
    rows = b"".join(b"\x00" + r.tobytes() for r in raw)
    out = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(
            b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2 if a.ndim == 3 else 0, 0, 0, 0)
        )
        + chunk(b"IDAT", zlib.compress(rows, 7))
        + chunk(b"IEND", b"")
    )
    (dst / name).write_bytes(out)
    print(name, len(out))
    return dict(name=name, sha256=hashlib.sha256(out).hexdigest(), pixels=[N, N])


peel = norm(
    0.37 * field(295) + 0.32 * field(157) + 0.18 * field(69) + 0.19 * field(387)
)
broad = norm(0.48 * field(6) + 0.43 * field(14) + 0.39 * field(33) + 0.25 * field(66))
brush = norm(0.45 * field(330, 35) + 0.58 * field(206, 42) + 0.42 * field(124, 17))
fine = norm(field(661))
d = norm(peel + 0.3 * brush + 0.28 * fine)
height = norm(0.7 * peel + 0.4 * brush + 0.23 * fine)
der = lambda x, ax: np.roll(x, -1, axis=ax) - np.roll(x, 1, axis=ax)
nx = norm(-der(height, 1)) * 0.094
ny = norm(der(height, 0)) * 0.099
nz = np.sqrt(np.maximum(0.01, 1 - nx * nx - ny * ny))
maps = [
    png("Graphite.png", 235 + 3.1 * broad + 7.1 * d + 1.4 * brush),
    png(
        "Satin.png",
        np.stack(
            [
                np.full_like(d, 255.0),
                212 + 6.0 * broad + 10.4 * d + 4.0 * brush,
                np.full_like(d, 255.0),
            ],
            axis=-1,
        ),
    ),
    png("Peen.png", 127.5 + 127.5 * np.stack([nx, ny, nz], axis=-1)),
]
(D / "maps.json").write_text(json.dumps(maps, indent=1))


# 2 · Reuse the animated parent and the original back of the mesh.

sc = b.context.scene
sc.frame_set(1)
b.context.view_layer.update()
mods = {int(o.name[:2]): o for o in b.data.objects["CSAW"].children}
pivot = mods[13]
prefix = "13D"
folder = b.data.collections.new("13D   |   外沿倒角与缎面反光")
pivot.users_collection[0].children.link(folder)


def loc(x, h, d):
    return Vector(((x - 445) * 0.01, -d * 0.01, (259 - h) * 0.01))


src = next(o for o in pivot.children if o.name.startswith("12D • 01 "))
b.context.view_layer.update()
dep = b.context.evaluated_depsgraph_get()
ev = src.evaluated_get(dep)
me = ev.data
p0, h0, h1, w, cx, travel = 18.815, 246.34, 259.72, 6.14, 466, 1.546
m = src.matrix_world.copy()
inv = m.inverted()
oldids = {g.index for g in src.vertex_groups if g.name.startswith("12 ·")}
existing = [
    v.index for v in me.vertices if not any(k.group in oldids for k in v.groups)
]
assert existing == list(range(len(existing))) and len(existing) == 1008
local = [me.vertices[i].co.copy() for i in existing]


def art(v):
    x, y, z = m @ v
    return (x * 100 + 445, 259 - z * 100, y * 100)


points = [art(v) for v in local]
fc = []
ln = []
sm = []
old_plane = []
rimwidth, rad, soft, bendsoft = 0.38, 0.2, 0.38, 0.215
# Rebuild six nested front loops on the existing perimeter. Outer silhouette
# and rear corner are stationary. The section follows an actual quadrant.
ringpts = {}
choices = {}
arrises = set()
transition = set()
layers = sorted(set(round(pt[2], 4) for pt in points if pt[2] > 18.6))
assert len(layers) == 6, layers
neighbors = {i: [] for i in range(len(local))}
for edge0 in me.edges:
    a0, b0 = edge0.vertices
    if max(a0, b0) < len(local):
        neighbors[a0].append(b0)
        neighbors[b0].append(a0)
original_points = list(points)
for ix, (x, y, z) in enumerate(original_points):
    if z < 18.6:
        continue
    mx = 429.49 if x < 466 else 502.51
    my = 247.5 if y < 253.78 else 260.06
    level = layers.index(round(z, 4))
    seek = ix
    for left in range(level - 1, -1, -1):
        prev = [
            m0
            for m0 in neighbors[seek]
            if round(original_points[m0][2], 4) == layers[left]
        ]
        assert len(prev) == 1, (ix, seek, prev)
        seek = prev[0]
    xq, yq, _ = original_points[seek]
    phi = round(math.atan2(yq - my, xq - mx) / (pi / 12)) * pi / 12
    theta = pi * 0.5 * level / 5
    radius = 2.94 - rimwidth * (1 - cos(theta))
    x = mx + radius * cos(phi)
    y = my + radius * sin(phi)
    z = p0 - rimwidth * (1 - sin(theta))
    points[ix] = (x, y, z)
    local[ix] = inv @ loc(x, y, -z)
    ringpts[ix] = (level, (cos(phi) * cos(theta), sin(theta), -sin(phi) * cos(theta)))
assert len(ringpts) == 168


def face(v, nrm, smooth=True):
    assert len(v) == len(set(v)) == len(nrm)
    fc.append(tuple(v))
    ln.extend(nrm)
    sm.append(smooth)


for f in me.polygons:
    if any(i >= len(local) for i in f.vertices):
        continue
    if all(abs(points[i][2] - p0) < 0.00001 for i in f.vertices):
        old_plane.append(list(f.vertices))
    else:
        ix = len(fc)
        lv = [ringpts[i][0] for i in f.vertices if i in ringpts]
        if lv:
            choices[ix] = 3 if max(lv) > 0 else 5
            if len(lv) == len(f.vertices):
                arrises.update(f.vertices)
                if min(lv) in (2, 3):
                    choices[ix] = 4
        face(
            f.vertices,
            [
                ringpts[i][1] if i in ringpts else tuple(me.corner_normals[j].vector)
                for i, j in zip(f.vertices, f.loop_indices)
            ],
            f.use_smooth,
        )


def rim(faces):
    ct = Counter(
        tuple(sorted((a, c))) for f in faces for a, c in zip(f, (*f[1:], f[0]))
    )
    assert max(ct.values()) == 2
    return [e for e, n in ct.items() if n == 1]


def add(x, h, p):
    i = len(local)
    local.append(inv @ loc(x, h, -p))
    points.append((x, h, p))
    return i


def normal(x, y, z):
    return tuple(Vector((x, y, z)).normalized())


# 3 · Keep the parallel shoulders and soften the transition at the fold.

"""Sculpt the central field in the coordinate space of the existing screen art."""
h0, h1, hk = 246.42, 259.72, 258.32
travel, ratio, toprun, inner, outer, crown, footgrade = (
    2.41,
    0.79,
    1.20,
    5.14,
    5.90,
    0.005,
    0.014,
)


def band(y):
    if soft == 0:
        return ease(y)
    if y < soft:
        return soft * val(y / soft) / (1 - soft)
    if y > 1 - soft:
        return 1 - soft * val((1 - y) / soft) / (1 - soft)
    return (y - 0.5 * soft) / (1 - soft)


def sat(t):
    return max(0.0, min(1.0, t))


def ease(t):
    t = sat(t)
    return t * t * (3 - 2 * t)


def val(t):
    t = sat(t)
    return t * t * t * (1 - 0.5 * t)


amp = (travel - (h1 - hk) * footgrade) / (
    0.5 * toprun + (hk - h0 - toprun) * (0.5 + 0.5 * ratio)
)


def nominal(h):
    if h >= hk:
        return travel + (h - h1) * footgrade
    if h < h0 + toprun:
        return amp * toprun * val((h - h0) / toprun)
    t = (h - h0 - toprun) / (hk - h0 - toprun)
    return amp * (0.5 * toprun + (hk - h0 - toprun) * (t - (1 - ratio) * val(t)))


# Tangent fillet centred on the old crease, with the previous outside
# tangents exactly restored on both sides. The face width stays unchanged.
def center(h):
    d = h - hk
    if abs(d) >= bendsoft:
        return nominal(h)
    t = (d + bendsoft) / (2 * bendsoft)
    return (
        nominal(hk - bendsoft)
        + amp * ratio * (h - hk + bendsoft)
        + (footgrade - amp * ratio) * bendsoft * t * t
    )


# Side strips are separate from the broad face in the topology. Corner roll
# varies smoothly along their length while the inner span stays constant.
def geometry(s, h, end_angle=None):
    t = (h - h0) / (h1 - h0)
    edge = max(0.0, abs(s) - 1.0)
    a = inner
    b = outer
    x = s * a if abs(s) <= 1 else math.copysign(a + (b - a) * edge, s)
    dx = x / b
    ht = (
        h
        + 0.23 * abs(dx) ** 10 * (1 - ease(t * 5))
        - 0.19 * abs(dx) ** 12 * ease((t - 0.82) / 0.18)
    )
    z = center(h)
    if end_angle is not None:
        ht += rad * sin(end_angle)
        z -= rad * (1 - cos(end_angle))
    # The fillet is the same material as the field. Its outer tangent is flat.
    mix = 1 - band(edge)
    ch = 1 - crown * dx * dx
    z *= mix * ch
    return (cx + x, ht, p0 + z)


def asvec(pt):
    return Vector((pt[0] - cx, pt[2] - p0, -pt[1] + h0))


def direction(s, h, half, ang):
    if abs(s) > 1.9999 or h < h0 + 0.0001:
        return (0, 1, 0)
    eps = 0.0003

    def column(s1):
        return asvec(geometry(s1, h, ang))

    u = column(s + eps) - column(s - eps)
    if ang is None:
        hi = h + eps
        lo = h - eps
        v = asvec(geometry(s, hi)) - asvec(geometry(s, lo))
    else:
        v = asvec(geometry(s, h, ang + 0.001)) - asvec(geometry(s, h, ang - 0.001))
    return tuple(u.cross(v).normalized())


xs = [i / 8 for i in range(1, 9)] + [1 + i / 16 for i in range(1, 17)]
cols = [-t for t in reversed(xs)] + [0] + xs
ys = (
    [h0 + toprun * i / 12 for i in range(12)]
    + [h0 + toprun + (hk - bendsoft - h0 - toprun) * i / 22 for i in range(23)]
    + [hk - bendsoft * 2 / 3, hk - bendsoft / 3, hk]
)
knee = len(ys) - 1
ys += [hk + bendsoft * i / 3 for i in (1, 2, 3)] + [
    hk + bendsoft + (h1 - hk - rad - bendsoft) * i / 3 for i in (1, 2, 3)
]
grid = [(h, None) for h in ys] + [(h1 - rad, radians(g)) for g in [18, 36, 54, 72, 90]]
rows = []
start = len(fc)
n_cols = len(cols)


def nrm(i, j, half):
    h, ang = grid[i]
    return direction(cols[j], h, half, ang)


for i, (h, ang) in enumerate(grid):
    row = [add(*geometry(s, h, ang)) for s in cols]
    rows.append(row)
    if not i:
        continue
    half = int(i > knee)
    for j in range(n_cols - 1):
        ids = [(i - 1, j), (i - 1, j + 1), (i, j + 1), (i, j)]
        margin = abs(0.5 * (cols[j] + cols[j + 1]))
        k = len(fc)
        choices[k] = 2
        if margin > 1:
            choices[k] = 3 if margin <= 1.22 or margin >= 1.81 else 5
            if margin <= 1.125 and i > 5:
                choices[k] = 4
        if abs(i - knee - 0.5) < 3 and margin <= 1.12:
            choices[k] = 3 if abs(i - knee - 0.5) > 1.5 else 4
            transition.update(rows[r][c] for r, c in ids)
        if margin <= 1.12:
            if i in (knee - 1, knee, knee + 1):
                choices[k] = 4
            if i in (knee - 2, knee + 2):
                choices[k] = 3
            if knee + 2 < i and ang is None and margin <= 1:
                choices[k] = 2
        if ang is not None and margin <= 1.14:
            choices[k] = 3 if i < 46 else 4
        face([rows[r][c] for r, c in ids], [nrm(r, c, half) for r, c in ids])
end = rows[-1]
foot = [
    k if j == 0 or j == len(end) - 1 else add(points[k][0], points[k][1], p0)
    for j, k in enumerate(end)
]
for j in range(len(foot) - 1):
    ids = list(dict.fromkeys([end[j], end[j + 1], foot[j + 1], foot[j]]))
    e0 = points[foot[j]]
    e1 = points[foot[j + 1]]
    down = normal(e0[1] - e1[1], 0, e0[0] - e1[0])
    choices[len(fc)] = 5
    face(ids, [down] * len(ids), False)


# 4 · Round both recessed contours, including the ends.

"""Closed, rounded-ended ribbons drawn into the cover mesh. No line across the base."""


def make_reveal(x0):
    start_face = len(fc)
    first = len(local)
    W = 14.14
    top = 247.72
    bottom = 260.27
    radius = 2.77
    N = 17
    M = 16
    # Symmetric falloff across the rolled perimeter. End caps close in plan view.
    values = [
        (1.044, 0),
        (0.946, 0.008),
        (0.841, 0.035),
        (0.744, 0.055),
        (0.646, 0.048),
        (0.536, -0.016),
        (0.468, -0.123),
        (0.399, -0.239),
        (0.298, -0.372),
        (0.215, -0.448),
        (0.135, -0.487),
        (0.057, -0.506),
    ]
    depthscale = 0.968

    def rail(r):
        # Left tip, both top corners, right tip. Paired normals distinguish the
        # exterior edge from the interior edge of each U.
        xy = [(-W - r, bottom, -1, 0)]
        for j in range(2):
            for i in range(N + 1):
                ang = pi + pi * 0.5 * (j + i / N)
                dx, dy = cos(ang), sin(ang)
                xy.append(
                    (
                        (1 if j else -1) * (W - radius) + (radius + r) * dx,
                        top + radius + (radius + r) * dy,
                        dx,
                        dy,
                    )
                )
        xy.append((W + r, bottom, 1, 0))
        return xy

    def path(r):
        outside = rail(r)
        inside = [(x, y, -u, -v) for x, y, u, v in reversed(rail(-r))]

        def cap(side):
            return [
                (side * (W + r * cos(t)), bottom + r * sin(t), side * cos(t), sin(t))
                for t in (pi * i / M for i in range(1, M))
            ]

        return outside + cap(1) + inside + list(reversed(cap(-1)))

    def sheet(pr, norm):
        for a, b in zip(pr, pr[1:] + pr[:1]):
            assert a != b

    rings = []
    norms = []
    for j, (r, z) in enumerate(values):
        if j == 0 or j == len(values) - 1:
            grad = 0.0
        else:
            ra, za = values[j - 1]
            rb, zb = values[j + 1]
            grad = (za - zb) / (ra - rb) * depthscale
        ring = []
        norm = []
        for u, h, nx, ny in path(r):
            ring.append(add(x0 + u, h, p0 + z * depthscale))
            norm.append(normal(-grad * nx, 1, grad * ny))
        rings.append(ring)
        norms.append(norm)
    K = len(ring)
    for j in range(1, len(rings)):
        for a in range(K):
            b = (a + 1) % K
            idx = [(j - 1, a), (j - 1, b), (j, b), (j, a)]
            face([rings[r][i] for r, i in idx], [norms[r][i] for r, i in idx])
            choices[len(fc) - 1] = [2, 2, 3, 3, 4, 4, 3, 5, 5, 1, 1, 1][j]
    # Seal the narrow valley with a quad strip and an eased cap at each end.
    L = len(rail(0))
    k = 2 * L + M - 2
    ring = rings[-1]
    for a in range(L - 1):
        face([ring[a], ring[a + 1], ring[k - a - 1], ring[k - a]], [(0, 1, 0)] * 4)
        choices[len(fc) - 1] = 1
    for startcap in [L - 1, k]:
        for i in range(1, M):
            face(
                [
                    ring[startcap],
                    ring[(startcap + i) % K],
                    ring[(startcap + i + 1) % K],
                ],
                [(0, 1, 0)] * 3,
            )
            choices[len(fc) - 1] = 1
    return list(range(first, len(local)))


darkfaces = set()
grooves = []
for x0 in [442.66, 489.34]:
    grooves += make_reveal(x0)

edges = rim(fc[:start]) + rim(fc[start:])
ids = sorted(set(i for e in edges for i in e))
localid = {v: i for i, v in enumerate(ids)}
verts2 = [Vector((points[i][0] - cx, points[i][1] - 252)) for i in ids]
bounds = [(localid[i], localid[j]) for i, j in edges]
rv, re, rf, orig, _, _ = delaunay_2d_cdt(verts2, bounds, [], 0, 1e-6)
print(
    "CDT",
    len(ids),
    len(rv),
    [(tuple(v), g) for v, g in zip(rv, orig) if len(g) != 1][:12],
    flush=True,
)
assert len(rv) == len(orig) == len(ids) and all(len(gr) == 1 for gr in orig)
for f in rf:
    poly = [ids[orig[i][0]] for i in f]
    x, h = np.mean([points[i][:2] for i in poly], axis=0)
    odd = False
    for i, j in edges:
        a, c = points[i][:2]
        e, g = points[j][:2]
        if (c > h) != (g > h) and x < a + (h - c) * (e - a) / (g - c):
            odd = not odd
    if not odd:
        continue
    (x0, y0), (x1, y1), (x2, y2) = [points[i][:2] for i in poly]
    if (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0) < 0:
        poly.reverse()
    choices[len(fc)] = 2
    face(poly, [(0, 1, 0)] * len(poly))
assert not rim(fc)
assert len(set(v for f in fc for v in f)) == len(local)
mesh = b.data.meshes.new("CSAW 13 / Rounded cover")
mesh.from_pydata(local, [], fc)


# 5 · Share one grain field across the face and edge finishes.

"""Graphite, satin and rounded returns share the same continuous micro-surface."""


def triplet(hx):
    return tuple(
        ((int(hx[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)
    )


packed = []
for name, space in [
    ("Graphite", "sRGB"),
    ("Satin", "Non-Color"),
    ("Peen", "Non-Color"),
]:
    f = D / "surface" / (name + ".png")
    im = b.data.images.load(str(f.resolve()))
    im.colorspace_settings.name = space
    im.pack()
    im.filepath = "//surface/" + name + ".png"
    im.name = "13 / " + name
    packed.append(im)
palette = []


def coat(title, hx, metal, rough, glint, amp):
    mat = b.data.materials.new(title)
    mat.use_nodes = True
    col = (*triplet(hx), 1)
    mat.diffuse_color = col
    mat.metallic = metal
    mat.roughness = rough * 0.83
    tree = mat.node_tree
    nodes = tree.nodes
    nodes.clear()

    def node(typ, name, x, y):
        no = nodes.new(typ)
        no.label = name
        no.location = (x, y)
        return no

    def feed(a, o, c, i):
        tree.links.new(a.outputs[o], c.inputs[i])

    uv = node("ShaderNodeTexCoord", "Surface grain", -1190, 90)
    out = node("ShaderNodeOutputMaterial", "Finish", 355, 85)
    p = node("ShaderNodeBsdfPrincipled", "Satin metal", 0, 95)
    for label, value in [
        ("Base Color", col),
        ("Metallic", metal),
        ("Roughness", rough),
        ("Specular IOR Level", glint),
    ]:
        p.inputs[label].default_value = value
    feed(p, "BSDF", out, "Surface")
    tex = []
    for im, level, label in zip(
        packed, [395, 40, -290], ["Graphite tint", "Satin roughness", "Micro normals"]
    ):
        r = node("ShaderNodeTexImage", label, -920, level)
        r.image = im
        r.extension = "REPEAT"
        r.interpolation = "Linear"
        feed(uv, "UV", r, "Vector")
        tex.append(r)
    tint = node("ShaderNodeMixRGB", "Finish tint", -395, 370)
    tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = 1
    tint.inputs[1].default_value = col
    feed(tex[0], 0, tint, 2)
    feed(tint, 0, p, "Base Color")
    parts = node("ShaderNodeSeparateColor", "G • roughness", -578, 55)
    feed(tex[1], 0, parts, 0)
    mult = node("ShaderNodeMath", "Surface response", -334, 52)
    mult.operation = "MULTIPLY"
    mult.inputs[1].default_value = rough
    feed(parts, 1, mult, 0)
    feed(mult, 0, p, "Roughness")
    normal = node("ShaderNodeNormalMap", "Grain", -383, -225)
    normal.inputs["Strength"].default_value = amp
    feed(tex[2], 0, normal, "Color")
    feed(normal, "Normal", p, "Normal")
    palette.append(
        dict(name=title, color=col, metal=metal, rough=rough, spec=glint, strength=amp)
    )
    return mat


tone = ("464849", "56585a", "7d7f80", "323335", 0.599, 0.537, 0.484, 0.42, 0.40)
panel, shoulder, edgeColor, wallColor, metal, rough, shoulderRough, edgeRough, grain = (
    tone
)
finishMats = [
    src.data.materials[0],
    src.data.materials[1],
    coat("96 • Cover / satin graphite", panel, metal, rough, 0.36, grain),
    coat(
        "97 • Cover / brushed roll",
        shoulder,
        metal + 0.04,
        shoulderRough,
        0.39,
        grain * 0.86,
    ),
    coat(
        "98 • Cover / eased arris",
        edgeColor,
        metal + 0.095,
        edgeRough,
        0.45,
        grain * 0.6,
    ),
    coat(
        "99 • Cover / return",
        wallColor,
        metal + 0.065,
        rough * 0.95,
        0.325,
        grain * 0.93,
    ),
]
for ma in finishMats:
    mesh.materials.append(ma)
for poly, shade in zip(mesh.polygons, sm):
    poly.use_smooth = shade
    poly.material_index = choices.get(poly.index, 0)
mesh.update(calc_edges=True)
uv = mesh.uv_layers.new(name="Surface grain")
# One projection for the broad face. A local projection covers steep side walls.
for face0 in mesh.polygons:
    n = face0.normal
    proj = 1 if abs(n.y) > 0.46 else (0 if abs(n.x) > abs(n.z) else 2)
    for li in face0.loop_indices:
        x, h, z = points[mesh.loops[li].vertex_index]
        u, v = [(z + 1.7, -h), (x + 0.36, -h), (x + 0.36, z - 5.1)][proj]
        uv.data[li].uv = ((u - 425) / 24.33, (v + 265) / 24.33)
(D / "palette.json").write_text(json.dumps(palette, ensure_ascii=False, indent=1))

assert not mesh.validate(verbose=True)
mesh.normals_split_custom_set(ln)
mesh.update()
ob = src.copy()
ob.data = mesh
ob.modifiers.clear()
ob.vertex_groups.clear()
ob.name = "13D • 01  Rolled perimeter and satin finish"
folder.objects.link(ob)
ob["审阅"] = "13 · 保留等宽斜面，修圆外圈、压线和中央折角，独立控制缎面反光。"
for name, group in [
    ("13 · 中央外皮", sum(rows, [])),
    ("13 · 中线", [r[len(cols) // 2] for r in rows]),
    ("13 · 下段", sum(rows[knee:], [])),
    ("13 · 平底", foot + end),
    ("13 · 两肩", [j for r in rows for i, j in enumerate(r) if abs(cols[i]) > 1]),
    ("13 · 折线", rows[knee]),
]:
    ob.vertex_groups.new(name=name).add(list(set(group)), 1, "REPLACE")
if grooves:
    ob.vertex_groups.new(name="13 · 两侧压线").add(grooves, 1, "REPLACE")
ob.vertex_groups.new(name="13 · 外圈倒角").add(sorted(arrises), 1, "REPLACE")
ob.vertex_groups.new(name="13 · 折角过渡").add(sorted(transition), 1, "REPLACE")
bm = bmesh.new()
bm.from_mesh(mesh)
print(
    "SKIN",
    len(mesh.polygons),
    len(mesh.vertices),
    len(old_plane),
    sum(not e.is_contiguous for e in bm.edges),
    bm.calc_volume(signed=True),
    flush=True,
)
assert all(e.is_contiguous for e in bm.edges) and bm.calc_volume(signed=True) > 0
bm.free()
retired = []
for old in list(pivot.children):
    if old.name.startswith("12D • 01 "):
        mesh = old.data
        retired.append(old.name)
        b.data.objects.remove(old, do_unlink=True)
        if not mesh.users:
            b.data.meshes.remove(mesh)
assert len(retired) == 1
for unused in list(pivot.users_collection[0].children):
    if unused.name.startswith("12D ") and not unused.objects:
        b.data.collections.remove(unused)


# 6 · Reject a self-intersecting mesh or an open edge before saving.


def test_mesh(ob):
    b.context.view_layer.update()
    dg = b.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.faces.index_update()
    bm.verts.index_update()
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    tree = BVHTree.FromPolygons(
        [v.co[:] for v in bm.verts],
        [[v.index for v in f.verts] for f in bm.faces],
        all_triangles=True,
    )
    issues = sum(
        1
        for i, j in tree.overlap(tree)
        if i < j and not (set(bm.faces[i].verts) & set(bm.faces[j].verts))
    )
    thin = sum(f.calc_area() < 2e-13 for f in bm.faces)
    clean = sum(not e.is_manifold for e in bm.edges)
    bm.free()
    return (issues, thin, clean)


report = {}
for ob in [o for o in sc.objects if o.type == "MESH" and o.name[:3] in ("13D",)]:
    bev = next((m for m in ob.modifiers if m.type == "BEVEL"), None)
    width = bev.width if bev else 0
    for factor in [1, 0.9, 0.77, 0.69, 0.56, 0.47, 0.324, 0.22, 0.14, 0.08, 0]:
        if bev and factor != 1:
            if factor:
                bev.width = width * factor
            else:
                ob.modifiers.clear()
        n = test_mesh(ob)
        if not any(n) or not bev:
            break
    report[ob.name] = {
        "bevel_weight": factor,
        "pairs": n[0],
        "thin": n[1],
        "edges": n[2],
    }
    if factor < 0.44 or any(n):
        print("SURFACE", ob.name, round(factor, 3), n, flush=True)
(D / "topology.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
assert report and not any(
    any(x[y] for y in ("pairs", "thin", "edges")) for x in report.values()
), report
sc.name = "CSAW   /   13"
sc.frame_set(1)
b.context.view_layer.update()
text = b.data.texts.get("00 • 开始审阅")
if text:
    prev = text.as_string()
    text.clear()
    text.write(
        """CSAW　/　13　防尘盖外沿倒角与缎面反光
第 1 帧为合盖近景。在大纲视图搜索 13D，查看连续外皮。可用顶点组检查外圈倒角、中央折线与压线。材质贴图已打包。
12 版另外保留。以下为原有的审阅和动画记录。

"""
        + prev
    )
for a in b.context.selected_objects:
    a.select_set(False)
b.context.view_layer.objects.active = pivot
for scr in b.data.screens:
    for area in scr.areas:
        if area.type != "VIEW_3D":
            continue
        v = area.spaces.active
        r = v.region_3d
        if r:
            r.view_rotation = Vector((0.065, -1, 0.03)).to_track_quat("-Z", "Y")
            r.view_location = loc(466, 254.1, -19.15)
            r.view_distance = 0.53
            r.view_perspective = "ORTHO"
            v.clip_start = 0.001
b.context.preferences.filepaths.save_version = 0
(D / "changes.json").write_text(
    json.dumps({"retired": retired, "art": list(report)}, indent=2, ensure_ascii=False)
)
b.ops.wm.save_as_mainfile(
    filepath=str((D / "CSAW_13.blend").resolve()), compress=True, relative_remap=False
)
print("PASS", report, "retired", retired, flush=True)

print("Rebuilt artwork", str(D / "CSAW_13.blend"), flush=True)
