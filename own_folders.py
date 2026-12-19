#!/usr/bin/env python3
"""Hand-drawn folder icons, written as final SVGs (no automatic restyle).

The folder body (back panel, front panel, colours) comes from folder.py so these match every other
folder; only the badge is drawn here, directly in icon coordinates. Badge details are cut out with a
mask, so the editor background shows through them, like flow's. build.py copies own_folders_final/*
into the theme untouched and points folder-<name> and folder-<name>-open at them.
"""
import colorsys
import os

from flat import hexc, parse, snap_hue
from folder import BACK, BACK_L, BADGE_L, BODY_SAT, EDGE_L, FRONT_CLOSED, FRONT_L, FRONT_OPEN

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "own_folders_final")
RING = 2.4  # stroke width of the dark gap around the badge, in icon units (1.2 on each side)


def folder_svg(src_hex, badge, details, opened):
    """badge: SVG elements of the badge silhouette (no fill); details: elements cut out of the badge."""
    h, _, _ = colorsys.rgb_to_hls(*parse(src_hex))
    h = snap_hue(h)

    def col(l, s=BODY_SAT):
        return hexc(colorsys.hls_to_rgb(h, l, s))

    bright = col(BADGE_L, 1.0)
    front = FRONT_OPEN if opened else FRONT_CLOSED
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><defs>'
        '<mask id="cut" maskUnits="userSpaceOnUse" x="-2" y="-2" width="20" height="20">'
        '<rect x="-2" y="-2" width="20" height="20" fill="#fff"/>'
        f'<g fill="#000" stroke="#000" stroke-width="{RING}" stroke-linejoin="round">{badge}</g></mask>'
        '<mask id="det" maskUnits="userSpaceOnUse" x="-2" y="-2" width="20" height="20">'
        '<rect x="-2" y="-2" width="20" height="20" fill="#fff"/>'
        f'<g fill="#000" stroke="#000" stroke-linecap="round" stroke-linejoin="round">{details}</g></mask></defs>'
        f'<g mask="url(#cut)"><path d="{BACK}" fill="{col(BACK_L)}"/>'
        f'<path d="{front}" fill="{col(FRONT_L)}" stroke="{col(EDGE_L)}" stroke-width="0.3"/></g>'
        f'<g mask="url(#det)" fill="{bright}" stroke="{bright}" stroke-linejoin="round">{badge}</g></svg>'
    )


FOLDERS = {
    # git: a rounded diamond with the branch (trunk, fork, three nodes) cut out
    "git": ("#ff7043",
            '<path d="M10.9 5.4 16.4 10.9 10.9 16.4 5.4 10.9z" stroke-width="1.4"/>',
            '<path d="M8.6 8.6 10.6 10.6V14M10.6 10.6l2 2" fill="none" stroke-width="1"/>'
            '<circle cx="10.6" cy="10.6" r="1.15" stroke="none"/><circle cx="10.6" cy="14" r="1.15" stroke="none"/>'
            '<circle cx="12.6" cy="12.6" r="1.15" stroke="none"/>'),
    # base: a foundation block in three layers (two gaps cut across)
    "base": ("#8d6e63",
             '<rect x="6.2" y="6.6" width="9.4" height="8.8" rx="2" stroke-width=".6"/>',
             '<path d="M5 9.6h12M5 12.4h12" fill="none" stroke-width="1"/>'),
    # export: a tile with a bold arrow leaving through the top right corner
    "export": ("#ff8a65",
               '<rect x="6" y="6.2" width="9.6" height="9.6" rx="2.6" stroke-width=".6"/>',
               '<path d="M8.6 13.2 12.8 9M9.6 8.6h3.6v3.6" fill="none" stroke-width="1.5"/>'),
    # import: the same tile with the arrow coming in toward the bottom left corner
    "import": ("#afb42b",
               '<rect x="6" y="6.2" width="9.6" height="9.6" rx="2.6" stroke-width=".6"/>',
               '<path d="M13 8.8 8.8 13M8.4 9.4v3.6H12" fill="none" stroke-width="1.5"/>'),
    # forgejo: a tile with a forked path (two nodes up, one down) cut out
    "forgejo": ("#ff6d00",
                '<rect x="6" y="6.2" width="9.6" height="9.6" rx="2.6" stroke-width=".6"/>',
                '<path d="M8.8 8.8v1.4a2 2 0 0 0 2 2M12.8 8.8v1.4a2 2 0 0 1-2 2v1.4" fill="none" stroke-width="1.2"/>'
                '<circle cx="8.8" cy="8.6" r="1.1" stroke="none"/><circle cx="12.8" cy="8.6" r="1.1" stroke="none"/>'
                '<circle cx="10.8" cy="13.8" r="1.1" stroke="none"/>'),
    # bower: a round bird (body disc) with an eye and a wing arc cut out
    "bower": ("#ffb300",
              '<circle cx="10.8" cy="11" r="5"/>',
              '<circle cx="12.6" cy="9.4" r="1" stroke="none"/><path d="M7.8 12.2c1.4 1.6 3.6 1.8 5.2.6" fill="none" stroke-width="1.2"/>'),
    # aurelia: a tile crossed by three diagonal stripes
    "aurelia": ("#f06292",
                '<rect x="6" y="6.2" width="9.6" height="9.6" rx="2.6" stroke-width=".6"/>',
                '<path d="M6.4 12.4l6-6M8.6 15.4l7-7" fill="none" stroke-width="1.1"/>'),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (src, badge, details) in FOLDERS.items():
        for opened, suffix in ((False, ""), (True, "-open")):
            with open(os.path.join(OUT, f"folder-{name}{suffix}.svg"), "w") as f:
                f.write(folder_svg(src, badge, details, opened))
    print("wrote", 2 * len(FOLDERS), "folder icons to", OUT)
