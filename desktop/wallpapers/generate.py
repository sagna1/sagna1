#!/usr/bin/env python3
"""Generateur de fonds d'ecran proceduraux.

Usage :
    python3 generate.py                         # tout, en 1920x1080
    python3 generate.py --style aurora --palette nord
    python3 generate.py --size 2560x1440 --count 3
    python3 generate.py --size 4k --style ridges --palette teranga --seed 7

Dependances : pillow, numpy  (pip install pillow numpy)
"""

import argparse
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# --------------------------------------------------------------------------
# Palettes : du plus sombre au plus clair.
# --------------------------------------------------------------------------
PALETTES = {
    "nord":     ["#2E3440", "#3B4252", "#434C5E", "#5E81AC", "#81A1C1", "#88C0D0", "#ECEFF4"],
    "catppuccin": ["#1E1E2E", "#313244", "#585B70", "#89B4FA", "#CBA6F7", "#F5C2E7", "#CDD6F4"],
    "gruvbox":  ["#1D2021", "#282828", "#504945", "#689D6A", "#D79921", "#D65D0E", "#EBDBB2"],
    "tokyo":    ["#1A1B26", "#24283B", "#414868", "#7AA2F7", "#BB9AF7", "#7DCFFF", "#C0CAF5"],
    "teranga":  ["#160E14", "#3B1A2B", "#7A2E3C", "#C8542F", "#E8893B", "#F2C14E", "#FBEEC1"],
    "forest":   ["#0E1A14", "#16291F", "#1F4030", "#2F6B4F", "#4E9C6B", "#86C99A", "#D8EFE0"],
    "mono":     ["#0B0B0D", "#17171A", "#26262B", "#3C3C44", "#6A6A74", "#A6A6AE", "#E8E8EC"],
    "sakura":   ["#1A1016", "#2E1B2A", "#5A2E44", "#9C4466", "#D97396", "#F0A8BE", "#FBE4EB"],
}

SIZE_PRESETS = {
    "hd":   (1366, 768),
    "1080p": (1920, 1080),
    "1440p": (2560, 1440),
    "4k":   (3840, 2160),
    "uw":   (3440, 1440),
    "uw2":  (2560, 1080),
}

STYLES = ["aurora", "waves", "ridges", "lowpoly", "grid"]

MAX_RENDER_W = 1600  # les degrades sont rendus petit puis agrandis : rapide et sans perte visible


# --------------------------------------------------------------------------
# Utilitaires
# --------------------------------------------------------------------------
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ramp(palette, t):
    """Interpole la palette (liste de hex) a la position t dans [0, 1]."""
    cols = np.array([hex_to_rgb(c) for c in palette], dtype=np.float32)
    t = np.clip(t, 0.0, 1.0) * (len(cols) - 1)
    i0 = np.floor(t).astype(np.int32)
    i1 = np.minimum(i0 + 1, len(cols) - 1)
    f = (t - i0)[..., None]
    return cols[i0] * (1 - f) + cols[i1] * f


def value_noise(rng, w, h, cells, octaves=4):
    """Bruit lisse (fractal) sans scipy : petites grilles aleatoires agrandies en bicubic."""
    field = np.zeros((h, w), dtype=np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        c = max(2, int(cells * (2 ** o)))
        grid = rng.random((c, c)).astype(np.float32)
        img = Image.fromarray(grid, "F").resize((w, h), Image.BICUBIC)
        field += amp * np.asarray(img, dtype=np.float32)
        total += amp
        amp *= 0.5
    field /= total
    mn, mx = field.min(), field.max()
    return (field - mn) / (mx - mn + 1e-9)


def finish(arr, rng, grain=4.0, vignette=0.22):
    """Grain + vignettage, puis conversion en image."""
    h, w = arr.shape[:2]
    if vignette > 0:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx / w - 0.5) * 1.1) ** 2 + ((yy / h - 0.5) * 1.1) ** 2)
        arr = arr * (1.0 - vignette * np.clip(d * 1.6, 0, 1)[..., None] ** 2)
    if grain > 0:
        arr = arr + rng.normal(0, grain, arr.shape).astype(np.float32)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def render_size(w, h):
    """Taille de rendu interne (puis agrandissement)."""
    if w <= MAX_RENDER_W:
        return w, h
    s = MAX_RENDER_W / w
    return MAX_RENDER_W, max(2, int(round(h * s)))


