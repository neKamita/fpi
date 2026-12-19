#!/usr/bin/env python3
"""Hand-drawn icons for sources that are text or fine detail (unreadable after the automatic restyle).

Own geometry in a flow-like manner: chunky round strokes, rounded plates, one hue in three tones
(dark plate, base, light). Writes own/<material id>.svg; build.py lets them replace that icon everywhere.
"""
import colorsys
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "own")
BLUE, YELLOW, GREEN, VIOLET, ROSE, ORANGE, TEAL, FUCHSIA, SKY, INDIGO, AMBER = 217, 45, 142, 258, 349, 25, 173, 292, 199, 235, 38


def tone(h, kind):
    l, s = {"plate": (0.20, 0.45), "dark": (0.46, 0.70), "base": (0.60, 0.85), "light": (0.76, 0.92)}[kind]
    r, g, b = colorsys.hls_to_rgb(h / 360, l, s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">{body}</svg>'


def stroke(d, color, w=2.0):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def plate(h, rx=3.6):
    return (f'<rect x="0.6" y="0.6" width="14.8" height="14.8" rx="{rx}" fill="{tone(h, "base")}" fill-opacity=".4"'
            f' stroke="{tone(h, "base")}" stroke-opacity=".6" stroke-width="0.4"/>')


ICONS = {
    # php: indigo oval, bold "php" drawn as strokes
    "php": svg(f'<ellipse cx="8" cy="8" rx="7.6" ry="5.2" fill="{tone(INDIGO, "dark")}"/>'
               + stroke("M2.9 11V6.4h1.2a1.3 1.3 0 0 1 0 2.6H2.9M6.6 4.9V9.6M6.6 7.4c0-.8.6-1.2 1.2-1.2s1.1.4 1.1 1.2v2.2"
                        "M10.6 11V6.4h1.2a1.3 1.3 0 0 1 0 2.6h-1.2", tone(INDIGO, "light"), 1.25)),
    # go: speed lines + bold G and O
    "go": svg(stroke("M1 6.2h2.2M.8 8.2h2.6M1.4 10.2h1.6", tone(SKY, "dark"), 1.1)
              + stroke("M9 5.6a3 3 0 1 0 .2 4.2V8.2H7.4", tone(SKY, "base"), 2.0)
              + f'<circle cx="12.6" cy="8" r="2.3" fill="none" stroke="{tone(SKY, "light")}" stroke-width="2"/>'),
    # svelte: bold S on an orange plate
    "svelte": svg(plate(ORANGE)
                  + stroke("M11 4.9c-.7-.9-1.8-1.4-3-1.4-1.7 0-2.9.9-2.9 2.2 0 2.9 5.9 1.9 5.9 4.7 0 1.4-1.3 2.3-3 2.3-1.3 0-2.5-.6-3.1-1.5",
                           tone(ORANGE, "light"), 2.2)),
    # css: blue shield with braces
    "css": svg(f'<path d="M2.2 1.6h11.6l-1 10.8L8 14.6l-4.8-2.2z" fill="{tone(BLUE, "dark")}" stroke="{tone(BLUE, "dark")}" stroke-width="1.2" stroke-linejoin="round"/>'
               + f'<path d="M8 2.6h4.6l-.85 9.3L8 13.6z" fill="{tone(BLUE, "base")}" opacity=".55"/>'
               + stroke("M6.4 4.8c-1 0-1.4.4-1.4 1.2v.8c0 .5-.3.9-.9.9.6 0 .9.4.9.9v.8c0 .8.4 1.2 1.4 1.2"
                        "M9.6 4.8c1 0 1.4.4 1.4 1.2v.8c0 .5.3.9.9.9-.6 0-.9.4-.9.9v.8c0 .8-.4 1.2-1.4 1.2", tone(BLUE, "light"), 1.6)),
    # sass: pink round plate with a bold S swirl
    "sass": svg(f'<circle cx="8" cy="8" r="7.3" fill="{tone(ROSE, "dark")}"/>'
                + stroke("M10.8 4.6C9.6 3.7 6 3.9 5.6 5.7c-.4 1.7 4.6 1.6 4.4 4-.2 2-3.8 2.5-5.5 1.1", tone(ROSE, "light"), 1.8)),
    # less: braces around an L on a blue plate
    "less": svg(plate(BLUE)
                + stroke("M4.6 3.8c-1 0-1.4.5-1.4 1.3v1.5c0 .7-.4 1.4-1 1.4.6 0 1 .7 1 1.4v1.5c0 .8.4 1.3 1.4 1.3"
                         "M11.4 3.8c1 0 1.4.5 1.4 1.3v1.5c0 .7.4 1.4 1 1.4-.6 0-1 .7-1 1.4v1.5c0 .8-.4 1.3-1.4 1.3", tone(BLUE, "base"), 1.3)
                + stroke("M7 5v6h2.4", tone(BLUE, "light"), 1.7)),
    # svg: the eight-node star of the SVG mark: four bold spokes with round nodes, a ring in the middle
    "svg": svg(stroke("M8 2.2V13.8M2.2 8H13.8M3.9 3.9l8.2 8.2M12.1 3.9l-8.2 8.2", tone(AMBER, "dark"), 1.5)
               + "".join(f'<circle cx="{x}" cy="{y}" r="1.85" fill="{tone(AMBER, "light")}"/>'
                         for x, y in ((8, 2.2), (8, 13.8), (2.2, 8), (13.8, 8),
                                      (3.9, 3.9), (12.1, 12.1), (12.1, 3.9), (3.9, 12.1)))
               + f'<circle cx="8" cy="8" r="2.2" fill="{tone(AMBER, "base")}"/>'),
    # console (sh, bash, zsh): a terminal window with a prompt chevron and a cursor
    "console": svg(f'<rect x="0.9" y="1.9" width="14.2" height="12.2" rx="3" fill="{tone(GREEN, "plate")}"'
                   f' stroke="{tone(GREEN, "dark")}" stroke-width="1.1"/>'
                   + stroke("M4.2 6 6.6 8.1 4.2 10.2", tone(GREEN, "light"), 1.7)
                   + stroke("M8.6 10.4h3.2", tone(GREEN, "base"), 1.7)),
    # docker: a rounded hull with a stack of containers
    "docker": svg(f'<path d="M1 8.6h12.4c.6-.9 1.4-1.3 2.3-1.2-.2 3.7-3.2 6.6-7.6 6.6-4 0-6.2-2.3-6.9-5.4z" fill="{tone(BLUE, "base")}"/>'
                  + "".join(f'<rect x="{x}" y="{y}" width="2.4" height="2.2" rx=".6" fill="{tone(BLUE, c)}"/>'
                            for x, y, c in ((3, 5.9, "light"), (5.8, 5.9, "light"), (8.6, 5.9, "light"),
                                            (5.8, 3.2, "light"), (8.6, 3.2, "light")))),
    # yaml: a bold Y on a rose plate
    "yaml": svg(plate(ROSE) + stroke("M4.6 4.2 8 8.4l3.4-4.2M8 8.4v3.6", tone(ROSE, "light"), 2.2)),
    # swift: a bare, solid swooping bird (no thin feather slits)
    "swift": svg(f'<g transform="translate(-1.6 -1.9) scale(1.2)"><path d="M2.6 4.4c2.4 2.4 4.8 4.2 7 5.4-2.6-.4-5-1.6-7-3.2 1.6 2.6 4.2 4.6 7.2 5.2'
                   f' 1.6.3 3-.1 3.8-.7.5.2.8.6 1 1 .4-1.3 0-2.4-.6-3.1.6-2.4-.8-5.2-3.6-6.8 1.2 1.6 1.6 3.6 1 5'
                   f'C9.6 7 6.2 5.6 2.6 4.4z" fill="{tone(ORANGE, "base")}" stroke="{tone(ORANGE, "base")}" stroke-width=".5" stroke-linejoin="round"/></g>'),
    # graphql: hexagon frame, inner triangle, round nodes on the corners
    "graphql": svg(stroke("M8 1.6 13.5 4.8v6.4L8 14.4 2.5 11.2V4.8z", tone(FUCHSIA, "dark"), 1.4)
                   + stroke("M8 1.6 13.5 11.2H2.5z", tone(FUCHSIA, "base"), 1.4)
                   + "".join(f'<circle cx="{x}" cy="{y}" r="1.55" fill="{tone(FUCHSIA, "light")}"/>'
                             for x, y in ((8, 1.6), (13.5, 4.8), (13.5, 11.2), (8, 14.4), (2.5, 11.2), (2.5, 4.8)))),
    # vite: violet rounded triangle with a yellow bolt; a dark cut ring separates the bolt
    "vite": svg(f'<path d="M1.4 2.8 8 14.2l6.6-11.4z" fill="{tone(VIOLET, "base")}" stroke="{tone(VIOLET, "base")}"'
                ' stroke-width="1.6" stroke-linejoin="round"/>'
                + f'<path d="M9.8 1.2 5.4 8.2h3l-1.2 5.6 4.6-7.4H8.6z" fill="{tone(YELLOW, "light")}" stroke="#14141c"'
                ' stroke-width="1.3" stroke-linejoin="round" paint-order="stroke"/>'),
    # vitest: vite's bolt over a bold green check mark (tests passed)
    "vitest": svg(stroke("M1.8 8.4l4.4 4.6 8-9.6", tone(GREEN, "base"), 3.0)
                  + f'<path d="M9.8 1.2 5.4 8.2h3l-1.2 5.6 4.6-7.4H8.6z" fill="{tone(YELLOW, "light")}" stroke="#14141c"'
                  ' stroke-width="1.3" stroke-linejoin="round" paint-order="stroke"/>'),
    # image (png, webp, jpg, gif...): bare landscape, no plate, filling the cell
    "image": svg(f'<circle cx="11.8" cy="4.2" r="2.4" fill="{tone(YELLOW, "light")}"/>'
                 + f'<path d="M.9 14.2 6 6.4l4.4 7.8z" fill="{tone(GREEN, "base")}" stroke="{tone(GREEN, "base")}"'
                 ' stroke-width="1.2" stroke-linejoin="round"/>'
                 + f'<path d="M7.6 14.2l3.8-5.6 3.8 5.6z" fill="{tone(GREEN, "light")}" stroke="{tone(GREEN, "light")}"'
                 ' stroke-width="1.2" stroke-linejoin="round"/>'),
    # mdx: bold M and a down arrow on a yellow plate (X dropped: unreadable at 16 px)
    "mdx": svg(plate(YELLOW)
               + stroke("M2.8 11.2V4.8l2.4 3.2 2.4-3.2v6.4", tone(YELLOW, "light"), 1.9)
               + stroke("M11.2 4.6v6.4M9.4 9.2l1.8 1.9 1.8-1.9", tone(YELLOW, "base"), 1.9)),
}

def star(cx, cy, r_out, r_in, n=5, rot=-90):
    import math
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / n)
        pts.append(f"{cx + r * math.cos(a):.2f} {cy + r * math.sin(a):.2f}")
    return "M" + "L".join(pts) + "z"


