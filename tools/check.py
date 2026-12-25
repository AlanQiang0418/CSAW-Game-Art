"""Check a downloaded release with the Python standard library. No network access."""
from __future__ import annotations
import base64
import hashlib
import json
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
    if path.name.startswith("CSAW_13"):
        require(len(mapped) == 4 and len(data["images"]) == 3, "缺少外皮材质")
        for im in data["images"]:
            name = im["name"]
            require(name in {"Graphite", "Satin", "Peen"}, "贴图名错误")
            block = data["bufferViews"][im["bufferView"]]
            a = block.get("byteOffset", 0)
            raw = body[a:a+block["byteLength"]]
            require(raw == (MODELS / "surface" / (name + ".png")).read_bytes(), "内嵌贴图不匹配")
    return counts


def main() -> None:
    count = verify_file_list()
    print(f"文件摘要    {count} 项通过")
    expected = {"CSAW_13.glb": 917692, "CSAW_13_Lite.glb": 454474, "CSAW_13_Cover.glb": 35152}
    for f in sorted(MODELS.glob("*.glb")):
        n = verify_model(f)
        require(n == expected.get(f.name, n), "三角面数量与记录不一致")
        print(f"{f.name}    {n:,} 个三角面")
    page = (ROOT / "viewer" / "compare.html").read_text("utf-8")
    for n in ("12", "13"):
        raw = (MODELS / f"CSAW_{n}_Cover.glb").read_bytes()
        require(base64.b64encode(raw).decode() in page, "扫光页与模型不一致")
    print("两版扫光页模型及贴图通过校验")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, struct.error) as err:
        sys.exit(f"检查失败    {err}")
