"""Defensive reader for the observed NCP/NP3 TLV format; semantics remain Nikon-specific."""

import struct
from pathlib import Path


def parse_bytes(data):
    if len(data) > 16 * 1024 * 1024:
        raise ValueError("Recipe exceeds supported size")
    if data[:4] != b"NCP\0":
        raise ValueError("Not an NCP/NP3 recipe")
    records = []
    offset = 4
    while len(data) - offset > 4:
        if offset + 8 > len(data):
            raise ValueError("Truncated TLV header")
        tag, length = struct.unpack_from(">II", data, offset)
        offset += 8
        if length > len(data) - offset - 4:
            raise ValueError("Truncated TLV value or missing trailer")
        records.append((tag, data[offset : offset + length]))
        offset += length
    if len(data) - offset != 4:
        raise ValueError("Expected four-byte recipe trailer")
    return records, data[offset:]


def inspect(path):
    records, trailer = parse_bytes(Path(path).read_bytes())
    tags = dict(records)
    result = dict(
        version=tags.get(0x100, b"").rstrip(b"\0").decode("ascii", "replace"),
        name=tags.get(0x200, b"").rstrip(b"\0").decode("utf-8", "replace"),
        record_count=len(records),
        trailer=trailer.hex(),
        tags=[dict(tag=f"0x{t:06x}", length=len(v)) for t, v in records],
    )
    if 0x10100 in tags:
        result["creator_note"] = tags[0x10100].rstrip(b"\0").decode("utf-8", "replace")
    result["has_color_blender"] = 0x1F00 in tags
    result["has_color_grading"] = 0x2000 in tags
    result["has_explicit_tone_curve"] = 0x2 in tags and len(tags[0x2]) == 578
    return result


BLENDER_COLORS = ("red", "orange", "yellow", "green", "cyan", "blue", "purple", "magenta")
TONE_SLIDERS = (
    ("contrast", 0x1900),
    ("highlights", 0x1A00),
    ("shadows", 0x1B00),
    ("whites", 0x1C00),
    ("blacks", 0x1D00),
)


def settings(path):
    """The recipe's settings as NX Studio shows them for a Flexible Color recipe.

    Checked field by field against NX Studio (CalmBreeze_Dondre, November 2026). Values are NX Studio's slider
    units; ``curve`` is the custom tone curve (256 points, 0..1) when the recipe uses one, in which case
    ``tone`` is None because NX Studio disables those sliders.
    """
    records, _ = parse_bytes(Path(path).read_bytes())
    tags = dict(records)

    def value(tag, scale=1):
        raw = tags.get(tag)
        if not raw or raw[0] in (0xFF, 0x01):
            return None
        return (raw[0] - 128) / scale

    result = dict(
        sharpening=value(0x600, 4),
        mid_range_sharpening=value(0x1600, 4),
        clarity=value(0x700, 4),
        saturation=value(0x1E00),
        tone=None,
        curve=None,
        blender=None,
        grading=None,
    )
    curve = tags.get(0x2)
    if curve and len(curve) == 578:
        result["curve"] = [v / 0x7FFF for v in struct.unpack_from(">256H", curve, 64)]
    else:
        result["tone"] = {name: value(tag) for name, tag in TONE_SLIDERS}
    blender = tags.get(0x1F00, b"")
    if len(blender) >= 24:
        result["blender"] = [
            dict(
                color=c,
                hue=blender[i * 3] - 128,
                saturation=blender[i * 3 + 1] - 128,
                brightness=blender[i * 3 + 2] - 128,
            )
            for i, c in enumerate(BLENDER_COLORS)
        ]
    grading = tags.get(0x2000, b"")
    if len(grading) >= 20:
        zones = []
        for i, zone in enumerate(("shadows", "midtones", "highlights")):
            hi, lo, sat, lum = grading[i * 4 : i * 4 + 4]
            zones.append(dict(zone=zone, hue=(hi - 128) * 256 + lo, saturation=sat - 128, brightness=lum - 128))
        result["grading"] = dict(zones=zones, blending=grading[16] - 128, balance=grading[18] - 128)
    return result