CUT = "#14141c"  # editor background: the dark gap ring between overlapping parts

MORE = {
    # gradle: a solid elephant (body, legs, raised trunk), teal
    "gradle": svg(f'<g transform="translate(-1.5 -2.2) scale(1.2)"><path d="M1.8 13V9.2a4.2 4.2 0 0 1 4.2-4.2h4.6a3.4 3.4 0 0 1 3.4 3.4v1.4a1 1 0 0 1-2 0V8.6'
                  f'a1.4 1.4 0 0 0-.6-1.1V13H9.2v-2.2H5.8V13z" fill="{tone(TEAL, "base")}" stroke="{tone(TEAL, "base")}"'
                  ' stroke-width=".8" stroke-linejoin="round"/>'
                  + f'<circle cx="9.4" cy="7.4" r=".9" fill="{CUT}"/></g>'),
    # groovy: a bold rounded star
    "groovy": svg(f'<path d="{star(8, 8.6, 7, 3.2)}" fill="{tone(SKY, "base")}" stroke="{tone(SKY, "base")}" stroke-width="1.4" stroke-linejoin="round"/>'),
    # stylus: a bold green S swirl, bare
    "stylus": svg(stroke("M12 3.6C9.4 1.9 4.4 3 4.6 5.6c.2 2.6 7 1.6 7 4.6 0 2.4-4.4 3.6-7.6 1.8", tone(GREEN, "base"), 2.4)),
    # font (woff, otf, ttf): bold A with a small a
    "font": svg(stroke("M1.6 13.4 5.4 2.8l3.8 10.6M3 9.6h4.8", tone(ROSE, "base"), 2.1)
                + stroke("M14.2 8.6v4.8M14.2 10.9a2 2 0 1 1-.01-.1", tone(ROSE, "light"), 1.9)),
    # http: a globe
    "http": svg(f'<circle cx="8" cy="8" r="6.4" fill="{tone(SKY, "dark")}"/>'
                + stroke("M8 1.6c-2.4 2.4-2.4 10.4 0 12.8M8 1.6c2.4 2.4 2.4 10.4 0 12.8M1.8 8h12.4", tone(SKY, "light"), 1.4)
                + f'<circle cx="8" cy="8" r="6.4" fill="none" stroke="{tone(SKY, "base")}" stroke-width="1.6"/>'),
    # erlang: a bold lowercase e on a rose plate
    "erlang": svg(plate(ROSE) + stroke("M4.4 8.2h7.2c0-2.2-1.6-3.8-3.6-3.8S4.4 6 4.4 8.2s1.6 3.8 3.8 3.8c1.2 0 2.4-.5 3-1.4", tone(ROSE, "light"), 2.0)),
    # webassembly: violet plate with a notch on top and a bold W
    "webassembly": svg(f'<path d="M1 3.6A2.6 2.6 0 0 1 3.6 1h1.8a2.6 2.6 0 0 0 5.2 0h1.8A2.6 2.6 0 0 1 15 3.6v8.8a2.6 2.6 0 0 1-2.6 2.6H3.6A2.6 2.6 0 0 1 1 12.4z" fill="{tone(VIOLET, "base")}"/>'
                       + stroke("M3.4 7.2 4.8 12.4 6.4 8.6 8 12.4 9.6 7.2", tone(VIOLET, "plate"), 1.5)
                       + stroke("M10.6 12.4l1.6-5.2 1.6 5.2M11.1 10.8h2.2", tone(VIOLET, "plate"), 1.4)),
    # autohotkey: bold H on a green plate
    "autohotkey": svg(plate(GREEN) + stroke("M5 4v8M11 4v8M5 8h6", tone(GREEN, "light"), 2.2)),
    # tree: a stacked pine with a trunk
    "tree": svg(f'<path d="M8 1.2 12.4 6.4h-2l3.2 4H2.4l3.2-4h-2z" fill="{tone(GREEN, "base")}" stroke="{tone(GREEN, "base")}" stroke-width="1.1" stroke-linejoin="round"/>'
                + stroke("M8 11v3.6", tone(AMBER, "dark"), 2.2)),
    # postcss: ring with a triangle inside
    "postcss": svg(f'<circle cx="8" cy="8" r="6.2" fill="none" stroke="{tone(ROSE, "base")}" stroke-width="1.8"/>'
                   + stroke("M8 3.8 11.8 10.6H4.2z", tone(ROSE, "light"), 1.6)),
    # mathematica (.nb): a bold seven-point star
    "mathematica": svg(f'<path d="{star(8, 8.4, 7, 3.8, n=7)}" fill="{tone(ROSE, "base")}" stroke="{tone(ROSE, "base")}" stroke-width="1.2" stroke-linejoin="round"/>'
                       + f'<circle cx="8" cy="8.4" r="1.6" fill="{tone(ROSE, "plate")}"/>'),
    # slim: a smiling face in a rounded square
    "slim": svg(f'<rect x="1.6" y="1.6" width="12.8" height="12.8" rx="3.6" fill="{tone(AMBER, "base")}"/>'
                + f'<circle cx="5.6" cy="6.4" r="1.2" fill="{tone(AMBER, "plate")}"/><circle cx="10.4" cy="6.4" r="1.2" fill="{tone(AMBER, "plate")}"/>'
                + stroke("M4.8 9.6c1.6 2 4.8 2 6.4 0", tone(AMBER, "plate"), 1.6)),
    # opa (.rego): a horned helmet
    "opa": svg(f'<path d="M3.4 12.4a4.6 4.6 0 0 1 9.2 0z" fill="{tone(SKY, "base")}" stroke="{tone(SKY, "base")}" stroke-width="1.2" stroke-linejoin="round"/>'
               + stroke("M3.6 8.6C1.6 7.4 1.4 5 2.2 3.2M12.4 8.6c2-1.2 2.2-3.6 1.4-5.4", tone(SKY, "light"), 1.8)),
    # processing (.pde): bold P on a blue plate
    "processing": svg(plate(BLUE) + stroke("M5.4 12.4V3.8h2.8a2.4 2.4 0 0 1 0 4.8H5.4", tone(BLUE, "light"), 2.1)),
    # cobol: bold C on a blue plate
    "cobol": svg(plate(INDIGO) + stroke("M11.2 5.2a4 4 0 1 0 0 5.6", tone(INDIGO, "light"), 2.2)),
    # vim: green diamond with a bold V
    "vim": svg(f'<path d="M8 .8 15.2 8 8 15.2.8 8z" fill="{tone(GREEN, "base")}" stroke="{tone(GREEN, "base")}" stroke-width="1.2" stroke-linejoin="round"/>'
               + stroke("M5.2 5.2 8 11l2.8-5.8", tone(GREEN, "plate"), 2.0)),
    # prettier: staggered bars in four hues
    "prettier": svg(stroke("M1.8 3h6.4", tone(TEAL, "base"), 2.0) + stroke("M11 3h3.2", tone(YELLOW, "base"), 2.0)
                    + stroke("M4.4 6.4h9.8", tone(ROSE, "base"), 2.0) + stroke("M1.8 9.8h3.6", tone(VIOLET, "light"), 2.0)
                    + stroke("M8.2 9.8h6", tone(TEAL, "light"), 2.0) + stroke("M1.8 13.2h8.4", tone(YELLOW, "light"), 2.0)),
    # babel: a bold yellow B, bare
    "babel": svg(stroke("M4.4 2.4v11.2h4.4a3 3 0 0 0 0-6H4.4h3.8a2.6 2.6 0 0 0 0-5.2H4.4", tone(YELLOW, "base"), 2.3)),
}
ICONS.update(MORE)

