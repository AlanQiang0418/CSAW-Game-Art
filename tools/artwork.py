"""Shared I/O for the existing CSAW artwork packages. Run in Blender."""
import json
import struct
import zlib

import bpy
import numpy as np
from mathutils import Vector


def write_png(path, pixels):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    header = struct.pack(">IIBBBBB", pixels.shape[1], pixels.shape[0], 8, 2, 0, 0, 0)
    rgb = np.clip(np.rint(pixels), 0, 255).astype(np.uint8)
    rows = b"".join(b"\0" + row.tobytes() for row in rgb)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def surface_material(folder, name, maps, version, preview, metallic_map=False):
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    mat.diffuse_color = preview
    mat.roughness = 0.63
    tree = mat.node_tree
    shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.location = (0, 330)
    shader.inputs["Metallic"].default_value = 0
    uv = tree.nodes.new("ShaderNodeTexCoord")
    uv.location = (-1020, 100)
    textures = []
    for name, level in zip(maps, [500, 130, -240]):
        image = bpy.data.images.load(str(folder / (name + ".png")))
        image.name = version + " / " + name
        image.colorspace_settings.name = "sRGB" if name == maps[0] else "Non-Color"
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
    if metallic_map:
        tree.links.new(split.outputs[2], shader.inputs["Metallic"])
    tree.links.new(textures[2], normal.inputs["Color"])
    tree.links.new(normal.outputs["Normal"], shader.inputs["Normal"])
    return mat


def split_tangents(positions, normals, faces, uv):
    """Run Blender's MikkTSpace on the original triangles, including the Lite mesh."""
    mesh = bpy.data.meshes.new("Artwork tangents")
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


def load_glb(path):
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    data = json.loads(raw[20:20 + size])
    body = memoryview(raw)[28 + size:]
    views = data["bufferViews"]
    blocks = [body[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in views]
    assert len(data["buffers"]) == 1
    return data, blocks


def save_glb(path, data, blocks):
    views = data["bufferViews"]
    payload = bytearray()
    for view, block in zip(views, blocks, strict=True):
        payload.extend(b"\0" * (-len(payload) % 4))
        view.update(byteOffset=len(payload), byteLength=len(block))
        payload.extend(block)
    data["buffers"][0]["byteLength"] = len(payload)
    payload.extend(b"\0" * (-len(payload) % 4))
    meta = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    meta += b" " * (-len(meta) % 4)
    with path.open("wb") as f:
        f.write(struct.pack("<4sIII4s", b"glTF", 2, len(meta) + len(payload) + 28, len(meta), b"JSON"))
        f.write(meta)
        f.write(struct.pack("<I4s", len(payload), b"BIN\0"))
        f.write(payload)
