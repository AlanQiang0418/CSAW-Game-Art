"""Rebuild the grip artwork from the approved v13 scene in background Blender."""
import json
import math
import struct
import tempfile
import zlib
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
INSERT = "Grip • wraparound stipple"
FINISH = "14 • Grip / molded stipple"
MAPS = ("GripColor", "GripRoughness", "GripNormal")
WIDTH, HEIGHT = 512, 1024
SPAN_X, SPAN_Y = 0.54, 0.86
ANGLE = math.radians(25)
C, S = math.cos(ANGLE), math.sin(ANGLE)


def project(x, z, depth):
    """Project the two side panels in the rest pose. V here runs down the PNG."""
    # Tilt the projection slightly so the narrow return walls retain UV area.
    inset = abs(depth) - 0.155
    x, z = x - 1.36 + 0.043 * inset, z + 1.19 + 0.021 * inset
    return (C * x + S * z - 0.01) / SPAN_X + 0.5, (S * x - C * z + 0.036) / SPAN_Y + 0.5


def write_png(path, pixels):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    header = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    rgb = np.clip(np.rint(pixels), 0, 255).astype(np.uint8)
    rows = b"".join(b"\0" + row.tobytes() for row in rgb)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def make_maps(folder):
    """One relief drives the crests, occluded valleys and sheen of the nylon."""
    rng = np.random.default_rng(1405)
    dx, dy = SPAN_X / WIDTH, SPAN_Y / HEIGHT
    y, x = np.mgrid[:HEIGHT, :WIDTH]
    x = (x + 0.5) * dx - SPAN_X / 2 + 0.01
    y = (y + 0.5) * dy - SPAN_Y / 2 - 0.036

    def smooth(t):
        t = np.clip(t, 0, 1)
        return t * t * (3 - 2 * t)

    def noise(scale):
        # Value noise sampled at the same scale along both axes.
        u, v = (x - x.min()) / scale, (y - y.min()) / scale
        i, j = u.astype(int), v.astype(int)
        a = rng.standard_normal((j.max() + 2, i.max() + 2))
        s, t = smooth(u - i), smooth(v - j)
        f = ((1 - t) * ((1 - s) * a[j, i] + s * a[j, i + 1])
             + t * ((1 - s) * a[j + 1, i] + s * a[j + 1, i + 1]))
        return (f - f.mean()) / f.std()

    # The recessed border follows the taper of the existing flutes. Leave a
    # smooth margin next to every rib and at both ends of the insert.
    left = -0.147 + 0.066 * y - 0.059 * y ** 2
    right = 0.181 + 0.108 * y - 0.054 * y ** 2
    radius = 0.014
    a = np.maximum(left - x, x - right) + radius
    b = np.abs(y + 0.026) - 0.307 + radius
    edge = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - radius
    field = smooth((-edge - 0.004) / 0.0045)
    channel = np.exp(-(edge / 0.0025) ** 2)
    lip = np.exp(-((edge + 0.005) / 0.0022) ** 2)

    broad, medium = noise(0.044), noise(0.013)
    grain = 0.76 * noise(0.0040) + 0.48 * noise(0.0025) + 0.25 * noise(0.0015)
    peaks = np.tanh(grain + 0.16 * medium)
    fine = noise(0.0012)
    relief = (0.000068 * fine + field * (0.00089 * peaks + 0.0002 * medium)
              - 0.00134 * channel + 0.00031 * lip)
    gy, gx = np.gradient(relief, dy, dx)
    normals = np.stack((-gx, gy, np.ones_like(gx)), axis=-1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    value = (41 + 0.8 * broad + 0.8 * fine + field * (5.0 * peaks + medium - 3.5)
             - 17 * channel + 2.8 * lip)
    rough = 148 + 3 * medium + 2.2 * fine + field * (16 - 20 * peaks) + 27 * channel - 9 * lip
    white = np.full_like(rough, 255)
    write_png(folder / "GripColor.png", np.stack((value, value + 1, value + 3), axis=-1))
    write_png(folder / "GripRoughness.png", np.stack((white, rough, white), axis=-1))
    write_png(folder / "GripNormal.png", (normals + 1) * 127.5)


def make_material(folder):
    mat = bpy.data.materials.new(FINISH)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    mat.diffuse_color = (0.021, 0.022, 0.025, 1.0)
    mat.roughness = 0.63
    tree = mat.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.location = (0, 330)
    shader.inputs["Metallic"].default_value = 0
    uv = tree.nodes.new("ShaderNodeTexCoord")
    uv.location = (-1020, 100)
    textures = []
    for name, level in zip(MAPS, [500, 130, -240]):
        image = bpy.data.images.load(str(folder / (name + ".png")))
        image.name = "14 / " + name
        image.colorspace_settings.name = "sRGB" if name == MAPS[0] else "Non-Color"
        image.pack()
        image.filepath = "//surface/" + name + ".png"
        # Blender keeps a separate unpack destination alongside the image path.
        image.packed_files[0].filepath = image.filepath
        node = tree.nodes.new("ShaderNodeTexImage")
        node.location = (-770, level)
        node.image = image
        node.label = name
        tree.links.new(uv.outputs["UV"], node.inputs["Vector"])
        textures.append(node.outputs["Color"])
    split = tree.nodes.new("ShaderNodeSeparateColor")
    split.location = (-365, 90)
    normal = tree.nodes.new("ShaderNodeNormalMap")
    normal.location = (-365, -220)
    tree.links.new(textures[0], shader.inputs["Base Color"])
    tree.links.new(textures[1], split.inputs[0])
    tree.links.new(split.outputs[1], shader.inputs["Roughness"])
    tree.links.new(textures[2], normal.inputs["Color"])
    tree.links.new(normal.outputs["Normal"], shader.inputs["Normal"])
    return mat


def build_scene(out):
    bpy.ops.wm.open_mainfile(filepath=str(MODELS / "CSAW_13.blend"), use_scripts=False)
    scene = bpy.context.scene
    scene.frame_set(1)
    bpy.context.view_layer.update()
    grip = bpy.data.objects["05_Grip"]
    panels = [ob for ob in grip.children if ob.name.startswith(INSERT)]
    assert len(panels) == 2
    mat = make_material(out / "surface")
    for ob in panels:
        mesh = ob.data
        assert mesh.users == 1 and not mesh.uv_layers
        assert len(mesh.materials) == 1 and mesh.materials[0].name == "08 • Stippled grip"
        mesh.materials[0] = mat
        layer = mesh.uv_layers.new(name="14 • Grip")
        for loop in mesh.loops:
            x, y, z = ob.matrix_world @ mesh.vertices[loop.vertex_index].co
            u, v = project(x, z, y)
            assert 0 < u < 1 and 0 < v < 1
            layer.data[loop.index].uv = (u, 1 - v)
    scene.name = "CSAW   /   14"
    bpy.data.objects["CSAW"]["purpose"] = "CSAW 14 · stippled grip · exterior game art"
    note = bpy.data.texts["00 • 开始审阅"]
    previous = note.as_string()
    note.clear()
    note.write("CSAW　/　14　握把侧面颗粒纹　·　待评审\n"
               "在大纲视图搜索 wraparound stipple。用材质预览查看两侧压边与颗粒。\n"
               "第 1 帧可看整模，第 208 帧起可看局部。原有分镜和防尘盖保持不变。\n\n"
               + previous)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active.region_3d
                view.view_location = Vector((1.24, 0, -1.0))
                view.view_rotation = Vector((-0.18, -1, -0.10)).to_track_quat("-Z", "Y")
                view.view_distance = 1.62
                view.view_perspective = "ORTHO"
    bpy.context.view_layer.objects.active = grip
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "CSAW_14.blend"), compress=True, relative_remap=False)