TEX = svg(stroke("M1.8 3.4h7.4M5.5 3.4v9.8", tone(TEAL, "base"), 2.2) + stroke("M9.6 8.2l4.6 5.2M14.2 8.2l-4.6 5.2", tone(TEAL, "light"), 2.0))
MORE2 = {
    # zig: a bold slanted Z
    "zig": svg(stroke("M3.2 3.4h9.4L3.4 12.6h9.4", tone(AMBER, "base"), 2.4)),
    # tex family (.tex, .sty, .dtx): bold T and x, one icon for all
    "tex": TEX, "sty": TEX, "dtx": TEX,
    # editorconfig: three setting sliders
    "editorconfig": svg(stroke("M2.2 4h11.6M2.2 8h11.6M2.2 12h11.6", tone(ROSE, "dark"), 1.6)
                        + "".join(f'<circle cx="{x}" cy="{y}" r="1.9" fill="{tone(ROSE, "light")}"/>'
                                  for x, y in ((10.4, 4), (5, 8), (8.8, 12)))),
    # jest: a bold J with three dots above, red
    "jest": svg(stroke("M10 6.6v3.4a3.6 3.6 0 0 1-7.2 0", tone(ROSE, "base"), 2.3)
                + "".join(f'<circle cx="{x}" cy="2.6" r="1.5" fill="{tone(ROSE, "light")}"/>' for x in (4.6, 8.6, 12.6))),
    # gitpod: a bold orange G
    "gitpod": svg(stroke("M12 4.4a5 5 0 1 0 1.2 4.4H8.6", tone(ORANGE, "base"), 2.4)),
    # shadcn: two light slashes
    "shadcn": svg(stroke("M13.6 8.6 8.6 13.6M12.8 2.6 2.6 12.8", "#d6dae2", 2.3)),
}
ICONS.update(MORE2)

