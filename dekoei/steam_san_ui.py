"""Sound-mode pictures of the Steam 三國志IV／V 威力加強版 (Windows): decode to PNG and write back.

The files are raw pictures at fixed offsets (no header, no compression); the EXE reads each part with a seek and a
fixed size, so a patched file must keep its size. 4-bit parts are packed planar (row, 8-pixel group, 4 plane bytes,
plane 0 = bit 0), the 800 x 592 background of V is 1 byte per pixel. See notes/san5.md and notes/san4.md
"Steam 版音效模式".

Palettes are in the EXE, 3 bytes per colour in the order B, R, G (V: 256 x 8-bit at San5WPK.exe 0xC4B60;
IV: 16 x 4-bit at San4WPK.exe 0xEE108). The game puts table entry k at hardware index k + 16, so a 4-bit pixel v is
entry v and a byte b of V's background is entry b - 16. 4-bit parts drawn over something treat colour 0 as clear.

  python steam_san_ui.py export <GAME_DIR> <OUT_DIR>            PNGs and layout.csv per file
  python steam_san_ui.py import <GAME_DIR> <PNG_DIR> <OUT_DIR>  patched copies of the files in OUT_DIR

PNGs are indexed with the game palette; import takes the indices of an indexed PNG as they are, and maps the
colours of an RGB(A) PNG to palette entries by exact match.
"""
import csv
import os
import sys

from PIL import Image

# (part, offset, width, height, bits, note); buttons: normal state, the pressed one is the same part + PRESSED
SOUNDGRP = [
    ("button0-power", 0x0000, 32, 32, 4, "x 288 y 112"),
    ("button1-stop", 0x0200, 32, 32, 4, "x 248 y 208"),
    ("button2-play", 0x0400, 32, 32, 4, "x 288 y 208"),
    ("button3-next", 0x0600, 32, 16, 4, "x 248 y 176"),
    ("button4-prev", 0x0700, 32, 16, 4, "x 216 y 176"),
    ("button0-power-pressed", 0x0800, 32, 32, 4, ""),
    ("button1-stop-pressed", 0x0A00, 32, 32, 4, ""),
    ("button2-play-pressed", 0x0C00, 32, 32, 4, ""),
    ("button3-next-pressed", 0x0E00, 32, 16, 4, ""),
    ("button4-prev-pressed", 0x0F00, 32, 16, 4, ""),
] + [(f"digit{d}", 0x1000 + d * 0x90, 16, 18, 4, "track number, x 288/304 y 168") for d in range(10)] + [
    ("screen", 0x15A0, 640, 400, 4, "640 x 400 at the centre, colour 0 clear; the four text buttons are here"),
    ("background", 0x209A0, 800, 592, 8, "800 x 592 at the centre, 1 byte per pixel"),
]
SMODE1 = [("screen", 0, 640, 400, 4, "whole screen with the four text buttons")]
SMODE2 = [
    ("tune", 0x0000, 32, 32, 4, "not drawn by the sound-mode code"),
    ("tune-pressed", 0x0900, 32, 32, 4, "not drawn by the sound-mode code"),
    ("digit-all", 0x1200, 16, 18, 4, "all segments lit; not drawn by the sound-mode code"),
    ("button0-power", 0x0200, 32, 32, 4, "x 232 y 112"),
    ("button1-stop", 0x0400, 32, 32, 4, "x 192 y 208"),
    ("button2-play", 0x0600, 32, 32, 4, "x 232 y 208"),
    ("button3-up", 0x0800, 16, 16, 4, "x 192 y 160"),
    ("button4-down", 0x0880, 16, 16, 4, "x 192 y 176"),
    ("button0-power-pressed", 0x0B00, 32, 32, 4, ""),
    ("button1-stop-pressed", 0x0D00, 32, 32, 4, ""),
    ("button2-play-pressed", 0x0F00, 32, 32, 4, ""),
    ("button3-up-pressed", 0x1100, 16, 16, 4, ""),
    ("button4-down-pressed", 0x1180, 16, 16, 4, ""),
] + [(f"digit{d}", 0x1290 + d * 0x90, 16, 18, 4, "track number, x 224/240 y 170") for d in range(10)]

# file -> (EXE, palette offset, colours, bits per channel, parts)
FILES = {
    "SOUNDGRP.S5": ("San5WPK.exe", 0xC4B60, 256, 8, SOUNDGRP),
    "SMODE1.S4": ("San4WPK.exe", 0xEE108, 16, 4, SMODE1),
    "SMODE2.S4": ("San4WPK.exe", 0xEE108, 16, 4, SMODE2),
}
HW_BASE = 16  # table entry k is hardware colour k + 16


