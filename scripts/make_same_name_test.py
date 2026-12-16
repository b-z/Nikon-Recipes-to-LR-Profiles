"""Write two small profiles that show how Lightroom lists a camera pack and the Adobe pack under the same name.

Both profiles have the group "NRLR - Same-name test" and the name "Same-name test [NRLR]", like a recipe in a
camera pack and in the Adobe pack. They differ only where the real packs differ:

- ``same-name-test-z8.xmp``: Camera Flexible Color, restricted to the Nikon Z 8, tints the photo **red**;
- ``same-name-test-adobe.xmp``: Adobe Standard, no camera restriction, tints the photo **blue**.

The strong tints tell at a glance which of the two Lightroom applied. Usage:

  python scripts/make_same_name_test.py examples/same-name-test

See examples/same-name-test/README.md for what to check in Lightroom.
"""

import argparse
from pathlib import Path

import numpy as np

from nikon_recipes_lr.cameras import REFERENCE, SERIES, SUFFIX, _uuid
from nikon_recipes_lr.profile import build_profile, identity

GROUP = f"{SERIES} - Same-name test"
NAME = f"Same-name test {SUFFIX}"
TINTS = {"z8": (1.0, 0.7, 0.7), "adobe": (0.7, 0.7, 1.0)}


def profiles():
    lut = identity(5)
    out = {}
    for slug, camera, base in (("z8", REFERENCE.restriction, "Camera Flexible Color"), ("adobe", "", "Adobe Standard")):
        out[f"same-name-test-{slug}.xmp"] = build_profile(
            np.clip(lut * np.array(TINTS[slug]), 0, 1),
            NAME,
            "NRLR",
            group=GROUP,
            camera=camera,
            base=base,
            profile_uuid=_uuid("same-name-test", slug),
            description=f"Test profile, not a recipe: {base}, "
            + (f"only for {camera}, tints red." if camera else "any camera, tints blue."),
        )
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, text in profiles().items():
        (args.output / name).write_text(text, encoding="utf-8")
        print(args.output / name)


if __name__ == "__main__":
    main()
