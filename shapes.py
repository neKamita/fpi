"""Shape-level restyle: darker outline (under fill), top-to-bottom gradient, soft shadow."""
import re, colorsys
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
SHAPES = {"path", "rect", "circle", "ellipse", "polygon", "polyline"}
NAMED = {"white": "#ffffff", "black": "#000000", "red": "#ff0000", "blue": "#0000ff",
         "green": "#008000", "yellow": "#ffff00", "orange": "#ffa500", "gray": "#808080", "grey": "#808080"}


def parse(c):
    c = c.strip().lower()
    c = NAMED.get(c, c)
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", c)
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hexc(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255))) for v in rgb)


def shade(rgb, dl, ds=0.0):
    h, l, s = colorsys.rgb_to_hls(*rgb)
    return colorsys.hls_to_rgb(h, max(0, min(1, l + dl)), max(0, min(1, s + ds)))


def local(tag):
    return tag.split("}")[-1]


def stylize(svg_text, outline=0.9, light=0.10, dark=0.10, shadow=0.35, pad=0.93):
    root = ET.fromstring(svg_text)
    vb = [float(x) for x in re.split(r"[ ,]+", root.get("viewBox", "0 0 32 32").strip())]
    u = vb[2] / 32.0
    grads = {}

    def fill_of(el):
        st = el.get("style", "")
        m = re.search(r"(?:^|;)\s*fill\s*:\s*([^;]+)", st)
        return (m.group(1) if m else el.get("fill"))

    for el in root.iter():
        if local(el.tag) not in SHAPES:
            continue
        f = fill_of(el)
        rgb = parse(f) if f else None
        if rgb is None:
            continue
        gid = "g" + hexc(rgb)[1:]
        grads[gid] = rgb
        el.set("fill", f"url(#{gid})")
        if el.get("style"):
            el.set("style", re.sub(r"(?:^|;)\s*fill\s*:\s*[^;]+;?", ";", el.get("style")))
        el.set("stroke", hexc(shade(rgb, -0.22, 0.05)))
        el.set("stroke-width", f"{outline * u:.3f}")
        el.set("stroke-linejoin", "round")
        el.set("paint-order", "stroke")

    defs = ET.Element(f"{{{NS}}}defs")
    for gid, rgb in grads.items():
        g = ET.SubElement(defs, f"{{{NS}}}linearGradient", id=gid, x1="0", y1="0", x2="0", y2="1")
        ET.SubElement(g, f"{{{NS}}}stop", offset="0", **{"stop-color": hexc(shade(rgb, light))})
        ET.SubElement(g, f"{{{NS}}}stop", offset="0.55", **{"stop-color": hexc(rgb)})
        ET.SubElement(g, f"{{{NS}}}stop", offset="1", **{"stop-color": hexc(shade(rgb, -dark))})
    flt = ET.SubElement(defs, f"{{{NS}}}filter", id="sh", x="-20%", y="-20%", width="140%", height="150%")
    ET.SubElement(flt, f"{{{NS}}}feGaussianBlur", {"in": "SourceAlpha", "stdDeviation": f"{0.6*u:.3f}", "result": "b"})
    ET.SubElement(flt, f"{{{NS}}}feOffset", {"in": "b", "dy": f"{0.7*u:.3f}", "result": "o"})
    ET.SubElement(flt, f"{{{NS}}}feFlood", {"flood-color": "#000", "flood-opacity": str(shadow)})
    ET.SubElement(flt, f"{{{NS}}}feComposite", {"in2": "o", "operator": "in", "result": "s"})
    mg = ET.SubElement(flt, f"{{{NS}}}feMerge")
    ET.SubElement(mg, f"{{{NS}}}feMergeNode", {"in": "s"})
    ET.SubElement(mg, f"{{{NS}}}feMergeNode", {"in": "SourceGraphic"})

    kids = list(root)
    for k in kids:
        root.remove(k)
    cx, cy = vb[0] + vb[2] / 2, vb[1] + vb[3] / 2
    g = ET.SubElement(root, f"{{{NS}}}g", filter="url(#sh)",
                      transform=f"translate({cx} {cy}) scale({pad}) translate({-cx} {-cy})")
    for k in kids:
        g.append(k)
    root.insert(0, defs)
    return ET.tostring(root, encoding="unicode")
