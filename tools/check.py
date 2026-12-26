"""Check a downloaded release with the Python standard library. No network access."""
from __future__ import annotations
import base64
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"


def require(value: bool, message: str) -> None:
    if not value:
        raise ValueError(message)


def fingerprint(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_file_list() -> int:
    checked = set()
    for line in (ROOT / "SHA256SUMS.txt").read_text("utf-8").splitlines():
        sha, relative = line.split("  ", 1)
        f = (ROOT / relative).resolve()
        require(f.is_relative_to(ROOT) and f not in checked, "清单路径无效")
        require(fingerprint(f) == sha, "文件摘要不一致  " + relative)
        checked.add(f)
    require(len(checked) > 40, "清单条目不完整")
    return len(checked)


def verify_grip(data: dict, body: memoryview) -> None:
    panels = [(m["name"], p) for m in data["meshes"] for p in m["primitives"]
              if data["materials"][p["material"]]["name"] == "14 • Grip / molded stipple"]
    require(len(panels) == 1 and panels[0][0] == "05_Grip", "握把专用材质分配错误")
    primitive = panels[0][1]
    mat = data["materials"][primitive["material"]]
    pbr = mat["pbrMetallicRoughness"]
    for ref, expected in [(pbr["baseColorTexture"], "GripColor"),
                          (pbr["metallicRoughnessTexture"], "GripRoughness"),
                          (mat["normalTexture"], "GripNormal")]:
        source = data["textures"][ref["index"]]["source"]
        require(data["images"][source]["name"] == expected, "贴图接线错误  " + expected)

    def unpack(index, fmt):
        acc = data["accessors"][index]
        block = data["bufferViews"][acc["bufferView"]]
        expected = (5123, "SCALAR") if fmt == "<H" else (5126, "VEC" + fmt[1])
        require((acc["componentType"], acc["type"]) == expected, "握把属性格式错误")
        start = block.get("byteOffset", 0)
        offset = start + acc.get("byteOffset", 0)
        size = struct.calcsize(fmt)
        end = offset + acc["count"] * size
        require(block.get("byteStride", size) == size, "握把属性步长错误")
        require(0 <= start <= offset < end <= start + block["byteLength"] <= len(body), "握把数据越界")
        return list(struct.iter_unpack(fmt, body[offset:end]))

    attr = primitive["attributes"]
    count = data["accessors"][attr["POSITION"]]["count"]
    uv = unpack(attr["TEXCOORD_0"], "<2f")
    normals = unpack(attr["NORMAL"], "<3f")
    tangents = unpack(attr["TANGENT"], "<4f")
    require(len(uv) == len(normals) == len(tangents) == count, "握把顶点属性数不一致")
    require(all(0 < u < 1 and 0 < v < 1 for u, v in uv), "握把 UV 越界")
    for n, t in zip(normals, tangents):
        require(abs(math.hypot(*t[:3]) - 1) < 1e-5 and abs(t[3]) == 1, "握把切线长度或方向错误")
        require(abs(sum(a * b for a, b in zip(n, t[:3]))) < 1e-5, "握把切线与法线不垂直")
    indices = unpack(primitive["indices"], "<H")
    for i in range(0, len(indices), 3):
        a, b, c = (item[0] for item in indices[i:i + 3])
        require(tangents[a][3] == tangents[b][3] == tangents[c][3], "同一三角面切线方向不一致")
        (u, v), (s, t), (x, y) = uv[a], uv[b], uv[c]
        area = (s - u) * (y - v) - (x - u) * (t - v)
        require(area * tangents[a][3] < 0, "握把 UV 退化或切线方向错误")


def verify_model(path: Path) -> int:
    buf = path.read_bytes()
    tag, version, size, header_size, chunk = struct.unpack_from("<4sIII4s", buf)
    require((tag, version, size, chunk) == (b"glTF", 2, len(buf), b"JSON"), path.name)
    data = json.loads(buf[20:20+header_size])
    body_len, chunk = struct.unpack_from("<I4s", buf, 20+header_size)
    body = memoryview(buf)[28+header_size:]
    require(chunk == b"BIN\0" and len(body) == body_len, "无效的二进制区")
    require(not any("uri" in r for r in data["buffers"]), "发现外部缓冲区")
    counts = 0
    mapped = set()
    for mesh in data["meshes"]:
        for primitive in mesh["primitives"]:
            counts += data["accessors"][primitive["indices"]]["count"] // 3
            mat = data["materials"][primitive["material"]]
            if mat.get("normalTexture"):
                mapped.add(mat["name"])
                needed = {"POSITION", "NORMAL", "TEXCOORD_0", "TANGENT"}
                require(needed.issubset(primitive["attributes"]), "缺少 UV 或切线")
    if "_Cover" not in path.name:
        require(len(data["meshes"]) == 22 and data.get("animations"), "模块或动画缺失")
    if path.name.startswith(("CSAW_13", "CSAW_14")):
        is14 = path.name.startswith("CSAW_14")
        names = {"Graphite", "Satin", "Peen"}
        if is14:
            names.update({"GripColor", "GripRoughness", "GripNormal"})
            verify_grip(data, body)
        require(len(mapped) == (5 if is14 else 4), "贴图材质数量错误")
        require(len(data["images"]) == len(names) and {im["name"] for im in data["images"]} == names,
                "贴图数量或名称错误")
        for im in data["images"]:
            name = im["name"]
            block = data["bufferViews"][im["bufferView"]]
            a = block.get("byteOffset", 0)
            raw = body[a:a+block["byteLength"]]
            require(raw == (MODELS / "surface" / (name + ".png")).read_bytes(), "内嵌贴图不匹配")
    return counts


def main() -> None:
    count = verify_file_list()
    print(f"文件摘要    {count} 项通过")
    expected = {"CSAW_13.glb": 917692, "CSAW_13_Lite.glb": 454474, "CSAW_13_Cover.glb": 35152,
                "CSAW_14.glb": 917692, "CSAW_14_Lite.glb": 454474}
    require(all((MODELS / name).is_file() for name in expected), "缺少发布模型")
    for f in sorted(MODELS.glob("*.glb")):
        n = verify_model(f)
        require(n == expected.get(f.name, n), "三角面数量与记录不一致")
        print(f"{f.name}    {n:,} 个三角面")
    page = (ROOT / "viewer" / "compare.html").read_text("utf-8")
    for n in ("12", "13"):
        raw = (MODELS / f"CSAW_{n}_Cover.glb").read_bytes()
        require(base64.b64encode(raw).decode() in page, "扫光页与模型不一致")
    print("12/13 版扫光页、14 版握把材质及模型内嵌贴图通过校验")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, IndexError, struct.error) as err:
        sys.exit(f"检查失败    {err}")