def split_tangents(positions, normals, faces, uv):
    """Run Blender's MikkTSpace on the original triangles, including the Lite mesh."""
    mesh = bpy.data.meshes.new("Grip tangents")
    try:
        mesh.from_pydata(positions.tolist(), [], faces.tolist())
        mesh.update()
        mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
        mesh.normals_split_custom_set_from_vertices(normals.tolist())
        layer = mesh.uv_layers.new()
        coords = uv[faces.ravel()].copy()
        coords[:, 1] = 1 - coords[:, 1]
        layer.data.foreach_set("uv", coords.ravel())
        mesh.calc_tangents(uvmap=layer.name)
        # The V13 format has one index per vertex. Split a vertex where adjacent
        # corners need different tangent frames, keeping every triangle in order.
        vertices = {}
        indices = []
        for loop in mesh.loops:
            i = loop.vertex_index
            n = Vector(normals[i]).normalized()
            t = loop.tangent
            t = t - n * t.dot(n)
            if t.length < 1e-6:
                t = n.orthogonal()
            key = (i, *t.normalized(), loop.bitangent_sign)
            indices.append(vertices.setdefault(key, len(vertices)))
        assert len(vertices) < 65535
        values = np.array(list(vertices), dtype="<f4")
        return values[:, 0].astype(int), values[:, 1:], np.array(indices, dtype="<u2")
    finally:
        bpy.data.meshes.remove(mesh)


