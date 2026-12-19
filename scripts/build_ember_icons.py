"""Builds the Ember icon atlas from the Neon one: same drawings, same layout.

    python scripts/build_ember_icons.py [--sheet preview.png]

The lines of each Neon icon are kept without their glow, in the family's colour, on a square black tile;
the closed shapes get the same colour at 22 %. Needs Pillow.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "assets" / "icons"
CELL = 176       # one icon and the gap around it
EDGE = 14        # the tile starts here, in the cell
INSET = 34       # the drawing starts here: the Neon frame is left out
TILE = (10, 10, 12)
# Colour of the Neon frame -> colour of the family in Ember
FAMILIES = {
    (255, 209, 102): (255, 197, 61),   # collectibles
    (255, 147, 64): (255, 106, 26),    # places
    (255, 77, 140): (255, 143, 177),   # crime
    (108, 242, 160): (95, 211, 138),   # activities
    (197, 139, 255): (180, 140, 255),  # style, food
    (56, 200, 255): (108, 184, 255),   # vehicles
}


def ramp(image, low, high):
    """0 below low, 255 above high."""
    return image.point([max(0, min(255, round((v - low) * 255 / (high - low)))) for v in range(256)])


def ember(cell):
    red, green, blue, alpha = cell.getpixel((CELL // 2, 19))  # on the frame
    out = Image.new("RGBA", (CELL, CELL))
    if not alpha:
        return out  # an empty place of the atlas
    frame = (red, green, blue)
    colour = FAMILIES[min(FAMILIES, key=lambda f: sum((a - b) ** 2 for a, b in zip(f, frame)))]
    grey = Image.new("L", (CELL, CELL))
    inside = (INSET, INSET, CELL - INSET, CELL - INSET)
    # only the middle of a Neon line is paler than the family's colour
    flat = Image.alpha_composite(Image.new("RGBA", cell.size, (0, 0, 0, 255)), cell).convert("RGB")
    red, green, blue = flat.split()
    darkest = ImageChops.darker(ImageChops.darker(red, green), blue)
    low = min(frame) + 20
    grey.paste(ramp(darkest, low, low + 50).crop(inside), inside[:2])
    grey = grey.filter(ImageFilter.MaxFilter(5))  # still readable at the size of a pin
    # what the outside cannot reach is a closed shape
    reach = grey.point(lambda v: 255 if v > 90 else 0)
    ImageDraw.floodfill(reach, (0, 0), 128)
    closed = reach.point(lambda v: 56 if v == 0 else 0)

    draw = ImageDraw.Draw(out)
    box = (EDGE, EDGE, CELL - EDGE - 1, CELL - EDGE - 1)
    draw.rectangle(box, fill=TILE + (255,), outline=colour + (255,), width=7)
    paint = Image.new("RGBA", (CELL, CELL), colour + (255,))
    out.paste(paint, (0, 0), closed)
    out.paste(paint, (0, 0), grey)
    return out


def build():
    neon = Image.open(ICONS / "neon_atlas.png").convert("RGBA")
    atlas = Image.new("RGBA", neon.size)
    for y in range(0, neon.height, CELL):
        for x in range(0, neon.width, CELL):
            atlas.paste(ember(neon.crop((x, y, x + CELL, y + CELL))), (x, y))
    return atlas


def main():
    parser = argparse.ArgumentParser(description="Builds the Ember icon atlas from the Neon one.")
    parser.add_argument("--sheet", type=Path, help="also save a preview on a grey ground")
    args = parser.parse_args()
    atlas = build()
    atlas.save(ICONS / "ember_atlas.png", optimize=True)
    if args.sheet:
        sheet = Image.new("RGBA", atlas.size, (70, 78, 92, 255))
        sheet.alpha_composite(atlas)
        sheet.convert("RGB").save(args.sheet)


if __name__ == "__main__":
    main()
