#!/usr/bin/env python3
"""
赤焰远征 · 资源压缩与加密打包工具 (assets/ -> build/assets.pak)
- 不透明背景图：合理分辨率上限 + 高质 JPEG(q=84)
- 透明精灵/UI/图标：合理分辨率上限 + 256色 RGBA 调色板无损透明优化 PNG
- 打包为 LPAK 单文件加密包（SplitMix64 流加密 + 索引表加密），二进制中零明文 PNG/JPEG 头
"""
import io
import os
import struct
import sys
from PIL import Image

MASTER_KEY = 0x5A3F9C1E84B27D65
INDEX_KEY = 0x7A4E91C35B2D8F17
MASK64 = (1 << 64) - 1


def splitmix64(state: int) -> tuple[int, int]:
    state = (state + 0x9E3779B97F4A7C15) & MASK64
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    z = (z ^ (z >> 31)) & MASK64
    return state, z


def xor_stream(data: bytes, seed: int) -> bytes:
    out = bytearray(len(data))
    state = seed & MASK64
    n = len(data)
    i = 0
    while i < n:
        state, rnd = splitmix64(state)
        for b in range(8):
            if i >= n:
                break
            out[i] = data[i] ^ ((rnd >> (b * 8)) & 0xFF)
            i += 1
    return bytes(out)


def fnv1a32(s: bytes) -> int:
    h = 2166136261
    for b in s:
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def max_dims_for(rel: str) -> tuple[int, int]:
    if rel == "assets/icon.png":
        return (64, 64)
    if rel.startswith("assets/icons/"):
        return (128, 128)
    if rel.startswith("assets/portraits/"):
        return (256, 256)
    if rel.startswith("assets/heroes/") or rel.startswith("assets/monsters/"):
        return (384, 384)
    if rel.startswith("assets/maps/"):
        return (960, 540)
    if rel.startswith("assets/bg/") or rel == "assets/ui/main_bg.png":
        return (1280, 720)
    return (512, 512)


def optimize_image(path: str, rel: str) -> bytes:
    raw = open(path, "rb").read()
    try:
        im = Image.open(io.BytesIO(raw))
    except Exception:
        return raw

    mw, mh = max_dims_for(rel)
    if im.width > mw or im.height > mh:
        im.thumbnail((mw, mh), Image.Resampling.LANCZOS)

    has_alpha = im.mode in ("RGBA", "LA") or ("transparency" in im.info)
    if has_alpha:
        rgba = im.convert("RGBA")
        alpha_min, _ = rgba.getchannel("A").getextrema()
        has_alpha = alpha_min < 250
    else:
        rgba = None

    candidates = [raw]
    if not has_alpha:
        # Opaque backgrounds / maps / panel textures -> high-quality JPEG
        rgb = im.convert("RGB")
        buf = io.BytesIO()
        q = 82 if rel.startswith("assets/maps/") else 85
        rgb.save(buf, format="JPEG", quality=q, optimize=True, subsampling=1)
        candidates.append(buf.getvalue())
    else:
        # Transparent sprites / icons / frames -> quantized 256-color RGBA PNG
        q_im = rgba.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
        buf = io.BytesIO()
        q_im.save(buf, format="PNG", optimize=True, compress_level=9)
        candidates.append(buf.getvalue())

    best = min(candidates, key=len)
    return best


def main() -> int:
    src_dir = sys.argv[1] if len(sys.argv) > 1 else "assets"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "build/assets.pak"

    files = []
    for root, _, names in os.walk(src_dir):
        for fn in sorted(names):
            if fn.startswith("."):
                continue
            full = os.path.join(root, fn)
            rel = full.replace("\\", "/")
            # Skip binary OS icon containers (.ico/.icns); keep assets/icon.png (64x64) for custom titlebar emblem
            if rel in ("assets/icon.ico", "assets/icon.icns"):
                continue
            files.append((rel, full))
    files.sort(key=lambda x: x[0])

    raw_total = 0
    opt_total = 0
    entries = []
    for rel, full in files:
        raw_total += os.path.getsize(full)
        opt = optimize_image(full, rel)
        opt_total += len(opt)
        salt = fnv1a32(rel.encode("utf-8"))
        entries.append((rel.encode("utf-8"), opt, salt))

    # Build plaintext index table first to know its exact byte size
    # Header: 4B magic 'LPAK' + 4B count + 4B indexLen
    index_plain_size = sum(2 + len(p) + 4 + 4 + 4 for p, _, _ in entries)
    header_size = 12
    data_cursor = header_size + index_plain_size

    idx_buf = bytearray()
    payload_chunks = []
    for p_bytes, opt, salt in entries:
        dlen = len(opt)
        idx_buf += struct.pack("<H", len(p_bytes))
        idx_buf += p_bytes
        idx_buf += struct.pack("<III", data_cursor, dlen, salt)
        seed = (MASTER_KEY ^ ((salt & 0xFFFFFFFF) << 32) ^ (dlen & 0xFFFFFFFF)) & MASK64
        payload_chunks.append(xor_stream(opt, seed))
        data_cursor += dlen

    idx_enc = xor_stream(bytes(idx_buf), INDEX_KEY ^ (len(entries) * 0x9E3779B1))

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(b"LPAK")
        f.write(struct.pack("<II", len(entries), len(idx_enc)))
        f.write(idx_enc)
        for chunk in payload_chunks:
            f.write(chunk)

    pak_size = os.path.getsize(out_path)
    ratio = (1.0 - pak_size / max(1, raw_total)) * 100.0
    print(f"Packed {len(entries)} assets: {raw_total/1024/1024:.2f} MB -> {pak_size/1024/1024:.2f} MB (-{ratio:.1f}%) -> {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
