"""Color palette readers and writers for Pegbar (no Blender imports, so it can be tested anywhere).

Every reader returns a list of (name, (r, g, b)) with sRGB components in 0..1.
Supported: Photoshop .aco and .ase, Procreate .swatches, GIMP/Krita/Inkscape .gpl, Krita .kpl,
Pegbar .json.
"""
import colorsys
import json
import os
import struct
import xml.etree.ElementTree as ET
import zipfile


def _clamp(v):
    return max(0.0, min(1.0, float(v)))


def _rgb(r, g, b):
    return (_clamp(r), _clamp(g), _clamp(b))


def _cmyk(c, m, y, k):
    return _rgb((1 - c) * (1 - k), (1 - m) * (1 - k), (1 - y) * (1 - k))


def _lab(L, a, b):
    """CIE Lab (D50, Photoshop) -> sRGB."""
    fy = (L + 16.0) / 116.0
    fx = fy + a / 500.0
    fz = fy - b / 200.0

    def f_inv(t):
        return t ** 3 if t ** 3 > 0.008856 else (t - 16.0 / 116.0) / 7.787
    X, Y, Z = 0.96422 * f_inv(fx), 1.0 * f_inv(fy), 0.82521 * f_inv(fz)
    # Bradford-adapted D50 -> linear sRGB
    rl = 3.1338561 * X - 1.6168667 * Y - 0.4906146 * Z
    gl = -0.9787684 * X + 1.9161415 * Y + 0.0334540 * Z
    bl = 0.0719453 * X - 0.2289914 * Y + 1.4052427 * Z

    def gamma(c):
        c = max(0.0, c)
        return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return _rgb(gamma(rl), gamma(gl), gamma(bl))


def hex_name(rgb):
    return "#%02X%02X%02X" % tuple(int(round(c * 255)) for c in rgb)


# ---------------------------------------------------------------------------
# Photoshop .aco
# ---------------------------------------------------------------------------

def _aco_color(space, w, x, y, z):
    if space == 0:
        return _rgb(w / 65535, x / 65535, y / 65535)
    if space == 1:
        return _rgb(*colorsys.hsv_to_rgb(w / 65535, x / 65535, y / 65535))
    if space == 2:
        return _cmyk(1 - w / 65535, 1 - x / 65535, 1 - y / 65535, 1 - z / 65535)
    if space == 7:
        sa = x - 65536 if x > 32767 else x
        sb = y - 65536 if y > 32767 else y
        return _lab(w / 100.0, sa / 100.0, sb / 100.0)
    if space == 8:
        g = 1 - w / 10000.0
        return _rgb(g, g, g)
    return None


def read_aco(data):
    pos = 0
    v1 = []
    out = []
    while pos + 4 <= len(data):
        version, count = struct.unpack_from(">HH", data, pos)
        pos += 4
        if version not in (1, 2):
            break
        block = []
        for i in range(count):
            space, w, x, y, z = struct.unpack_from(">HHHHH", data, pos)
            pos += 10
            name = ""
            if version == 2:
                (n,) = struct.unpack_from(">I", data, pos)
                pos += 4
                name = data[pos:pos + n * 2].decode("utf-16-be", "ignore").rstrip("\x00")
                pos += n * 2
            col = _aco_color(space, w, x, y, z)
            if col is not None:
                block.append((name, col))
        if version == 1:
            v1 = block
        else:
            out = block
    out = out or v1
    return [(n or hex_name(c), c) for n, c in out]


