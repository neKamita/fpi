"""Real vector geometry for the theme: parse an SVG into filled shapes, thicken and round them.

Rounding is done on the geometry (offset + opening with round joins), never with blur filters,
so edges stay crisp at any size.
"""
import io
import re
import xml.etree.ElementTree as ET

import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
from svgelements import SVG, Color, Path, Shape

NAMED = {"white": "#ffffff", "black": "#000000"}
MAX_PTS = 48


def viewbox(root):
    vb = root.get("viewBox")
    if vb:
        x, y, w, h = [float(v) for v in re.split(r"[ ,]+", vb.strip())]
        return w, h
    num = lambda k: float(re.sub(r"[^\d.]", "", root.get(k) or "0") or 0)  # noqa: E731
    return (num("width") or 16.0), (num("height") or 16.0)


def _gradient_colors(root):
    grads = {}
    for g in root.iter():
        if g.tag.split("}")[-1] in ("linearGradient", "radialGradient"):
            stops = [s for s in g.iter() if s.tag.split("}")[-1] == "stop"]
            href = g.get("{http://www.w3.org/1999/xlink}href") or g.get("href")
            grads[g.get("id")] = (stops, href)

    def pick(gid, depth=0):
        stops, href = grads.get(gid, ([], None))
        if not stops and href and depth < 3:
            return pick(href.lstrip("#"), depth + 1)
        for s in stops:
            st = s.get("stop-color") or re.sub(r".*stop-color:\s*([^;]+).*", r"\1", s.get("style", ""))
            c = _rgb(st) if st else None
            if c:
                return c
        return None

    return pick


def _rgb(text):
    if text is None:
        return None
    t = NAMED.get(text.strip().lower(), text.strip().lower())
    try:
        c = Color(t)
    except Exception:
        return None
    if c.value is None:
        return None
    return (c.red / 255, c.green / 255, c.blue / 255)


def _approx_length(seg):
    """Chord length through 9 points: only sizes the sampling, so exact arc length (very slow in svgelements) is not needed."""
    try:
        q = [seg.point(t / 8) for t in range(9)]
        return float(sum(abs(q[i + 1] - q[i]) for i in range(8)))
    except Exception:
        return 1.0


def _subpath_points(sub):
    pts = []
    for seg in sub:
        ln = _approx_length(seg)
        n = max(2, min(MAX_PTS, int(ln / 0.12) + 2))
        for t in np.linspace(0, 1, n):
            p = seg.point(float(t)) if hasattr(seg, "point") else seg.npoint([t])[0]
            if p is not None:
                pts.append((float(p[0]), float(p[1])))
    return pts


def _shape_geometry(shape, fill, stroke_w):
    """Return a shapely geometry for one svgelements shape (fill area, or stroked line)."""
    path = shape if isinstance(shape, Path) else Path(shape)
    polys, lines = [], []
    for sub in path.as_subpaths():
        pts = _subpath_points(Path(sub))
        if len(pts) < 2:
            continue
        if fill and len(pts) >= 3:
            try:
                p = Polygon(pts)
                p = p if p.is_valid else p.buffer(0)
                if not p.is_empty:
                    polys.append(p)
                    continue
            except Exception:
                pass
        lines.append(LineString(pts))
    geom = None
    if polys:
        polys.sort(key=lambda g: -g.area)
        geom = polys[0]
        for p in polys[1:]:  # even-odd fill: holes subtract, nested islands add
            geom = geom.symmetric_difference(p)
    if lines and stroke_w:
        stroked = unary_union([ln.buffer(stroke_w / 2, cap_style=1, join_style=1) for ln in lines])
        geom = stroked if geom is None else geom.union(stroked)
    return geom


def extract(svg_text):
    """-> (width, height, [dict(geom, rgb, id)]) in a 0..w, 0..h coordinate system."""
    root = ET.fromstring(svg_text)
    w, h = viewbox(root)
    pick = _gradient_colors(root)
    svg = SVG.parse(io.StringIO(svg_text), reify=True, width=w, height=h)
    out = []
    for el in svg.elements():
        if not isinstance(el, Shape):
            continue
        vals = el.values if isinstance(getattr(el, "values", None), dict) else {}
        raw_fill = str(vals.get("fill", "")).strip()
        rgb = None
        m = re.fullmatch(r"url\(#([^)]+)\)", raw_fill)
        if m:
            rgb = pick(m.group(1))
        elif raw_fill.lower() not in ("none", "transparent"):
            fc = getattr(el, "fill", None)
            if fc is not None and getattr(fc, "value", None) is not None:
                rgb = (fc.red / 255, fc.green / 255, fc.blue / 255)
            elif raw_fill == "":
                rgb = (0.0, 0.0, 0.0)  # SVG default fill
        stroke_rgb, sw = None, 0.0
        sc = getattr(el, "stroke", None)
        if sc is not None and getattr(sc, "value", None) is not None:
            stroke_rgb = (sc.red / 255, sc.green / 255, sc.blue / 255)
            sw = float(getattr(el, "stroke_width", 0) or 0)
        if rgb is None and stroke_rgb is None:
            continue
        geom = _shape_geometry(el, rgb is not None, sw if rgb is None else 0)
        if geom is None or geom.is_empty:
            continue
        out.append({"geom": geom, "rgb": rgb if rgb is not None else stroke_rgb, "id": getattr(el, "id", None)})
    return w, h, out


def _polys(geom):
    return [geom] if geom.geom_type == "Polygon" else [g for g in getattr(geom, "geoms", []) if g.geom_type == "Polygon"]


def _hole_area(geom):
    """Area of the cut-outs (letters in a badge, gaps between gear teeth): what thickening must not erase."""
    return sum(Polygon(p.exterior).area - p.area for p in _polys(geom))


def _hole_count(geom, min_area):
    """Visible cut-outs one by one: small gaps (react orbits, php letters) count as much as big ones."""
    return sum(1 for p in _polys(geom) for r in p.interiors if Polygon(r).area >= min_area)


def _soften_once(geom, grow, radius):
    base = geom.buffer(grow, join_style=1, resolution=8) if grow > 0 else geom
    best = base
    for r in (radius, radius * 0.7, radius * 0.45, radius * 0.25):
        if r <= 0:
            continue
        g = base.buffer(-r, join_style=1, resolution=8).buffer(r, join_style=1, resolution=8)
        if not g.is_empty and g.area >= 0.78 * base.area:
            best = g.buffer(r, join_style=1, resolution=8).buffer(-r, join_style=1, resolution=8)  # inner corners as round as outer
            break
    return best.simplify(0.01)


def soften(geom, grow, radius):
    """Thicken by `grow`, then round corners; thinner and less rounded when that would fill the cut-outs."""
    holes = _hole_area(geom)
    min_area = (radius / 1.2) ** 2 * 0.3  # a visible gap: about 0.3 px^2 at 16 px
    out = None
    for k in (1, 0.5, 0.25, 0):
        out = _soften_once(geom, grow * k, radius * max(k, 0.25))
        if ((holes < 1e-6 or _hole_area(out) >= 0.8 * holes) and len(_polys(out)) >= len(_polys(geom))
                and _hole_count(out, min_area) >= _hole_count(geom, min_area)):
            return out  # cut-outs kept and no separate parts merged (J and S of JS)
    return out


def to_path_d(geom):
    polys = [geom] if geom.geom_type == "Polygon" else [g for g in getattr(geom, "geoms", []) if g.geom_type == "Polygon"]
    parts = []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            c = list(ring.coords)
            if len(c) < 4:
                continue
            parts.append("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in c[:-1]) + "Z")
    return "".join(parts)
