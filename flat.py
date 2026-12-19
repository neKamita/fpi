"""Flat two-tone restyle (flow-like): bold rounded glyph in the palette, optional plate.

Geometry comes from geom.py (real vector offsets), not from SVG filters.
"""
import colorsys
import re
import xml.etree.ElementTree as ET

from shapely.geometry import Polygon
from shapely.ops import unary_union

from geom import extract, soften, to_path_d

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
SHAPES = {"path", "rect", "circle", "ellipse", "polygon", "polyline"}
# Tailwind-like hue anchors (degrees): blue, yellow, green, violet, rose, orange, teal, fuchsia, sky, lime
PLATE_BOLD = float(__import__("os").environ.get("ORZU_PLATE_BOLD", "1.0"))  # letters on plates; >1 merges letters (JS, TS), keep 1
ROUND = float(__import__("os").environ.get("ORZU_ROUND", "1.2"))  # corner rounding, 1/16 icon
# Tailwind-like hue anchors kept below
HUES = [217, 45, 142, 258, 349, 25, 173, 292, 199, 84]
HEX = ((.5, .06), (.92, .28), (.92, .72), (.5, .94), (.08, .72), (.08, .28))


PLATE_ALPHA = 0.4  # plate opacity, like flow deep


def local(tag):
    return tag.split("}")[-1]


def parse(c):
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", c.strip().lower())
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hexc(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255))) for v in rgb)


def raw_fill(el):
    m = re.search(r"(?:^|;)\s*fill\s*:\s*([^;]+)", el.get("style", ""))
    return m.group(1).strip() if m else el.get("fill")


def snap_hue(h):
    deg = h * 360
    best = min(HUES, key=lambda a: min(abs(deg - a), 360 - abs(deg - a)))
    return best / 360


def _hue_dist(a, b):
    d = abs(a - b) % 1
    return min(d, 1 - d)


