"""Flow-like folder: dark back panel with tab, lighter front panel, big badge with a cut-out gap."""
import copy
import colorsys
import re
import xml.etree.ElementTree as ET

from flat import NS, SHAPES, hexc, local, parse, raw_fill, snap_hue

BACK = "M3.6 1h2.2c1.05 0 1.6.45 2.15 1.05l.35.4c.3.35.6.5 1.1.5h3.1A2.6 2.6 0 0 1 15 5.55v6.85A2.6 2.6 0 0 1 12.4 15H3.6A2.6 2.6 0 0 1 1 12.4V3.6A2.6 2.6 0 0 1 3.6 1z"
FRONT_CLOSED = "M3.6 5h8.8A2.6 2.6 0 0 1 15 7.6v4.8A2.6 2.6 0 0 1 12.4 15H3.6A2.6 2.6 0 0 1 1 12.4V7.6A2.6 2.6 0 0 1 3.6 5z"
FRONT_OPEN = "M4.5 6.2h9.4c1.05 0 1.75.95 1.5 1.9l-1.05 4.5A2.9 2.9 0 0 1 11.6 15H3.4a2.3 2.3 0 0 1-2.25-2.8l1.1-4.3A2.3 2.3 0 0 1 4.5 6.2z"
BADGE_C, BADGE_SIZE = (10.9, 10.9), 10.6  # badge box centre and longest side, flow-like: big, in the lower right


def badge_transform(glyphs):
    """Fit the glyphs' real bounds into the badge box (material motives are small and already off-centre)."""
    from svgelements import SVG
    import io
    doc = ET.Element(f"{{{NS}}}svg", {"viewBox": "0 0 16 16", "width": "16", "height": "16"})
    for g in glyphs:
        doc.append(copy.deepcopy(g))
    try:
        boxes = [e.bbox() for e in SVG.parse(io.StringIO(ET.tostring(doc, encoding="unicode"))).elements() if hasattr(e, "bbox") and not isinstance(e, SVG)]
        boxes = [b for b in boxes if b]
        x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    except Exception:
        return "translate(9.6 9.9) scale(0.78) translate(-8 -8)"
    k = BADGE_SIZE / max(x1 - x0, y1 - y0, 1e-6)
    return f"translate({BADGE_C[0]} {BADGE_C[1]}) scale({k:.3f}) translate({-(x0 + x1) / 2:.3f} {-(y0 + y1) / 2:.3f})"
# Flow-deep-like brightness: the whole folder is a vivid mid tone, the badge a light tint of the same hue
BACK_L, FRONT_L, EDGE_L, BADGE_L, BODY_SAT = 0.38, 0.49, 0.58, 0.70, 0.74
GAP = 4.2  # cut-out stroke around the badge, in glyph units: wide dark ring like flow
GROW, ROUND_R = 0.22, 0.45
SPLIT = 0.55
CUT_GROW = 0.14
SLIT = 0.45  # open notches narrower than 2*SLIT are re-cut after thickening  # cut-outs widened a little so they survive 16 px  # gap between touching parts of different colours, in glyph units  # badge thickening and corner radius, in glyph units (outside only, cut-outs kept)


def badge_geometry(root, glyphs):
    """Badge as real geometry: thickened on the outside, corners rounded, cut-outs (check marks, stripes) kept.

    Returns (path d, transform) or None when the glyphs cannot be parsed (caller falls back to strokes)."""
    from geom import extract, soften, to_path_d
    from shapely.ops import unary_union
    doc = ET.Element(f"{{{NS}}}svg", {"viewBox": root.get("viewBox", "0 0 16 16")})
    for g in glyphs:
        doc.append(copy.deepcopy(g))
    try:
        _, _, parts = extract(ET.tostring(doc, encoding="unicode"))
        ink, cuts, under = None, [], None
        for p in parts:  # paint order: a differently coloured detail inside earlier ink becomes a cut-out
            g, rgb = p["geom"], p["rgb"]
            if ink is None:
                ink, under = g, rgb
                continue
            inside = g.difference(ink.buffer(0.05)).area < 0.02 * g.area
            differs = under is not None and rgb is not None and sum(abs(a - b) for a, b in zip(rgb, under)) > 0.45
            if inside and differs:
                cuts.append(g)
            elif differs and g.intersects(ink):  # touching parts in two colours (python snakes): keep a thin gap
                cuts.append(g.buffer(SPLIT).difference(g).intersection(ink))
                ink = unary_union([ink.difference(g.buffer(SPLIT)), g])
            else:
                ink = unary_union([ink, g])
        if ink is None or ink.is_empty:
            return None
        neg = ink.convex_hull.difference(ink)  # open notches (git branch lines, gaps between paw toes)
        slits = neg.difference(neg.buffer(-SLIT, join_style=1).buffer(SLIT, join_style=1))
        if not slits.is_empty:
            cuts.append(slits)
        geom = soften(ink, GROW, ROUND_R)  # thicken and round first, then cut: thickening can never close a detail
        if cuts:
            geom = geom.difference(unary_union(cuts).buffer(CUT_GROW, join_style=1))
        if geom.is_empty:
            return None
        x0, y0, x1, y1 = geom.bounds
    except Exception:
        return None
    k = BADGE_SIZE / max(x1 - x0, y1 - y0, 1e-6)
    tr = f"translate({BADGE_C[0]} {BADGE_C[1]}) scale({k:.3f}) translate({-(x0 + x1) / 2:.3f} {-(y0 + y1) / 2:.3f})"
    return to_path_d(geom), tr


