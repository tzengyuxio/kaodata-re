import random

from PIL import Image

from steam_san_ui import decode4, encode4, indices, patch


def test_planar_round_trip():
    rnd = random.Random(1)
    raw = bytes(rnd.randrange(256) for _ in range(32 * 18 // 2))
    assert encode4(decode4(raw, 32, 18), 32, 18) == raw
    # plane 0 is bit 0, the first byte's top bit is the leftmost pixel
    assert decode4(bytes([0x80, 0, 0, 0x80]), 8, 1) == bytes([9, 0, 0, 0, 0, 0, 0, 0])


def test_patch_keeps_size(tmp_path):
    pal = [v for k in range(16) for v in (k * 16, k, 255 - k)] + [0] * 720
    part = ("p", 4, 8, 2, 4, "")
    im = Image.new("RGB", (8, 2), tuple(pal[3 * 5:3 * 5 + 3]))
    im.save(tmp_path / "p.png")
    data = bytes(range(20))
    out = patch(data, [part], {"p": tmp_path / "p.png"}, pal)
    assert len(out) == len(data) and out[:4] == data[:4] and out[12:] == data[12:]
    assert decode4(out[4:12], 8, 2) == bytes([5] * 16)
    assert indices(Image.open(tmp_path / "p.png"), part, pal) == bytes([5] * 16)