# --------------------------------------------------------------------------
# Styles
# --------------------------------------------------------------------------
def style_aurora(w, h, palette, rng):
    """Voiles de lumiere colores fondus sur un fond sombre (blend 'screen')."""
    rw, rh = render_size(w, h)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    xx /= rw
    yy /= rh

    base = np.array(hex_to_rgb(palette[0]), dtype=np.float32)
    arr = np.repeat(np.repeat(base[None, None, :], rh, 0), rw, 1)

    accents = [hex_to_rgb(c) for c in palette[3:-1]]  # sans la teinte la plus claire
    rng.shuffle(accents)
    for i in range(int(rng.integers(4, 7))):
        cx, cy = rng.uniform(-0.1, 1.1), rng.uniform(-0.1, 1.1)
        sx, sy = rng.uniform(0.16, 0.34), rng.uniform(0.10, 0.26)
        ang = rng.uniform(0, 3.1416)
        ca, sa = np.cos(ang), np.sin(ang)
        u = ((xx - cx) * ca + (yy - cy) * sa) / sx
        v = (-(xx - cx) * sa + (yy - cy) * ca) / sy
        glow = np.exp(-(u * u + v * v))
        col = np.array(accents[i % len(accents)], dtype=np.float32)
        g = (glow * 0.92)[..., None]
        cand = base[None, None, :] * (1 - g) + col[None, None, :] * g
        arr = np.maximum(arr, cand)  # lighten : garde la purete des teintes

    # modulation organique + assombrissement vers le bas
    nz = value_noise(rng, rw, rh, 2, 4)
    arr *= (0.78 + 0.34 * nz)[..., None]
    arr *= (1.0 - 0.14 * yy)[..., None]

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    img = img.filter(ImageFilter.GaussianBlur(radius=rw / 300))
    if (rw, rh) != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    return finish(np.asarray(img, dtype=np.float32), rng, grain=3.5, vignette=0.26)


def style_waves(w, h, palette, rng):
    """Bandes sinusoidales superposees, de la plus sombre au premier plan."""
    rw, rh = render_size(w, h)
    xs = np.arange(rw, dtype=np.float32)
    ys = np.arange(rh, dtype=np.float32)[:, None]

    top = np.array(hex_to_rgb(palette[-1]), dtype=np.float32)
    bot = np.array(hex_to_rgb(palette[3]), dtype=np.float32)
    g = (np.arange(rh, dtype=np.float32) / rh)[:, None, None]
    arr = top * (1 - g) + bot * g
    arr = np.repeat(arr, rw, axis=1)

    layers = 6
    for i in range(layers):
        t = i / (layers - 1)
        col = ramp(palette, np.array(0.55 - 0.5 * t, dtype=np.float32))
        base = rh * (0.34 + 0.11 * i)
        amp = rh * (0.045 + 0.03 * rng.random())
        f1, f2 = 1.0 + 2.2 * rng.random(), 2.0 + 3.5 * rng.random()
        p1, p2 = rng.random() * 6.28, rng.random() * 6.28
        line = base + amp * np.sin(xs / rw * 6.283 * f1 + p1) \
                    + amp * 0.45 * np.sin(xs / rw * 6.283 * f2 + p2)
        edge = np.clip((ys - line[None, :]) / (rh * 0.006), 0, 1)[..., None]
        arr = arr * (1 - edge) + col[None, None, :] * edge

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    if (rw, rh) != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    return finish(np.asarray(img, dtype=np.float32), rng, grain=3.0, vignette=0.18)


def style_ridges(w, h, palette, rng):
    """Courbes de niveau facon carte topographique."""
    rw, rh = render_size(w, h)
    f = value_noise(rng, rw, rh, 3, 5)

    bg_top = np.array(hex_to_rgb(palette[0]), dtype=np.float32)
    bg_bot = np.array(hex_to_rgb(palette[1]), dtype=np.float32)
    g = (np.arange(rh, dtype=np.float32) / rh)[:, None, None]
    arr = np.repeat(bg_top * (1 - g) + bg_bot * g, rw, axis=1)

    levels = 20
    t = f * levels
    d = np.abs(t - np.floor(t) - 0.5)
    intensity = np.clip(1.0 - d / 0.070, 0, 1) ** 1.5
    line_col = ramp(palette, 0.45 + 0.55 * f)
    arr = arr * (1 - intensity[..., None]) + line_col * intensity[..., None]

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    if (rw, rh) != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    return finish(np.asarray(img, dtype=np.float32), rng, grain=2.5, vignette=0.3)


