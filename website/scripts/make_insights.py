"""Write website/data/insights.json: each recipe's color "flavor" and its original settings.

The flavor is measured from the reference profile's color table, which maps Camera Flexible Color (the
recipe's starting point) to the recipe as NX Studio renders it, so it describes what the recipe itself
changes: a tone curve along the neutral axis, the colors a ring of 24 hues turns into, and a few tags.
The settings are read from the recipe's NP3 file (see nikon_recipes_lr.np3.settings).

  python website/scripts/make_insights.py --profiles /path/to/1.0-reference-profiles --np3 /path/to/Nikon-Recipes
"""

import argparse
import json
import math
from pathlib import Path

import numpy as np

from nikon_recipes_lr.color import M_A2XYZ, WP, G, lab
from nikon_recipes_lr.np3 import parse_bytes, settings
from nikon_recipes_lr.profile import read_profile
from nikon_recipes_lr.tetrahedral import lookup

ROOT = Path(__file__).resolve().parents[2]
D65 = np.array([0.95047, 1.0, 1.08883])
XYZ_TO_SRGB = np.array(
    [[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]]
)
HUES = np.arange(0, 360, 15)
RING_L, RING_C = 60, 38
# Lab hue angle -> color name used in tags (the front end translates the names)
HUE_NAMES = ((0, "magenta"), (40, "red"), (70, "orange"), (95, "yellow"), (135, "yellow-green"), (165, "green"),
             (200, "cyan"), (250, "blue"), (300, "purple"), (360, "magenta"))  # fmt: skip


def lab_to_xyz(L):
    L = np.asarray(L, float)
    fy = (L[..., 0] + 16) / 116
    f = np.stack([fy + L[..., 1] / 500, fy, fy - L[..., 2] / 200], -1)
    return np.where(f > 6 / 29, f**3, (116 * f - 16) / (24389 / 27))


def lab_to_adobe(L):
    lin = (lab_to_xyz(L) * WP) @ np.linalg.inv(M_A2XYZ).T
    inside = (lin.min(-1) >= -1e-4) & (lin.max(-1) <= 1 + 1e-4)
    return np.power(np.clip(lin, 0, 1), 1 / G), inside


def hex_colors(L):
    lin = np.clip((lab_to_xyz(L) * D65) @ XYZ_TO_SRGB.T, 0, 1)
    s = np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return ["".join(f"{int(round(c * 255)):02x}" for c in px) for px in s.reshape(-1, 3)]


def hue_name(a, b):
    h = math.degrees(math.atan2(b, a)) % 360
    return min(HUE_NAMES, key=lambda x: abs(x[0] - h))[1]


GRAY = np.linspace(0, 1, 17)[:, None].repeat(3, 1)
RING_IN = np.stack(
    [np.full(len(HUES), RING_L), RING_C * np.cos(np.radians(HUES)), RING_C * np.sin(np.radians(HUES))], -1
)
RING_RGB, _ok = lab_to_adobe(RING_IN)
assert _ok.all()
_rng = np.random.default_rng(0)
_cand = np.stack([_rng.uniform(25, 85, 4000), _rng.uniform(-60, 60, 4000), _rng.uniform(-60, 60, 4000)], -1)
_chroma = np.hypot(_cand[:, 1], _cand[:, 2])
_cand = _cand[(_chroma > 15) & (_chroma < 55)]
_rgb, _ok = lab_to_adobe(_cand)
SAMPLES = _rgb[_ok][:1500]