MORE3 = {
    # wit (WebAssembly interface types): bold W on a teal plate
    "wit": svg(plate(TEAL) + stroke("M3.4 4.6 5.2 11.4 8 6.6l2.8 4.8 1.8-6.8", tone(TEAL, "light"), 1.9)),
    # tsdoc: a bold six-arm asterisk on a green plate
    "tsdoc": svg(plate(GREEN) + stroke("M8 3.6v8.8M4.2 5.8l7.6 4.4M4.2 10.2l7.6-4.4", tone(GREEN, "light"), 2.0)),
    # skill: a hexagon with an inner hexagon ring cut out
    "skill": svg(f'<path d="M8 1.2 14 4.6v6.8L8 14.8 2 11.4V4.6z" fill="{tone(INDIGO, "base")}" stroke="{tone(INDIGO, "base")}" stroke-width="1" stroke-linejoin="round"/>'
                 + f'<path d="M8 4.6 11 6.3v3.4L8 11.4 5 9.7V6.3z" fill="none" stroke="{CUT}" stroke-width="1.5" stroke-linejoin="round"/>'),
}
ICONS.update(MORE3)

if __name__ == "__main__":
    for name, text in ICONS.items():
        open(os.path.join(OUT, name + ".svg"), "w").write(text)
    print("wrote", len(ICONS), "icons to", OUT)
