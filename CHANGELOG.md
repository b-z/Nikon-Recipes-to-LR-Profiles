# Changelog

Notable changes to the released profiles and tools. Profile releases are on the [Releases page](https://github.com/b-z/Nikon-Recipes-to-LR-Profiles/releases).

## Unreleased

### Profiles
- **One name per recipe in every pack.** A recipe now has the same Profile Browser group and name in the camera packs and in the Adobe pack: groups `NRLR - <creator>` and names `<recipe> by <creator> [NRLR]`, without the `Y9`/`Y8` code. UUIDs are unchanged, so importing the next release renames the installed profiles instead of adding a second set. Y9 and Y8 stay as the names of the two methods on the website and in the documentation.
- Whether Lightroom then shows a single entry on photos from a camera that has its own pack, when both that pack and the Adobe pack are installed, is not known yet: `examples/same-name-test/` holds two test profiles to check it. Lightroom profiles can be restricted to one camera model but cannot exclude one, so the Adobe pack cannot be hidden for the Nikon bodies.

### Website
- **By tag** in the list menu groups recipes by their color-analysis tags (high contrast, warm, shadows green · highlights yellow, …), largest groups first; split toning, toned, selective-color and lighter/darker tags have one subgroup per combination. Search also matches tags.
- The tone chart shows a reference gray scale above the recipe's grays.
- After a download starts, the sponsor dialog opens with a short confirmation (every time for the full packs, once per visit for single recipes); the single-recipe dialog has a sponsor link.
- The random-recipe button is a 🎲.

## 1.3.0 — 2026-12-02

### Profiles
- **42 new recipes** from the Nikon-Recipes archive (commit e3b71fb): 28 by SerbanJPG, 5 by Andy Smith, 5 by Blair Maynes and 4 by J. Alejandre, in every camera pack and in the Adobe pack (278 recipes in all). They are fitted exactly like the others: each camera pack on that camera's own chart, the Adobe pack on Adobe Standard. Their chart scores are in the same range as the existing recipes (median held-out difference 0.45 ΔE on the Z 8).
- The 236 existing profiles are unchanged, with the same names and UUIDs.

### Website
- The new recipes are marked **[New]** in the recipe list.
- A dice button next to the previous/next arrows jumps to a random recipe (among the recipes the list currently shows).
- The comparison source "Y8 · previous" is now called "Y8 · Adobe universal".
- **Color analysis** below the sample photos: tags such as "warm", "muted" or "orange lighter · blue darker", the recipe's tone curve, and a ring of 24 colors before and after the recipe, all measured from the profile relative to Camera Flexible Color. Black-and-white and selective-color recipes are recognized.
- **Original recipe settings**, read from the NP3 file and checked against NX Studio: tone sliders or custom curve, saturation, Color Blender, Color Grading and detail settings.

### Tools
- `nikon_recipes_lr.np3.settings()` decodes a recipe's settings; `website/scripts/make_insights.py` writes `website/data/insights.json` for the website.
- `scripts/build_release_profiles.py --samples` refits from saved chart samples instead of the NX Studio TIFFs.
- The Adobe pack's tables are listed in `docs/adobe_manifest.json` (formerly `website/data/release_0.2.0_manifest.json`), which now also holds recipes added after 0.2.0; `--adobe-profiles` replaces `--previous-profiles` (the old name still works). Every manifest row records the release that added the recipe (`added`).
- Fixed: relabelling a profile whose group already had the `NRLR Y9 - ` prefix doubled the prefix.

## 1.2.0 — 2026-10-23

### Profiles
- **Short, findable names.** The project is now called **NRLR** (Nikon Recipes to LR Profiles). Profile Browser groups are `NRLR Y9 - <creator>` in the camera packs and `NRLR Y8 - <creator>` in the Adobe pack, without the release number and without nested `/` paths (`ThirdParty/` is gone); names end in `[NRLR Y9]` or `[NRLR Y8]`. Search for "NRLR" to find this project again.
- UUIDs no longer change from release to release: importing a newer release replaces the profiles instead of adding another set. The tables are the same as in 1.1.0.

### Website and documentation
- README title "NRLR - Nikon Recipes to LR Profiles"; the website shows NRLR in its header, calls the comparison sources "NX Studio original" and "Our conversion".
- The help dialog and READMEs list the advantages over the official recipes (adjustable strength; cameras the official recipes do not support). The comparison help section is removed, and the help notes that recipes can be downloaded one by one.
- On phones, the recipe list has a prominent button in the top bar and above the recipe.
- The gallery opens on F400H.

## 1.1.0 — 2026-10-23

### Profiles
- **A color table for each camera.** The camera packs no longer share the Z 8 tables: every pack is fitted on a chart made from that camera's own RAW data, with the same fitter, patches and NX Studio settings as the Z 8. Camera Raw and NX Studio do not place every body's brightness in the same way, so on other bodies the Z 8 tables were 0.1–1.6 ΔE further from NX Studio (median over recipes); with their own tables every body is as close as the Z 8 (held-out patches, median over the 236 recipes):

  | Body | Z 8 table | Own table |
  |---|---:|---:|
  | Z f | 1.02 | 0.52 |
  | Z 9 | 1.06 | 0.48 |
  | Z50II | 2.12 | 0.54 |
  | Z6III | 0.60 | 0.51 |
  | Z5II | 0.89 | 0.51 |
  | ZR | 1.33 | 0.52 |

  The own table is closer for 1,414 of 1,416 recipe–body pairs. The Z 8 pack keeps the 1.0 tables. [Details](docs/Y9_FLEX_BASE.md#one-table-per-camera).
- New group **Nikon Recipes LR 1.1** (and **Nikon Recipes LR 1.1 Adobe**) with new names and UUIDs, so 1.1 can be installed next to 1.0. The Adobe pack keeps the Y8 tables.

### Calibration kits and tools
- Kits for the Z 9, Z f, Z50II, Z6III, Z5II and ZR in `calibration/<camera>/`. The Z 9, Z f and Z50II kits include the chart RAW; the others explain how to make it from your own photo.
- `scripts/make_chart.py` makes a chart for another Nikon body from one of its NEFs and finds the patches in a rendered TIFF.
- `scripts/build_release_profiles.py --camera <body>` fits on that body's kit; `package_release.py` and the website put each body's table into its pack (`--camera-profiles`, manifests in `docs/camera_manifests/`).
- `scripts/build_release_profiles.py` fits all recipes of a release from NX Studio exports of the calibration chart, with the release naming, scores and banding audit; the Z 8 kit includes the fixed training/test split (`splits.npz`).
- `build_profile` accepts a release UUID, short name and description.

### Documentation and website
- README and website list what the project offers beyond NX Studio: adjustable strength, cameras the official recipes do not support (any camera with the Adobe pack), tables measured per camera, and photos taken before a recipe existed.

## 1.0.1 — 2026-10-23

### Profiles
- **One pack per camera.** The 1.0 tables now come in a pack for every Nikon body that has a Camera Flexible Color profile in Lightroom: Z 8, Z 9, Z f, Z6III, Z5II, Z50II and ZR. A profile can be restricted to only one camera model, so each pack has its own restriction and UUIDs; the tables are the same. The Z 8 pack is identical to 1.0.0. On sample RAW files from a Z f and a Z6III the camera packs were closer to NX Studio than the Adobe pack.
- **Adobe pack** for every other camera: the Y8 tables on Adobe Standard without a camera restriction, in the group **Nikon Recipes LR 1.0 Adobe**.
- No checksum file; each ZIP has its own README and manifest.

### Website and tools
- "Download this recipe" and the download dialog ask for the camera and download the matching profile or pack.
- `scripts/package_release.py` builds all packs; `src/nikon_recipes_lr/cameras.py` defines them.

## 1.0.0 — 2026-10-22

### Profiles
- All 236 profiles are now built on **Camera Flexible Color** instead of Adobe Standard (internally "Y9"), with the same fitting settings as 0.2. Camera Raw lowers the black level of Adobe Standard depending on the darkest pixels of each photo, which made shadows in daylight photos darker and more saturated than in NX Studio; Camera Flexible Color keeps the sensor's black level. All 236 recipes are closer to NX Studio on the chart (median 0.70 → 0.51 ΔE) and 235 have a lower banding-risk score (median 0.46 → 0.36). [Details](docs/Y9_FLEX_BASE.md).
- The profiles are limited to the **Nikon Z 8**, because the base profile and the calibration are specific to it. Release 0.2.0 remains available for other cameras.
- New group **Nikon Recipes LR 1.0** with new names and UUIDs, so 1.0 can be installed next to 0.2.
- The release ZIP contains a README with installation and usage steps in English, Chinese and Japanese.

### Tools
- New `sidecars` command: reads the Picture Control name each NEF records and writes an XMP sidecar that applies the matching profile when the photo is imported into Lightroom Classic or opened in Camera Raw.
- `fit`, `export` and `render` accept `--base` (`Adobe Standard` or `Camera Flexible Color`).
- `fit` uses the smooth spline method of the released profiles by default (`--method spline`, 16 control points, λ 0.001). The previous direct table fit is available as `--method native`.
- `fit` and `export` accept `--group` and `--camera`. Custom profiles go to the `Nikon Recipes LR/Custom` group, and their UUID is derived from group and name.
- `--version` option; clearer error messages.

### Calibration kit and documentation
- The repository now contains a [Z 8 calibration kit](calibration/z8/) (chart, NX Studio settings and Camera Raw measurements for both base profiles), so recipes can be converted with NX Studio and Python alone: [Convert your own recipe](docs/en/convert-your-own-recipe.md). The chart is the one used for every release, now in a file whose metadata and previews come from a published sample photograph.
- New guides: [Apply profiles automatically](docs/en/auto-apply.md), adding new recipes (in the releasing guide), and a rewritten explanation of [the scores](docs/en/metrics.md).
- README, catalog and guides rewritten for photographers, in English, Chinese and Japanese.
- Added a Code of Conduct, security policy, changelog, release guide, issue forms and a lint step (ruff) in CI.

### Website
- Redesigned gallery in English, Chinese and Japanese: help and download dialogs, recipes listed by folder, all previews at 1280 px through the same steps, per-recipe downloads of the release profiles (1.0 and 0.2), and a mobile layout.
- New build scripts `website/scripts/make_previews.py` and `build_site.py`; the earlier ingest and gallery scripts and the Y7 gallery data were removed.
- Releases attach only the profiles ZIP and checksums; the sample RAWs stay on the v0.1.0 release.

## 0.2.0 — 2026-10-19

### Profiles
- All 236 recipes now use the **Y8** fit: a bounded C2 cubic spline with 16 control points per axis, sampled to the 32³ table. It gives smoother gradients at some cost in chart accuracy (214 of 236 recipes have a higher chart ΔE than Y7; median 0.47 → 0.70).
- The 58 recipes that still showed banding with Y7 were checked on several photographs with Y8 and no banding was observed. The other 178 were not individually reviewed.
- New group **Nikon Recipes LR 0.2** with new names and UUIDs, so 0.2 can be installed next to 0.1.

### Documentation
- Recipe catalog generated from the release manifest, with Y7 scores for comparison.

## 0.1.0 — 2026-10-08

- First public release: 236 Nikon recipe conversions (19 YC7 + 217 YC4 tables) in the group **Nikon Recipes LR 0.1**.
- Comparison gallery with NX Studio references for all recipes on four photographs.
- Four sample Z 8 RAW files for testing and comparison.
