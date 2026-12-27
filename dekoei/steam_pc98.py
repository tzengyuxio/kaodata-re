"""BIN resources of KOEI's Steam PC-98 emulator shell (三國志 San1.exe, 三國志II San2.exe, 信長の野望・全国版).

The EXE carries the PC-98 floppies as the RT_RCDATA-like resource type "BIN", name "FD" (D88 images, one after
another), and the shell settings as "CFG". Both use the same container; see notes/steam-pc98-shell.md.

  u32 1, u32 unpacked size, u32 CRC-32/BZIP2 of the unpacked data, u8 key byte, then the packed data:
  LZSS (Okumura, 4 KB window from 0xFEE, zero-filled) inside a three-stage byte cipher.

CFG is keyed with no string; FD with the title at CFG +4 (NUL-terminated Shift-JIS, e.g. 三國志 II).
Everything here is reversible: encode_bin() packs data the shell's decoder accepts.

  python steam_pc98.py <EXE> <OUTDIR>     writes <OUTDIR>/disk<n>.d88 and cfg.bin
"""
import os
import struct
import sys


def _seed(key: bytes | None, key_byte: int) -> int:
    a = 0
    if key is not None:
        a = 0xFF
        for c in key:
            a ^= c
    return ~(a ^ key_byte) & 0xFF


def _stream(seed: int, n: int):
    """Stage 1 key bytes: LCG s = (s * 4096 + 150889) % 714025, byte = s * 256 // 714025 (San2.exe 0x42E505)."""
    s = seed
    for _ in range(n):
        s = (s * 4096 + 0x24D69) % 0xAE529
        yield (s << 8) // 0xAE529


def decrypt(data: bytes, key: bytes | None, key_byte: int) -> bytes:
    """San2.exe 0x42E4B0: LCG XOR, then rotate left by ((previous byte >> 2) & 7), then XOR with the previous byte."""
    seed = _seed(key, key_byte)
    out = bytearray(c ^ k for c, k in zip(data, _stream(seed, len(data))))
    sh = (seed >> 2) & 7
    for i, c in enumerate(out):
        out[i] = (c << sh | c >> (8 - sh)) & 0xFF
        sh = (c >> 2) & 7
    prev = seed
    for i, c in enumerate(out):
        out[i] = c ^ prev
        prev = c
    return bytes(out)


def encrypt(data: bytes, key: bytes | None, key_byte: int) -> bytes:
    """Inverse of decrypt()."""
    seed = _seed(key, key_byte)
    out = bytearray(len(data))
    prev = seed
    for i, p in enumerate(data):
        prev = out[i] = p ^ prev
    sh = (seed >> 2) & 7
    for i, c in enumerate(out):
        out[i] = c = (c >> sh | c << (8 - sh)) & 0xFF
        sh = (c >> 2) & 7
    return bytes(c ^ k for c, k in zip(out, _stream(seed, len(out))))


def lzss_decode(src: bytes, size: int) -> bytes:
    """San2.exe 0x42E1C0. Flag bit 1 = literal; a pair is 12-bit window position and length (low nibble) + 3."""
    win = bytearray(4096)
    r, i, flags, out = 0xFEE, 0, 0, bytearray()
    while len(out) < size and i < len(src):
        flags >>= 1
        if not flags & 0x100:
            flags = src[i] | 0xFF00
            i += 1
        if flags & 1:
            c = src[i]
            i += 1
            out.append(c)
            win[r] = c
            r = (r + 1) & 0xFFF
        else:
            pos = src[i] | (src[i + 1] & 0xF0) << 4
            n = (src[i + 1] & 0xF) + 3
            i += 2
            for k in range(n):
                c = win[(pos + k) & 0xFFF]
                out.append(c)
                win[r] = c
                r = (r + 1) & 0xFFF
    return bytes(out[:size])


def lzss_encode(data: bytes) -> bytes:
    """Literal-only stream (9/8 of the input): valid for lzss_decode and the shell, no matching."""
    out = bytearray()
    for i in range(0, len(data), 8):
        out.append(0xFF)
        out += data[i:i + 8]
    return bytes(out)


