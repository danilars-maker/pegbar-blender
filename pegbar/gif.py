# SPDX-License-Identifier: GPL-3.0-or-later
# Pegbar by Coffee Cat — tiny animated GIF writer (pure Python + numpy, no external libraries)

import struct
import numpy as np


def _palette():
    """216 web-safe colors + 40 grays = 256 colors, good for line animation."""
    lv = np.array([0, 51, 102, 153, 204, 255], dtype=np.uint8)
    cube = np.array([(r, g, b) for r in lv for g in lv for b in lv], dtype=np.uint8)
    grays = np.linspace(8, 247, 40).astype(np.uint8)
    gray = np.stack([grays, grays, grays], axis=1)
    return np.concatenate([cube, gray])


PALETTE = _palette()


def quantize(rgb):
    """rgb: (h, w, 3) uint8 -> (h, w) palette indices."""
    rgb = rgb.astype(np.int16)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    cube_idx = (np.rint(r / 51) * 36 + np.rint(g / 51) * 6 + np.rint(b / 51)).astype(np.int32)
    cube_col = PALETTE[cube_idx].astype(np.int16)
    err_cube = np.abs(cube_col - rgb).sum(axis=2)
    lum = (r + g + b) // 3
    gray_i = np.clip(np.rint((lum - 8) / (239 / 39)), 0, 39).astype(np.int32)
    gray_col = PALETTE[216 + gray_i].astype(np.int16)
    err_gray = np.abs(gray_col - rgb).sum(axis=2)
    return np.where(err_gray < err_cube, 216 + gray_i, cube_idx).astype(np.uint8)


def _lzw(indices, min_code=8):
    clear, end = 1 << min_code, (1 << min_code) + 1
    out, bitbuf, nbits = bytearray(), 0, 0
    code_size = min_code + 1

    def emit(code):
        nonlocal bitbuf, nbits
        bitbuf |= code << nbits
        nbits += code_size
        while nbits >= 8:
            out.append(bitbuf & 0xFF)
            bitbuf >>= 8
            nbits -= 8

    table = {bytes([i]): i for i in range(clear)}
    next_code = end + 1
    emit(clear)
    w = b""
    for k in indices.tobytes():
        wk = w + bytes([k])
        if wk in table:
            w = wk
            continue
        emit(table[w])
        if next_code < 4096:
            table[wk] = next_code
            next_code += 1
            if next_code > (1 << code_size) and code_size < 12:
                code_size += 1
        else:
            emit(clear)
            table = {bytes([i]): i for i in range(clear)}
            next_code = end + 1
            code_size = min_code + 1
        w = bytes([k])
    if w:
        emit(table[w])
    emit(end)
    if nbits:
        out.append(bitbuf & 0xFF)
    return bytes(out)


def write_gif(path, frames, delays_cs, loop=0):
    """frames: list of (h, w, 3) uint8 arrays; delays_cs: list of delays in 1/100 s."""
    h, w = frames[0].shape[:2]
    data = bytearray(b"GIF89a")
    data += struct.pack("<HHBBB", w, h, 0xF7, 0, 0)        # global color table, 256 colors
    data += PALETTE.tobytes()
    data += b"\x21\xFF\x0BNETSCAPE2.0\x03\x01" + struct.pack("<H", loop) + b"\x00"
    for frame, delay in zip(frames, delays_cs):
        data += b"\x21\xF9\x04\x04" + struct.pack("<H", max(2, int(delay))) + b"\x00\x00"
        data += b"\x2C" + struct.pack("<HHHHB", 0, 0, w, h, 0)
        data += b"\x08"
        lz = _lzw(quantize(frame))
        for i in range(0, len(lz), 255):
            chunk = lz[i:i + 255]
            data += bytes([len(chunk)]) + chunk
        data += b"\x00"
    data += b"\x3B"
    with open(path, "wb") as f:
        f.write(data)


def merge_holds(frames, fps):
    """Join identical consecutive frames into one longer GIF frame (smaller files)."""
    out, delays = [], []
    step = 100.0 / fps
    acc = 0.0
    for f in frames:
        if out and np.array_equal(out[-1], f):
            acc += step
            delays[-1] = round(acc)
        else:
            out.append(f)
            acc = step
            delays.append(round(acc))
    return out, delays