def _tones(hsl, areas, brand=None, plate=False):
    """Flow-like colour: one hue in three tones (shade, base, light); a second hue survives only when it is
    far from the main one (python's yellow). `brand` (degrees) overrides the main hue, also for grey sources."""
    colored = [(eh, a) for (eh, _, es), a in zip(hsl, areas) if es > 0.2]
    if brand is not None:
        main = brand / 360
    elif colored:
        main = snap_hue(max(colored, key=lambda c: c[1])[0])
    else:
        main = None
    lums = sorted(c[1] for c in hsl)
    lo, hi = lums[len(lums) // 3], lums[(2 * len(lums)) // 3]
    big = max(areas)

    def level(lum):
        if len(set(lums)) == 1:
            return 0.72 if plate else 0.62  # letters on a dark plate need the light tone (flow's C, TS)
        span = lums[-1] - lums[0]  # position between darkest and lightest part (ties in tertiles merged CUE letters)
        pos = (lum - lums[0]) / span if span > 1e-6 else 1.0
        return 0.50 if pos < 1 / 3 else (0.60 if pos < 2 / 3 else 0.72)

    fills = []
    for (eh, lum, es), a in zip(hsl, areas):
        if main is None:  # grey icon, no brand: neutral slate tones
            fills.append(hexc(colorsys.hls_to_rgb(0.6, 0.82 if lum >= hi else 0.60, 0.14)))
        elif es > 0.2:
            hue = snap_hue(eh)
            if brand is None and _hue_dist(hue, main) > 50 / 360:
                fills.append(hexc(colorsys.hls_to_rgb(hue, level(lum), 0.80)))  # true second brand colour
            else:
                fills.append(hexc(colorsys.hls_to_rgb(main, level(lum), 0.80)))
        elif a >= big * 0.999:  # the grey/white body itself (elixir drop, rust gear) takes the main hue
            fills.append(hexc(colorsys.hls_to_rgb(main, level(lum), 0.75)))
        elif lum > 0.6 and a >= 0.6 * big:  # a big light overlay is a highlight (elixir drop): just lighter
            fills.append(hexc(colorsys.hls_to_rgb(main, 0.70, 0.80)))
        elif lum > 0.6:  # light details on top (letters, eyes, ocaml's camel) stay light for contrast
            fills.append(hexc(colorsys.hls_to_rgb(main, 0.90, 0.6)))
        else:
            fills.append(hexc(colorsys.hls_to_rgb(main, 0.44, 0.6)))
    return {"hue": main, "fills": fills}


def _fill_holes(geom):
    polys = [geom] if geom.geom_type == "Polygon" else [g for g in getattr(geom, "geoms", []) if g.geom_type == "Polygon"]
    return unary_union([Polygon(p.exterior) for p in polys])


def _is_outline(geom):
    """A line drawing: the empty space inside is larger than the ink itself."""
    body = _fill_holes(geom)
    if body.area <= 0 or body.area < 0.9 * body.convex_hull.area:  # only compact silhouettes (cube, box), not letters
        return False
    return (body.area - geom.area) > 0.5 * geom.area


def _shade(tone):
    h, l, s = colorsys.rgb_to_hls(*parse(tone))
    return hexc(colorsys.hls_to_rgb(h, min(l, 0.5) * 0.55, s * 0.8))


def _is_tile(geom, side):
    x0, y0, x1, y1 = geom.bounds
    return min(x1 - x0, y1 - y0) >= 0.7 * side


def _has_holes(geom):
    return geom.geom_type == "Polygon" and len(geom.interiors) > 0


def _cutouts_as_glyph(geom, side):
    """A full-size tile with letters cut out (material's JS/TS) would sit as a second tile on the plate:
    keep only the letters, so they lie on the plate itself like flow's."""
    x0, y0, x1, y1 = geom.bounds
    polys = [geom] if geom.geom_type == "Polygon" else []
    if len(polys) != 1 or min(x1 - x0, y1 - y0) < 0.7 * side or not polys[0].interiors:
        return geom
    holes = unary_union([Polygon(r).buffer(0) for r in polys[0].interiors])
    return holes if holes.area > 0.03 * side * side else geom


def flat(svg_text, plate=True, glyph_scale=0.80, bold=0.9, round_r=ROUND, plate_shape="rect", brand=None):
    w, hgt, shapes = extract(svg_text)
    if not shapes:
        return svg_text
    side = max(w, hgt)
    u = side / 16
    hsl = [colorsys.rgb_to_hls(*s["rgb"]) for s in shapes]
    areas = [max(sh["geom"].area, 1e-9) for sh in shapes]
    tones = _tones(hsl, areas, brand, plate)
    h = tones["hue"]
    neutral = h is None
    if neutral:
        h = 0.6
    paths, bounds = [], []
    for sh, tone in zip(shapes, tones["fills"]):
        geom = sh["geom"]
        if plate and len(shapes) > 1 and _is_tile(geom, side):
            continue  # the source's own background tile: our plate replaces it (no box in a box)
        if plate:
            geom = _cutouts_as_glyph(geom, side)
        soft = soften(geom, bold * u / 4 * (PLATE_BOLD if plate else 1), round_r * u)
        d = to_path_d(soft)
        if d and not plate and len(shapes) == 1 and _is_outline(soft):  # one thin line drawing (3d cube): solid dark body under it
            body = _fill_holes(soft)
            paths.append((_shade(tone), to_path_d(body)))
            bounds.append(body.bounds)
        if d:
            paths.append((tone, d))
            bounds.append(soft.bounds)
    if not paths:
        return svg_text
    root = ET.Element(f"{{{NS}}}svg", {"viewBox": f"0 0 {side:g} {side:g}"})
    if plate:
        # flow-deep plate: the icon's own colour, translucent (tinted, not a near-black box)
        pc = hexc(colorsys.hls_to_rgb(h, 0.50, 0.12 if neutral else 0.75))
        ring = hexc(colorsys.hls_to_rgb(h, 0.55, 0.12 if neutral else 0.70))
        if plate_shape == "hex":
            pts = " ".join(f"{side * x:.2f},{side * y:.2f}" for x, y in HEX)
            ET.SubElement(root, f"{{{NS}}}polygon", points=pts, fill=pc, stroke=pc,
                          **{"stroke-width": str(side * .1), "stroke-linejoin": "round", "opacity": str(PLATE_ALPHA)})
            glyph_scale = 0.84  # flow fills the hexagon with a big letter
        else:
            ET.SubElement(root, f"{{{NS}}}rect", x=str(side * .03), y=str(side * .03), width=str(side * .94),
                          height=str(side * .94), rx=str(side * .26), fill=pc, stroke=ring,
                          **{"stroke-width": str(side * .025), "fill-opacity": str(PLATE_ALPHA), "stroke-opacity": "0.6"})
    cx = cy = side / 2
    if plate:  # fit the glyph's real bounds into the plate centre (material letters sit small in a corner)
        x0, y0 = min(b[0] for b in bounds), min(b[1] for b in bounds)
        x1, y1 = max(b[2] for b in bounds), max(b[3] for b in bounds)
        sc = glyph_scale * side * 0.82 / max(x1 - x0, y1 - y0, 1e-6)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    else:
        sc, mx, my = 0.96, w / 2, hgt / 2
    g = ET.SubElement(root, f"{{{NS}}}g", transform=(
        f"translate({cx} {cy}) scale({sc:.4f}) translate({-mx:.3f} {-my:.3f})"))
    for tone, d in paths:
        ET.SubElement(g, f"{{{NS}}}path", fill=tone, d=d, **{"fill-rule": "evenodd"})  # rings come in any orientation
    return ET.tostring(root, encoding="unicode")
