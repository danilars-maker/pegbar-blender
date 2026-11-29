"""Minimal layered PSD writer for Pegbar (8-bit RGB, RLE, layer groups).

write_psd(path, width, height, items) where items is a list from bottom to top of:
  {"type": "layer", "name": str, "rgba": numpy uint8 (h, w, 4) or None, "visible": bool}
  {"type": "group_start", "name": str}   # opens a group: layers that follow go inside it
  {"type": "group_end"}                   # closes the last open group
The pixels of a layer cover the whole canvas; they are cropped to their visible part.
"""
import struct


def _packbits(row):
    """PackBits (Apple RLE) for one row of uint8 values."""
    import numpy as np
    n = len(row)
    if n == 0:
        return b""
    data = row.tobytes()
    change = np.flatnonzero(np.diff(row)) + 1
    starts = np.concatenate(([0], change))
    ends = np.concatenate((change, [n]))
    out = bytearray()
    lit_start = None

    def flush_literal(a, b):
        while a < b:
            k = min(128, b - a)
            out.append(k - 1)
            out.extend(data[a:a + k])
            a += k

    for s, e in zip(starts.tolist(), ends.tolist()):
        length = e - s
        if length >= 3:
            if lit_start is not None:
                flush_literal(lit_start, s)
                lit_start = None
            v = data[s]
            while length > 0:
                k = min(128, length)
                if k >= 2:
                    out.append((257 - k) & 0xFF)
                    out.append(v)
                else:
                    out.append(0)
                    out.append(v)
                length -= k
        elif lit_start is None:
            lit_start = s
    if lit_start is not None:
        flush_literal(lit_start, n)
    return bytes(out)


def _rle_channel(plane):
    """Channel data with RLE: compression flag, row byte counts, rows."""
    rows = [_packbits(plane[y]) for y in range(plane.shape[0])]
    head = struct.pack(">H", 1) + b"".join(struct.pack(">H", len(r)) for r in rows)
    return head + b"".join(rows)


def _pascal(name):
    raw = name.encode("latin-1", "replace")[:255]
    s = bytes([len(raw)]) + raw
    pad = (4 - len(s) % 4) % 4
    return s + b"\0" * pad


def _block(key, payload):
    if len(payload) % 2:
        payload += b"\0"
    return b"8BIM" + key + struct.pack(">I", len(payload)) + payload


def _luni(name):
    text = name.encode("utf-16-be")
    payload = struct.pack(">I", len(name)) + text
    while len(payload) % 4:
        payload += b"\0"
    return _block(b"luni", payload)


def _record(name, rect, channels, visible, section=None):
    """Layer record bytes and channel data bytes."""
    top, left, bottom, right = rect
    rec = struct.pack(">iiiiH", top, left, bottom, right, len(channels))
    for cid, cdata in channels:
        rec += struct.pack(">hI", cid, len(cdata))
    flags = 0 if visible else 2
    if section is not None:
        flags |= 0x18
    extra = struct.pack(">I", 0) + struct.pack(">I", 0) + _pascal(name) + _luni(name)
    if section is not None:
        extra += _block(b"lsct", struct.pack(">I", section))
    rec += b"8BIM" + b"norm" + struct.pack(">BBBB", 255, 0, flags, 0)
    rec += struct.pack(">I", len(extra)) + extra
    data = b"".join(c for _cid, c in channels)
    return rec, data


def _empty_channels():
    return [(cid, struct.pack(">H", 0)) for cid in (-1, 0, 1, 2)]


def _layer_from_rgba(rgba):
    import numpy as np
    if rgba is None:
        return (0, 0, 0, 0), _empty_channels()
    alpha = rgba[..., 3]
    ys = np.flatnonzero(alpha.any(axis=1))
    if len(ys) == 0:
        return (0, 0, 0, 0), _empty_channels()
    xs = np.flatnonzero(alpha.any(axis=0))
    t, b, l, r = int(ys[0]), int(ys[-1]) + 1, int(xs[0]), int(xs[-1]) + 1
    crop = np.ascontiguousarray(rgba[t:b, l:r])
    channels = [(-1, _rle_channel(crop[..., 3]))]
    for cid in (0, 1, 2):
        channels.append((cid, _rle_channel(crop[..., cid])))
    return (t, l, b, r), channels


def write_psd(path, width, height, items):
    import numpy as np
    records, datas = [], []
    stack = []
    for it in items:
        kind = it["type"]
        if kind == "group_start":
            rec, data = _record("</Layer group>", (0, 0, 0, 0), _empty_channels(), False, section=3)
            records.append(rec)
            datas.append(data)
            stack.append(it["name"])
        elif kind == "group_end":
            name = stack.pop()
            rec, data = _record(name, (0, 0, 0, 0), _empty_channels(), True, section=1)
            records.append(rec)
            datas.append(data)
        else:
            rect, channels = _layer_from_rgba(it.get("rgba"))
            rec, data = _record(it["name"], rect, channels, it.get("visible", True))
            records.append(rec)
            datas.append(data)
    while stack:   # close groups left open
        rec, data = _record(stack.pop(), (0, 0, 0, 0), _empty_channels(), True, section=1)
        records.append(rec)
        datas.append(data)

    info = struct.pack(">h", len(records)) + b"".join(records) + b"".join(datas)
    if len(info) % 2:
        info += b"\0"
    layer_info = struct.pack(">I", len(info)) + info
    lmi = layer_info + struct.pack(">I", 0)       # no global layer mask
    layer_and_mask = struct.pack(">I", len(lmi)) + lmi

    # merged image: white paper
    white = np.full(width, 255, dtype=np.uint8)
    row = _packbits(white)
    counts = struct.pack(">H", len(row)) * (height * 3)
    merged = struct.pack(">H", 1) + counts + row * (height * 3)

    header = b"8BPS" + struct.pack(">H", 1) + b"\0" * 6 + struct.pack(">HIIHH", 3, height, width, 8, 3)
    with open(path, "wb") as f:
        f.write(header)
        f.write(struct.pack(">I", 0))          # color mode data
        f.write(struct.pack(">I", 0))          # image resources
        f.write(layer_and_mask)
        f.write(merged)