def folder(svg_text, opened, bold=0.55):
    root = ET.fromstring(svg_text)
    shapes = [e for e in root.iter() if local(e.tag) in SHAPES]
    base = next((e for e in shapes if e.get("id") == "folder"), None)
    glyphs = [e for e in shapes if e is not base and e.get("id") != "folder"] if base is not None else []
    rgb = parse(raw_fill(base) or "") if base is not None else None
    if rgb is None:
        rgb = (0.56, 0.64, 0.68)
    h, _, s = colorsys.rgb_to_hls(*rgb)
    neutral = s <= 0.2 or base is None
    h = 0.6 if neutral else snap_hue(h)
    sat = 0.14 if neutral else BODY_SAT

    def col(l, sa=None):
        return hexc(colorsys.hls_to_rgb(h, l, sat if sa is None else sa))

    out = ET.Element(f"{{{NS}}}svg", {"viewBox": "0 0 16 16"})
    shape = badge_geometry(root, glyphs) if glyphs else None
    if glyphs and shape is None:  # unparsable motive: old stroke-thickened copy
        shape_els, badge = glyphs, badge_transform(glyphs)
    elif shape is not None:
        shape_els, badge = [ET.Element(f"{{{NS}}}path", d=shape[0], **{"fill-rule": "evenodd"})], shape[1]
    else:
        shape_els, badge = [], ""
    if shape_els:
        defs = ET.SubElement(out, f"{{{NS}}}defs")
        m = ET.SubElement(defs, f"{{{NS}}}mask", id="cut", maskUnits="userSpaceOnUse", x="-2", y="-2", width="20", height="20")
        ET.SubElement(m, f"{{{NS}}}rect", x="-2", y="-2", width="20", height="20", fill="#fff")
        cg = ET.SubElement(m, f"{{{NS}}}g", transform=badge)
        for g in shape_els:
            c = copy.deepcopy(g)
            for a in ("id", "style", "opacity"):
                c.attrib.pop(a, None)
            c.set("fill", "#000")
            c.set("stroke", "#000")
            c.set("stroke-width", str(GAP))
            c.set("stroke-linejoin", "round")
            cg.append(c)
    body = ET.SubElement(out, f"{{{NS}}}g")
    if shape_els:
        body.set("mask", "url(#cut)")
    ET.SubElement(body, f"{{{NS}}}path", d=BACK, fill=col(BACK_L))
    ET.SubElement(body, f"{{{NS}}}path", d=FRONT_OPEN if opened else FRONT_CLOSED, fill=col(FRONT_L), stroke=col(EDGE_L), **{"stroke-width": "0.3"})
    if shape_els:
        bright = hexc(colorsys.hls_to_rgb(h, BADGE_L, 1.0)) if not neutral else col(BADGE_L, 0.15)
        bg = ET.SubElement(out, f"{{{NS}}}g", transform=badge)
        for g in shape_els:
            c = copy.deepcopy(g)
            for a in ("id", "style", "opacity", "stroke"):
                c.attrib.pop(a, None)
            c.set("fill", bright)
            if shape is None:  # fallback path keeps the old outline thickening
                c.set("stroke", bright)
                c.set("stroke-width", str(round(bold * 0.9, 2)))
                c.set("stroke-linejoin", "round")
            bg.append(c)
    return ET.tostring(out, encoding="unicode")