def style_lowpoly(w, h, palette, rng):
    """Triangles low-poly colores par un degrade diagonal."""
    rw, rh = render_size(w, h)
    img = Image.new("RGB", (rw, rh), hex_to_rgb(palette[0]))
    draw = ImageDraw.Draw(img)

    cols, rows = 14, 9
    cw, ch = rw / cols, rh / rows
    jx, jy = cw * 0.42, ch * 0.42
    pts = [[(c * cw + (0 if c in (0, cols) else rng.uniform(-jx, jx)),
             r * ch + (0 if r in (0, rows) else rng.uniform(-jy, jy)))
            for c in range(cols + 1)] for r in range(rows + 1)]

    ang = rng.uniform(0, 6.283)
    dx, dy = np.cos(ang), np.sin(ang)

    def color_at(x, y):
        t = ((x / rw - 0.5) * dx + (y / rh - 0.5) * dy) * 0.95 + 0.5
        t = float(np.clip(t, 0, 1)) * 0.82 + 0.08
        c = ramp(palette, np.array(t, dtype=np.float32))
        k = 1.0 + rng.uniform(-0.055, 0.055)
        return tuple(int(np.clip(v * k, 0, 255)) for v in np.atleast_1d(c).reshape(3))

    for r in range(rows):
        for c in range(cols):
            a, b, d_, e = pts[r][c], pts[r][c + 1], pts[r + 1][c], pts[r + 1][c + 1]
            for tri in ((a, b, d_), (b, e, d_)):
                cx = sum(p[0] for p in tri) / 3
                cy = sum(p[1] for p in tri) / 3
                draw.polygon(tri, fill=color_at(cx, cy))

    if (rw, rh) != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    return finish(np.asarray(img, dtype=np.float32), rng, grain=3.0, vignette=0.2)


def style_grid(w, h, palette, rng):
    """Minimaliste : fond sombre, halo diffus, grille de points discrete."""
    rw, rh = render_size(w, h)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    base = np.array(hex_to_rgb(palette[0]), dtype=np.float32)
    arr = np.repeat(np.repeat(base[None, None, :], rh, 0), rw, 1)

    for _ in range(2):
        cx, cy = rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.85)
        col = np.array(hex_to_rgb(palette[rng.integers(3, len(palette) - 1)]), dtype=np.float32)
        d = np.sqrt((xx / rw - cx) ** 2 + ((yy / rh - cy) * (rh / rw)) ** 2)
        halo = np.clip(1 - d / 0.55, 0, 1) ** 2.4
        arr += (col - base) * (0.55 * halo)[..., None]

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    if (rw, rh) != (w, h):
        img = img.resize((w, h), Image.LANCZOS)

    draw = ImageDraw.Draw(img, "RGBA")
    step = max(28, w // 48)
    r = max(1, w // 1500)
    dot = hex_to_rgb(palette[-1])
    for y in range(step, h, step):
        for x in range(step, w, step):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=dot + (26,))

    return finish(np.asarray(img, dtype=np.float32), rng, grain=2.0, vignette=0.34)


RENDERERS = {
    "aurora": style_aurora,
    "waves": style_waves,
    "ridges": style_ridges,
    "lowpoly": style_lowpoly,
    "grid": style_grid,
}


# --------------------------------------------------------------------------
def parse_size(s):
    if s in SIZE_PRESETS:
        return SIZE_PRESETS[s]
    if "x" in s.lower():
        a, b = s.lower().split("x", 1)
        return int(a), int(b)
    raise argparse.ArgumentTypeError(
        "taille invalide : utilise 1920x1080 ou un preset (%s)" % ", ".join(SIZE_PRESETS))


def main():
    p = argparse.ArgumentParser(description="Genere des fonds d'ecran proceduraux.")
    p.add_argument("--style", default="all", choices=STYLES + ["all"])
    p.add_argument("--palette", default="all", choices=list(PALETTES) + ["all"])
    p.add_argument("--size", default="1080p", type=parse_size,
                   help="1920x1080, ou un preset : " + ", ".join(SIZE_PRESETS))
    p.add_argument("--count", type=int, default=1, help="variantes par combinaison style/palette")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--out", default=".", help="dossier de sortie")
    args = p.parse_args()

    w, h = args.size
    styles = STYLES if args.style == "all" else [args.style]
    palettes = list(PALETTES) if args.palette == "all" else [args.palette]
    os.makedirs(args.out, exist_ok=True)

    seed = args.seed if args.seed is not None else random.randrange(1 << 30)
    made = 0
    for st in styles:
        for pal in palettes:
            for i in range(args.count):
                s = seed + made
                rng = np.random.default_rng(s)
                img = RENDERERS[st](w, h, PALETTES[pal], rng)
                name = "%s-%s-%dx%d-%d.png" % (st, pal, w, h, s)
                path = os.path.join(args.out, name)
                img.save(path, optimize=True)
                print(path)
                made += 1
    print("%d image(s) -> %s" % (made, os.path.abspath(args.out)))


if __name__ == "__main__":
    main()