def write_aco(path, colors):
    """Write an .aco Photoshop can load (version 1 + 2 with names)."""
    parts = [struct.pack(">HH", 1, len(colors))]
    for _n, (r, g, b) in colors:
        parts.append(struct.pack(">HHHHH", 0, int(r * 65535), int(g * 65535), int(b * 65535), 0))
    parts.append(struct.pack(">HH", 2, len(colors)))
    for n, (r, g, b) in colors:
        parts.append(struct.pack(">HHHHH", 0, int(r * 65535), int(g * 65535), int(b * 65535), 0))
        name = (n + "\x00").encode("utf-16-be")
        parts.append(struct.pack(">I", len(name) // 2) + name)
    with open(path, "wb") as f:
        f.write(b"".join(parts))


# ---------------------------------------------------------------------------
# Adobe .ase
# ---------------------------------------------------------------------------

def read_ase(data):
    if data[:4] != b"ASEF":
        raise ValueError("not an ASE file")
    (blocks,) = struct.unpack_from(">I", data, 8)
    pos = 12
    out = []
    for _ in range(blocks):
        if pos + 6 > len(data):
            break
        btype, blen = struct.unpack_from(">HI", data, pos)
        pos += 6
        body = data[pos:pos + blen]
        pos += blen
        if btype != 0x0001:
            continue
        (n,) = struct.unpack_from(">H", body, 0)
        name = body[2:2 + n * 2].decode("utf-16-be", "ignore").rstrip("\x00")
        p = 2 + n * 2
        model = body[p:p + 4].decode("ascii", "ignore").strip().upper()
        p += 4
        if model == "RGB":
            col = _rgb(*struct.unpack_from(">fff", body, p))
        elif model == "CMYK":
            col = _cmyk(*struct.unpack_from(">ffff", body, p))
        elif model == "LAB":
            L, a, b = struct.unpack_from(">fff", body, p)
            col = _lab(L * 100.0, a, b)
        elif model == "GRAY":
            (g,) = struct.unpack_from(">f", body, p)
            col = _rgb(g, g, g)
        else:
            continue
        out.append((name or hex_name(col), col))
    return out


# ---------------------------------------------------------------------------
# Procreate .swatches, Krita .kpl (both zip files)
# ---------------------------------------------------------------------------

def read_swatches(data_path):
    out = []
    with zipfile.ZipFile(data_path) as z:
        jname = next((n for n in z.namelist() if n.lower().endswith(".json")), None)
        if jname is None:
            raise ValueError("no Swatches.json")
        doc = json.loads(z.read(jname).decode("utf-8"))
    if isinstance(doc, dict):
        doc = [doc]
    for pal in doc:
        for i, sw in enumerate(pal.get("swatches") or []):
            if not sw:
                continue
            col = _rgb(*colorsys.hsv_to_rgb(float(sw.get("hue", 0)), float(sw.get("saturation", 0)),
                                            float(sw.get("brightness", 0))))
            out.append((sw.get("name") or hex_name(col), col))
    return out


def read_kpl(data_path):
    out = []
    with zipfile.ZipFile(data_path) as z:
        root = ET.fromstring(z.read("colorset.xml"))
    for entry in root.iter("ColorSetEntry"):
        name = entry.get("name") or ""
        col = None
        for child in entry:
            tag = child.tag.upper()
            if tag in ("RGB", "SRGB"):
                col = _rgb(float(child.get("r", 0)), float(child.get("g", 0)), float(child.get("b", 0)))
            elif tag == "CMYK":
                col = _cmyk(float(child.get("c", 0)), float(child.get("m", 0)), float(child.get("y", 0)),
                            float(child.get("k", 0)))
            elif tag == "GRAY":
                g = float(child.get("g", 0))
                col = _rgb(g, g, g)
            if col:
                break
        if col:
            out.append((name or hex_name(col), col))
    return out


# ---------------------------------------------------------------------------
# GIMP / Krita / Inkscape .gpl, Pegbar .json
# ---------------------------------------------------------------------------

def read_gpl(text):
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.upper().startswith("GIMP") or ":" in s.split()[0]:
            continue
        bits = s.split(None, 3)
        try:
            r, g, b = (int(v) / 255.0 for v in bits[:3])
        except (ValueError, IndexError):
            continue
        col = _rgb(r, g, b)
        out.append(((bits[3] if len(bits) > 3 else "").strip() or hex_name(col), col))
    return out


def write_gpl(path, name, colors):
    lines = ["GIMP Palette", "Name: " + name, "Columns: 8", "#"]
    for n, (r, g, b) in colors:
        lines.append("%3d %3d %3d\t%s" % (round(r * 255), round(g * 255), round(b * 255), n))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def read_json(text):
    doc = json.loads(text)
    return [(c["name"], _rgb(*c["rgb"])) for c in doc.get("colors", [])]


def write_json(path, name, colors, fills=None):
    doc = {"pegbar_palette": 1, "name": name,
           "colors": [{"name": n, "rgb": [round(v, 5) for v in c],
                       **({"fill": bool(fills[i])} if fills else {})}
                      for i, (n, c) in enumerate(colors)]}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------------------

def _plt_tokens(line):
    import shlex
    try:
        return shlex.split(line, posix=True)
    except ValueError:
        return line.split()


def read_plt(text):
    """Toon Boom Harmony palette (.plt).
    Solid colours: `Solid <name> 0x<id> R G B A` (name may be quoted).
    Gradients: header line followed by N lines `pos R G B A`; we keep the middle colour.
    Textures have no plain colour and are skipped."""
    out = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        t = _plt_tokens(lines[i].strip())
        i += 1
        if not t:
            continue
        kind = t[0].lower()
        if kind == "solid" and len(t) >= 5:
            idx = next((k for k in range(1, len(t)) if t[k].lower().startswith("0x")), None)
            if idx is None:
                continue
            try:
                r, g, b = (int(float(v)) for v in t[idx + 1:idx + 4])
            except ValueError:
                continue
            col = _rgb(r / 255.0, g / 255.0, b / 255.0)
            out.append((" ".join(t[1:idx]).strip() or hex_name(col), col))
        elif kind.endswith("gradient") and len(t) >= 2:
            try:
                n = int(t[-1])
            except ValueError:
                n = 0
            stops = []
            for _ in range(max(n, 0)):
                if i >= len(lines):
                    break
                v = lines[i].split()
                i += 1
                try:
                    stops.append(tuple(int(float(x)) for x in v[1:4]))
                except (ValueError, IndexError):
                    pass
            if stops:
                r, g, b = stops[len(stops) // 2]
                col = _rgb(r / 255.0, g / 255.0, b / 255.0)
                out.append((t[1] or hex_name(col), col))
    return out


def write_plt(path, colors):
    import secrets
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("ToonBoomAnimationInc PaletteFile 2\n")
        for name, (r, g, b) in colors:
            nm = '"' + name.replace('"', "'") + '"' if (" " in name or not name) else name
            f.write("Solid    %-26s 0x%s %3d %3d %3d 255\n" % (
                nm, secrets.token_hex(8), round(_clamp(r) * 255), round(_clamp(g) * 255), round(_clamp(b) * 255)))


EXTENSIONS = "*.aco;*.ase;*.swatches;*.gpl;*.kpl;*.json;*.plt"


def read_palette(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".swatches",):
        return read_swatches(path)
    if ext == ".kpl":
        return read_kpl(path)
    with open(path, "rb") as f:
        data = f.read()
    if ext == ".aco":
        return read_aco(data)
    if ext == ".ase":
        return read_ase(data)
    if ext == ".gpl":
        return read_gpl(data.decode("utf-8", "ignore"))
    if ext == ".json":
        return read_json(data.decode("utf-8"))
    if ext == ".plt":
        return read_plt(data.decode("utf-8", "ignore"))
    raise ValueError("unknown palette format: " + ext)


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c):
    c = max(0.0, c)
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