_CRC = []
for _n in range(256):
    _c = _n << 24
    for _ in range(8):
        _c = (_c << 1 ^ 0x04C11DB7) if _c & 0x80000000 else _c << 1
    _CRC.append(_c & 0xFFFFFFFF)


def crc32(data: bytes) -> int:
    """CRC-32/BZIP2 (San2.exe 0x42E390)."""
    c = 0xFFFFFFFF
    for x in data:
        c = (c << 8 & 0xFFFFFFFF) ^ _CRC[c >> 24 ^ x]
    return ~c & 0xFFFFFFFF


def decode_bin(res: bytes, key: bytes | None) -> bytes:
    """San2.exe 0x413070."""
    ver, size, crc = struct.unpack_from("<III", res)
    assert ver == 1, ver
    data = lzss_decode(decrypt(res[13:], key, res[12]), size)
    assert crc32(data) == crc, "CRC mismatch"
    return data


def encode_bin(data: bytes, key: bytes | None, key_byte: int = 0) -> bytes:
    return struct.pack("<IIIB", 1, len(data), crc32(data), key_byte) + encrypt(lzss_encode(data), key, key_byte)


def pe_resource(exe: bytes, rtype: str, name: str) -> bytes:
    """Raw bytes of a named resource (named type, named entry, first language)."""
    pe = struct.unpack_from("<I", exe, 0x3C)[0]
    nsec, opt = struct.unpack_from("<H12xH", exe, pe + 6)
    rsrc_rva = struct.unpack_from("<I", exe, pe + 24 + 96 + 2 * 8)[0]  # data directory 2 (resources), PE32
    secs = [struct.unpack_from("<8xIIII", exe, pe + 24 + opt + 40 * k) for k in range(nsec)]

    def off(rva):
        for vsize, va, rsize, raw in secs:
            if va <= rva < va + max(vsize, rsize):
                return rva - va + raw
        raise ValueError(hex(rva))

    base = off(rsrc_rva)

    def entries(d):
        named, ids = struct.unpack_from("<12xHH", exe, base + d)
        for k in range(named + ids):
            n, t = struct.unpack_from("<II", exe, base + d + 16 + 8 * k)
            label = None
            if n & 0x80000000:
                p = base + (n & 0x7FFFFFFF)
                ln = struct.unpack_from("<H", exe, p)[0]
                label = exe[p + 2:p + 2 + 2 * ln].decode("utf-16-le")
            yield label, t

    for tname, t in entries(0):
        if tname == rtype:
            for ename, e in entries(t & 0x7FFFFFFF):
                if ename == name:
                    lang = next(entries(e & 0x7FFFFFFF))[1]
                    rva, size = struct.unpack_from("<II", exe, base + lang)
                    return exe[off(rva):off(rva) + size]
    raise KeyError(f"{rtype}/{name}")


def read_cfg(exe: bytes) -> bytes:
    return decode_bin(pe_resource(exe, "BIN", "CFG"), None)


def fd_key(cfg: bytes) -> bytes:
    return cfg[4:cfg.index(0, 4)]


def read_disks(exe: bytes) -> list[bytes]:
    """The D88 images of BIN/FD, split by each image's size field (+0x1C)."""
    fd = decode_bin(pe_resource(exe, "BIN", "FD"), fd_key(read_cfg(exe)))
    disks, o = [], 0
    while o < len(fd):
        n = struct.unpack_from("<I", fd, o + 0x1C)[0]
        disks.append(fd[o:o + n])
        o += n
    return disks


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    exe = open(sys.argv[1], "rb").read()
    os.makedirs(sys.argv[2], exist_ok=True)
    with open(os.path.join(sys.argv[2], "cfg.bin"), "wb") as f:
        f.write(read_cfg(exe))
    for n, d in enumerate(read_disks(exe)):
        with open(os.path.join(sys.argv[2], f"disk{n}.d88"), "wb") as f:
            f.write(d)
        label = d[:17].split(b"\0")[0].decode("cp932")
        print(f"disk{n}.d88  {len(d)}  {label}")