def flavor(lut):
    gi, go = lab(GRAY), lab(lookup(lut, GRAY))
    ri, ro = lab(RING_RGB), lab(lookup(lut, RING_RGB))
    si, so = lab(SAMPLES), lab(lookup(lut, SAMPLES))
    ring_chroma = np.hypot(ro[:, 1], ro[:, 2])
    no_color = float(np.median(np.hypot(so[:, 1], so[:, 2]))) < 3
    kind = ("selective" if ring_chroma.max() >= 10 else "mono") if no_color else "color"
    mid = (gi[:, 0] > 35) & (gi[:, 0] < 70)
    m = dict(
        contrast=float(np.polyfit(gi[mid, 0], go[mid, 0], 1)[0]),
        black=float(go[0, 0]),
        brightness=float(np.mean(so[:, 0] - si[:, 0])),
        warmth=float(np.mean(go[4:14, 2])),
        tint=float(np.mean(go[4:14, 1])),
        saturation=float(np.median(np.hypot(so[:, 1], so[:, 2]) / np.hypot(si[:, 1], si[:, 2]))),
    )
    tags = []
    if kind == "selective":
        kept = ri[int(np.argmax(ring_chroma))]
        tags.append(dict(k="selective", c=hue_name(kept[1], kept[2])))
    elif kind == "mono":
        tags.append(dict(k="mono"))
    if kind != "color":
        hi, lo = int(np.argmax(ro[:, 0])), int(np.argmin(ro[:, 0]))
        if ro[hi, 0] - ro[lo, 0] > 12:
            tags.append(dict(k="filter", hi=hue_name(*ri[hi, 1:]), lo=hue_name(*ri[lo, 1:])))
        if math.hypot(m["tint"], m["warmth"]) > 2:
            tags.append(dict(k="toned", c=hue_name(m["tint"], m["warmth"])))
    else:
        if m["warmth"] > 4:
            tags.append(dict(k="warm"))
        elif m["warmth"] < -1.5:
            tags.append(dict(k="cool"))
        if m["tint"] > 3:
            tags.append(dict(k="magenta"))
        elif m["tint"] < -3:
            tags.append(dict(k="green"))
        if m["saturation"] > 1.25:
            tags.append(dict(k="vivid"))
        elif m["saturation"] < 0.85:
            tags.append(dict(k="muted"))
        sh, hl = go[3, 1:], go[13, 1:]
        if np.hypot(*sh) > 2.5 and np.hypot(*hl) > 2.5 and hue_name(*sh) != hue_name(*hl):
            tags.append(dict(k="split", s=hue_name(*sh), h=hue_name(*hl)))
    if m["contrast"] > 1.5:
        tags.append(dict(k="contrasty"))
    elif m["contrast"] < 1.05:
        tags.append(dict(k="soft"))
    if m["black"] > 3:
        tags.append(dict(k="faded"))
    if m["brightness"] > 5:
        tags.append(dict(k="bright"))
    elif m["brightness"] < -5:
        tags.append(dict(k="dark"))
    return dict(
        kind=kind,
        tags=tags[:4],
        metrics={k: round(v, 3) for k, v in m.items()},
        tone=dict(x=np.round(gi[:, 0], 1).tolist(), y=np.round(go[:, 0], 1).tolist(), out=hex_colors(go)),
        ring=dict(
            inp=hex_colors(ri),
            out=hex_colors(ro),
            ab=np.round(ro[:, 1:], 1).tolist(),
        ),
    )


def recipe_settings(path):
    s = settings(path)
    base = dict(parse_bytes(Path(path).read_bytes())[0]).get(0x300, b"")
    s["flexible_color"] = base[:2] == b"\x00\x20"
    if s["curve"]:
        s["curve"] = [round(v, 4) for v in s["curve"][::8] + [s["curve"][-1]]]  # 33 points
    if not s["flexible_color"]:
        # Other base Picture Controls (monochrome) use panels not checked against NX Studio yet.
        s.update(tone=None, saturation=None, blender=None, grading=None)
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--profiles", type=Path, required=True, help="Reference (Nikon Z 8) profiles of release 1.0")
    p.add_argument("--np3", type=Path, required=True, help="Local clone of the Nikon-Recipes archive")
    p.add_argument("--output", type=Path, default=ROOT / "website/data/insights.json")
    args = p.parse_args()
    rows = json.loads((ROOT / "docs/release_manifest.json").read_text(encoding="utf-8"))
    np3 = {f.stem.replace(" ", "_"): f for f in args.np3.rglob("*") if f.suffix.lower() == ".np3"}
    out = {}
    for row in rows:
        lut, _ = read_profile(args.profiles / row["file"])
        out[row["recipe"]] = dict(flavor=flavor(lut), settings=recipe_settings(np3[row["recipe"]]))
    args.output.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    kinds = {}
    for v in out.values():
        kinds[v["flavor"]["kind"]] = kinds.get(v["flavor"]["kind"], 0) + 1
    print(f"{len(out)} recipes, {kinds}, {args.output.stat().st_size // 1024} KB -> {args.output}")


if __name__ == "__main__":
    main()