def palette(game_dir, name):
    """768-byte RGB palette of the table entries (entry k at index k)."""
    exe, off, n, bits, _ = FILES[name]
    raw = open(os.path.join(game_dir, exe), "rb").read()[off:off + 3 * n]
    scale = 17 if bits == 4 else 1
    out = []
    for i in range(n):
        b, r, g = raw[3 * i:3 * i + 3]
        out += [r * scale, g * scale, b * scale]
    return out + [0] * (768 - len(out))


def decode4(buf, w, h):
    out = bytearray(w * h)
    for i in range(w * h // 8):
        planes = buf[4 * i:4 * i + 4]
        for x in range(8):
            m = 0x80 >> x
            out[8 * i + x] = sum(1 << p for p in range(4) if planes[p] & m)
    return bytes(out)


def encode4(pixels, w, h):
    out = bytearray(w * h // 2)
    for i in range(w * h // 8):
        for x in range(8):
            v = pixels[8 * i + x]
            for p in range(4):
                if v >> p & 1:
                    out[4 * i + p] |= 0x80 >> x
    return bytes(out)


def size(w, h, bits):
    return w * h * bits // 8


def to_image(data, part, pal):
    _, off, w, h, bits, _ = part
    raw = data[off:off + size(w, h, bits)]
    if bits == 4:
        im = Image.frombytes("P", (w, h), decode4(raw, w, h))
        im.putpalette(pal)
    else:  # hardware colour numbers: shift the palette by 16
        im = Image.frombytes("P", (w, h), raw)
        im.putpalette([0] * 3 * HW_BASE + pal[:768 - 3 * HW_BASE])
    return im


def indices(im, part, pal):
    """Colour numbers of a PNG for `part`, in the file's own numbering."""
    _, _, w, h, bits, _ = part
    if im.size != (w, h):
        raise ValueError(f"{part[0]}: size {im.size}, expected {(w, h)}")
    limit = 16 if bits == 4 else 256
    if im.mode == "P":
        px = bytes(im.getdata())
    else:
        lookup = {}
        for k in range(limit):
            c = tuple(pal[3 * k:3 * k + 3]) if bits == 4 else (
                tuple(pal[3 * (k - HW_BASE):3 * (k - HW_BASE) + 3]) if k >= HW_BASE else None)
            if c is not None:
                lookup.setdefault(c, k)
        rgba = im.convert("RGBA")
        missing = {c[:3] for c in rgba.getdata() if c[:3] not in lookup}
        if missing:
            raise ValueError(f"{part[0]}: colours not in the palette: {sorted(missing)[:8]}")
        px = bytes(lookup[c[:3]] for c in rgba.getdata())
    if max(px) >= limit:
        raise ValueError(f"{part[0]}: colour number {max(px)} out of range")
    return px


def export(game_dir, out):
    n = 0
    for name, (_, _, _, _, parts) in FILES.items():
        path = os.path.join(game_dir, name)
        if not os.path.exists(path):
            continue
        data, pal = open(path, "rb").read(), palette(game_dir, name)
        d = os.path.join(out, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "layout.csv"), "w", newline="", encoding="utf-8-sig") as f:
            wr = csv.writer(f)
            wr.writerow(["part", "offset", "width", "height", "bits", "note"])
            for part in parts:
                to_image(data, part, pal).save(os.path.join(d, part[0] + ".png"))
                wr.writerow([part[0], f"0x{part[1]:X}", part[2], part[3], part[4], part[5]])
                n += 1
    return n


def patch(data, parts, pngs, pal):
    """Return `data` with the parts that have a PNG in `pngs` (part name -> path) replaced; size unchanged."""
    out = bytearray(data)
    for part in parts:
        if part[0] not in pngs:
            continue
        _, off, w, h, bits, _ = part
        px = indices(Image.open(pngs[part[0]]), part, pal)
        out[off:off + size(w, h, bits)] = encode4(px, w, h) if bits == 4 else px
    assert len(out) == len(data)
    return bytes(out)


def import_(game_dir, png_dir, out):
    os.makedirs(out, exist_ok=True)
    done = []
    for name, (_, _, _, _, parts) in FILES.items():
        d = os.path.join(png_dir, name)
        if not os.path.isdir(d):
            continue
        pngs = {p[0]: os.path.join(d, p[0] + ".png") for p in parts if os.path.exists(os.path.join(d, p[0] + ".png"))}
        data = open(os.path.join(game_dir, name), "rb").read()
        new = patch(data, parts, pngs, palette(game_dir, name))
        open(os.path.join(out, name), "wb").write(new)
        done.append((name, len(pngs), sum(a != b for a, b in zip(data, new))))
    return done


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "export":
        print(export(sys.argv[2], sys.argv[3]), "parts")
    elif len(sys.argv) == 5 and sys.argv[1] == "import":
        for name, n, changed in import_(sys.argv[2], sys.argv[3], sys.argv[4]):
            print(f"{name}: {n} parts, {changed} bytes changed")
    else:
        print(__doc__)
        sys.exit(1)
