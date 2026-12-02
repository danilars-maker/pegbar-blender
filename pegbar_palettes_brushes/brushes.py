# SPDX-License-Identifier: GPL-3.0-or-later
# Pegbar by Coffee Cat — import brush tips and grains from Photoshop (.abr) and Procreate (.brush/.brushset)
# into Grease Pencil materials (stamped "dots" strokes or textured lines).

import os
import re
import struct
import tempfile
import zipfile
import plistlib

import numpy as np

# ---------------------------------------------------------------------------
# Photoshop ABR (versions 6.x, the format used since Photoshop 7/CS)
# ---------------------------------------------------------------------------


def _packbits(data, n):
    out = bytearray()
    i = 0
    while len(out) < n and i < len(data):
        c = data[i]
        i += 1
        if c < 128:
            out += data[i:i + c + 1]
            i += c + 1
        elif c > 128:
            out += bytes([data[i]]) * (257 - c)
            i += 1
    return bytes(out[:n]).ljust(n, b"\0")


def _read_channel(d, p, h, w, depth, comp):
    if comp == 0:
        bpp = max(1, depth // 8)
        n = h * w * bpp
        a = np.frombuffer(d[p:p + n], dtype=">u2" if bpp == 2 else "u1").reshape(h, w)
        return (a >> 8).astype("u1") if bpp == 2 else a
    counts = struct.unpack(">%dH" % h, d[p:p + 2 * h])
    p += 2 * h
    rows = []
    for c in counts:
        rows.append(_packbits(d[p:p + c], w))
        p += c
    return np.frombuffer(b"".join(rows), "u1").reshape(h, w)


def _sections(d):
    out = {}
    i = 4
    while i < len(d) - 12:
        key = d[i + 4:i + 8].decode("latin-1")
        ln = struct.unpack(">I", d[i + 8:i + 12])[0]
        out[key] = (i + 12, i + 12 + ln)
        i += 12 + ln
    return out


def _ustr(d, p):
    n = struct.unpack(">I", d[p:p + 4])[0]
    return d[p + 4:p + 4 + 2 * n].decode("utf-16-be", "ignore").rstrip("\x00"), p + 4 + 2 * n


def _abr_samples(d, a, b, sub):
    tips = {}
    p = a
    while p < b - 4:
        size = struct.unpack(">I", d[p:p + 4])[0]
        p += 4
        end = p + size + ((4 - size % 4) % 4)
        q = p
        n = d[q]
        uid = d[q + 1:q + 1 + n].decode("latin-1", "ignore").lstrip("$")
        q += 1 + n
        q += 10 if sub == 1 else 264
        t, l, bo, r = struct.unpack(">4i", d[q:q + 16])
        q += 16
        depth = struct.unpack(">H", d[q:q + 2])[0]
        comp = d[q + 2]
        q += 3
        try:
            tips[uid] = _read_channel(d, q, bo - t, r - l, depth, comp)
        except (ValueError, struct.error):
            pass
        p = end
    return tips


def _abr_patterns(d, a, b):
    pats = {}
    p = a
    while p < b - 4:
        size = struct.unpack(">I", d[p:p + 4])[0]
        start = p + 4
        end = start + size + ((4 - size % 4) % 4)
        try:
            q = start
            _ver, mode = struct.unpack(">II", d[q:q + 8])
            q += 8 + 4
            name, q = _ustr(d, q)
            n = d[q]
            uid = d[q + 1:q + 1 + n].decode("latin-1", "ignore")
            q += 1 + n
            if mode == 2:
                q += 768 + 4
            q += 8 + 16
            nch = struct.unpack(">I", d[q:q + 4])[0]
            q += 4
            chans = []
            for _ in range(nch + 2):
                if q >= end:
                    break
                written, clen = struct.unpack(">II", d[q:q + 8])
                q += 8
                if not written or clen == 0:
                    continue
                cend = q + clen
                q += 4
                t, l, bo, r = struct.unpack(">4i", d[q:q + 16])
                q += 16
                depth = struct.unpack(">H", d[q:q + 2])[0]
                comp = d[q + 2]
                q += 3
                chans.append(_read_channel(d, q, bo - t, r - l, depth, comp))
                q = cend
            if chans:
                gray = np.mean(np.dstack(chans[:3]), axis=2) if len(chans) >= 3 else chans[0]
                pats[uid] = (name, gray.astype("u1"))
        except (ValueError, struct.error, IndexError):
            pass
        p = end
    return pats


def _abr_presets(d, a, b):
    """Walk the descriptor and pull out: preset name, diameter, spacing, tip id, texture id."""
    seg = d[a:b]
    tokens = []
    for m in re.finditer(rb"Nm  TEXT|Dmtr|Spcn|sampledData|Idnt", seg):
        k = m.group(0)
        if k == b"Nm  TEXT":
            tokens.append(("name", _ustr(seg, m.end())[0]))
        elif k in (b"Dmtr", b"Spcn"):
            v = seg[m.end():m.end() + 16]
            if v[:4] == b"UntF":
                tokens.append((k.decode(), struct.unpack(">d", v[8:16])[0]))
        elif k == b"sampledData":
            if seg[m.end():m.end() + 4] == b"TEXT":
                tokens.append(("tip", _ustr(seg, m.end() + 4)[0]))
        elif k == b"Idnt":
            if seg[m.end():m.end() + 4] == b"TEXT":
                tokens.append(("tex", _ustr(seg, m.end() + 4)[0]))
    presets = []
    cur = None
    for i, (kind, val) in enumerate(tokens):
        nxt = tokens[i + 1][0] if i + 1 < len(tokens) else None
        if kind == "name" and nxt == "Dmtr":
            cur = {"name": val.strip(), "diameter": None, "spacing": 25.0, "tip": None, "tex": None}
            presets.append(cur)
        elif cur is None:
            continue
        elif kind == "Dmtr" and cur["diameter"] is None:
            cur["diameter"] = val
        elif kind == "Spcn":
            cur["spacing"] = val
        elif kind == "tip":
            cur["tip"] = val
        elif kind == "tex":
            cur["tex"] = val
    return presets


def read_abr(path):
    """Return a list of brushes: {name, tip (uint8 alpha array or None), grain (array or None), spacing, diameter}."""
    d = open(path, "rb").read()
    ver, sub = struct.unpack(">HH", d[:4])
    if ver not in (6, 7, 10):
        raise ValueError(f"ABR version {ver} is not supported yet (only Photoshop 7 and newer)")
    secs = _sections(d)
    tips = _abr_samples(d, *secs["samp"], sub) if "samp" in secs else {}
    pats = _abr_patterns(d, *secs["patt"]) if "patt" in secs else {}
    presets = _abr_presets(d, *secs["desc"]) if "desc" in secs else []
    out = []
    used_tips = set()
    for p in presets:
        tip = tips.get(p["tip"]) if p["tip"] else None
        if p["tip"]:
            used_tips.add(p["tip"])
        grain = pats.get(p["tex"], (None, None))[1] if p["tex"] else None
        out.append({"name": p["name"], "tip": tip, "grain": 255 - grain if grain is not None else None,
                    "spacing": p["spacing"], "diameter": p["diameter"]})
    for uid, tip in tips.items():  # tips without a preset
        if uid not in used_tips:
            out.append({"name": f"Tip {uid[:8]}", "tip": tip, "grain": None, "spacing": 25.0, "diameter": None})
    if not presets:
        for uid, (name, g) in pats.items():
            out.append({"name": name, "tip": None, "grain": 255 - g, "spacing": 25.0, "diameter": None})
    return out


# ---------------------------------------------------------------------------
# Procreate .brush / .brushset (zip archives with Shape.png, Grain.png, Brush.archive)
# ---------------------------------------------------------------------------

def _procreate_name(raw, fallback):
    try:
        pl = plistlib.loads(raw)
        objs = pl.get("$objects", [])
        for o in objs:
            if isinstance(o, dict) and "name" in o:
                ref = o["name"]
                idx = ref.data if hasattr(ref, "data") else ref
                if isinstance(idx, int) and isinstance(objs[idx], str):
                    return objs[idx]
    except Exception:
        pass
    return fallback


def read_procreate(path, load_png):
    """`load_png(file_path) -> uint8 gray array` is supplied by Blender (no PIL there)."""
    out = []
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as tmp:
        folders = {}
        for n in z.namelist():
            base = os.path.basename(n)
            if base in ("Shape.png", "Grain.png", "Brush.archive"):
                folders.setdefault(os.path.dirname(n), {})[base] = n
        for i, (folder, files) in enumerate(sorted(folders.items())):
            name = os.path.basename(folder) or os.path.splitext(os.path.basename(path))[0]
            if "Brush.archive" in files:
                name = _procreate_name(z.read(files["Brush.archive"]), name)
            arrays = {}
            for key in ("Shape.png", "Grain.png"):
                if key in files:
                    fp = os.path.join(tmp, f"{i}_{key}")
                    with open(fp, "wb") as f:
                        f.write(z.read(files[key]))
                    arrays[key] = load_png(fp)
            if arrays:
                out.append({"name": name, "tip": arrays.get("Shape.png"), "grain": arrays.get("Grain.png"),
                            "spacing": 10.0, "diameter": None})
    return out
