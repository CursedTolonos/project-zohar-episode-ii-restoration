"""Puts the "Restored" mark beside EPISODE II on the title screen of both discs.

The logos are yajima/title.bin (disc 1) and yajima/title2.bin (disc 2): 512 x 448 pictures
of raw RGBA, with the console's alpha, where 128 is opaque."""
import struct
import zlib
from pathlib import Path

import numpy as np

KEYS = ["yajima/title.bin", "yajima/title2.bin"]
MARK = Path(__file__).resolve().parent / "restored-mark.png"
PLACE = (292, 226)          # top left corner of the mark, right of the II
WIDTH, HEIGHT = 512, 448


def read_png(data):
    """An 8-bit RGBA, non-interlaced PNG as a height x width x 4 array."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Not a PNG picture")
    pos, idat, size = 8, [], None
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", body)
            if (depth, colour, interlace) != (8, 6, 0):
                raise ValueError("Unexpected PNG format")
            size = width, height
        elif kind == b"IDAT":
            idat.append(body)
        pos += 12 + length
    width, height = size
    raw = zlib.decompress(b"".join(idat))
    stride = width * 4
    out = bytearray(height * stride)
    prev = bytearray(stride)
    for y in range(height):
        kind = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if kind == 1:
                line[i] = (line[i] + a) & 255
            elif kind == 2:
                line[i] = (line[i] + b) & 255
            elif kind == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif kind == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
            elif kind:
                raise ValueError("Unexpected PNG filter")
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return np.frombuffer(bytes(out), np.uint8).reshape(height, width, 4)


def marked(logo):
    """The raw logo with the mark laid over it, in the same raw form."""
    if len(logo) != WIDTH * HEIGHT * 4:
        raise ValueError("Unexpected title picture size")
    base = np.frombuffer(logo, np.uint8).reshape(HEIGHT, WIDTH, 4).astype(np.float64)
    mark = read_png(MARK.read_bytes()).astype(np.float64) / 255
    x, y = PLACE
    h, w, _ = mark.shape
    under = base[y:y + h, x:x + w]
    a, b = mark[..., 3:], np.minimum(under[..., 3:] / 128, 1)
    alpha = a + b * (1 - a)
    colour = np.where(alpha > 0, (mark[..., :3] * 255 * a + under[..., :3] * b * (1 - a)) / np.maximum(alpha, 1e-9),
                      under[..., :3])
    out = base.copy()
    out[y:y + h, x:x + w] = np.concatenate([colour, alpha * 128], axis=2)
    return np.rint(out).clip(0, 255).astype(np.uint8).tobytes()