def build_glb(out, suffix):
    """Replace only the grip primitive's streams. Retain the packaged animation and LODs."""
    raw = (MODELS / f"CSAW_13{suffix}.glb").read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    data = json.loads(raw[20:20 + size])
    body = memoryview(raw)[28 + size:]
    views = data["bufferViews"]
    blocks = [body[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in views]
    assert len(data["buffers"]) == 1
    accessors = data["accessors"]
    grip = next(n for n in data["nodes"] if n["name"] == "05_Grip")
    mesh = next(m for m in data["meshes"] if m["name"] == "05_Grip")
    p, = [p for p in mesh["primitives"] if data["materials"][p["material"]]["name"] == "08 • Stippled grip"]
    attr = p["attributes"]

    def stream(index, component):
        acc = accessors[index]
        view = acc["bufferView"]
        assert acc["componentType"] == component and not acc.get("byteOffset") and "byteStride" not in views[view]
        return np.frombuffer(blocks[view], "<f4" if component == 5126 else "<u2").reshape(-1, 3)

    pos = stream(attr["POSITION"], 5126)
    nor = stream(attr["NORMAL"], 5126)
    faces = stream(p["indices"], 5123)
    # GLB uses Y-up and stores coordinates relative to the module pivot.
    # Preserve sub-pixel bevels when adding the pivot offset before projection.
    world = pos.astype(np.float64) + grip["translation"]
    uv = np.column_stack(project(*world.T)).astype("<f4")
    assert uv.min() > 0 and uv.max() < 1
    ids, tangents, idx = split_tangents(pos, nor, faces, uv)
    assert np.array_equal(ids[idx], faces.ravel())
    assert np.all(np.ptp(tangents[idx, 3].reshape(-1, 3), axis=1) == 0)
    for index, values in [(attr["POSITION"], pos[ids]), (attr["NORMAL"], nor[ids]), (p["indices"], idx)]:
        acc = accessors[index]
        blocks[acc["bufferView"]] = values.tobytes()
        acc["count"] = len(values)
    for name, values in [("TEXCOORD_0", uv[ids]), ("TANGENT", tangents)]:
        attr[name] = len(accessors)
        accessors.append({"bufferView": len(views), "componentType": 5126,
                          "type": f"VEC{values.shape[1]}", "count": len(values)})
        views.append({"buffer": 0, "target": 34962})
        blocks.append(values.tobytes())

    tex = len(data["textures"])
    for name in MAPS:
        data["textures"].append({"source": len(data["images"])})
        data["images"].append({"name": name, "mimeType": "image/png", "bufferView": len(views)})
        views.append({"buffer": 0})
        blocks.append((out / "surface" / (name + ".png")).read_bytes())
    p["material"] = len(data["materials"])
    data["materials"].append({
        "name": FINISH, "doubleSided": True, "normalTexture": {"index": tex + 2},
        "pbrMetallicRoughness": {"metallicFactor": 0, "baseColorTexture": {"index": tex},
                                 "metallicRoughnessTexture": {"index": tex + 1}},
    })
    root = next(n for n in data["nodes"] if n["name"] == "CSAW")
    root["extras"]["purpose"] = bpy.data.objects["CSAW"]["purpose"]
    data["asset"]["generator"] += " + CSAW grip14"
    payload = bytearray()
    for view, block in zip(views, blocks, strict=True):
        payload.extend(b"\0" * (-len(payload) % 4))
        view.update(byteOffset=len(payload), byteLength=len(block))
        payload.extend(block)
    data["buffers"][0]["byteLength"] = len(payload)
    payload.extend(b"\0" * (-len(payload) % 4))
    meta = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    meta += b" " * (-len(meta) % 4)
    with (out / f"CSAW_14{suffix}.glb").open("wb") as f:
        f.write(struct.pack("<4sIII4s", b"glTF", 2, len(meta) + len(payload) + 28, len(meta), b"JSON"))
        f.write(meta)
        f.write(struct.pack("<I4s", len(payload), b"BIN\0"))
        f.write(payload)


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in background Blender to keep your current scene open.")
    renders = ROOT / "renders"
    renders.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix="grip14-", dir=renders))
    (output / "surface").mkdir()
    make_maps(output / "surface")
    build_scene(output)
    for suffix in ("", "_Lite"):
        build_glb(output, suffix)
    print("Rebuilt artwork", output)
