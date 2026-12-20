#!/usr/bin/env python3
"""Rasterize the redistributable guest glyph coverage from Inter (Pillow/FreeType)."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def write_atlas(font_path, output):
    data = bytearray()
    fonts = []
    for size, weight in ((14, 500), (18, 550), (24, 600), (36, 650)):
        font = ImageFont.truetype(font_path, size)
        font.set_variation_by_axes([size, weight])
        glyphs = []
        for number in [*range(32, 127), *range(1040, 1104), 1025, 1105]:
            character = chr(number)
            left, top, right, bottom = font.getbbox(character, anchor="ls")
            width, height = right - left, bottom - top
            coverage = Image.new("L", (width, height))
            if width and height:
                ImageDraw.Draw(coverage).text((-left, -top), character, 255, font=font, anchor="ls")
            pixels = coverage.tobytes()
            start = len(data)
            for index in range(0, len(pixels), 2):
                high = (pixels[index] + 8) // 17
                low = (pixels[index + 1] + 8) // 17 if index + 1 < len(pixels) else 0
                data.append(high * 16 + low)
            glyphs.append((start, left, top, width, height, round(font.getlength(character))))
        fonts.append(glyphs)
    with Path(output).open("w", encoding="ascii") as stream:
        stream.write("/* Generated Inter glyph coverage, SIL OFL 1.1. See ui/OFL-Inter.txt. */\n")
        stream.write("static const struct glyph ui_fonts[4][161] = {\n")
        for glyphs in fonts:
            stream.write("    {\n")
            for glyph in glyphs:
                stream.write("        {" + ", ".join(map(str, glyph)) + "},\n")
            stream.write("    },\n")
        stream.write("};\nstatic const uint8_t ui_coverage[] = {\n")
        for offset in range(0, len(data), 20):
            stream.write("    " + ", ".join(f"0x{byte:02x}" for byte in data[offset:offset + 20]) + ",\n")
        stream.write("};\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font")
    parser.add_argument("output")
    args = parser.parse_args()
    write_atlas(args.font, args.output)
