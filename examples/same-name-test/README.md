# Same-name test

Two test profiles, made by `scripts/make_same_name_test.py`, with the same group (**NRLR - Same-name test**) and the same name (**Same-name test [NRLR]**), the way every recipe is named in the camera packs and the Adobe pack:

| File | Base | Camera | Tint |
|---|---|---|---|
| `same-name-test-z8.xmp` | Camera Flexible Color | Nikon Z 8 only | red |
| `same-name-test-adobe.xmp` | Adobe Standard | any | blue |

Import both, then open the group in the Profile Browser:

1. **On a Nikon Z 8 RAW**: does the group show one entry or two? Apply each entry and note the tint (red = Z 8 version, blue = Adobe version).
2. **On a RAW from any other camera**: the group should show one entry, blue.
3. Optionally, repeat after importing them in the other order, and in Lightroom (cloud) or Camera Raw.

Delete the group afterwards (right-click it in the Profile Browser, or remove the files from the Camera Raw settings folder).
