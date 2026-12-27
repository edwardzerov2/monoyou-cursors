# MonoYou Cursors

Monochromatic Xcursor themes, part of the [MonoYou ecosystem](https://edwardzerov2.github.io/monoyou-colors/#apps).

**Helius** and **Luna** each contain nine color families: Amber, Amethyst, Cobalt, Copper, Crimson, Lagoon, Pine, Rose and Slate.

The cursor body uses `base`, outlines use `overlay2`, and badges use `subtext`. All sizes, hotspots, frames, shadows and cursor aliases are preserved from the original monochromatic design.

## Installation

### From source

```bash
git clone https://github.com/edwardzerov2/monoyou-cursors.git
cd monoyou-cursors
bash setup.sh
```

Install a selected theme or just one mode:

```bash
bash setup.sh -t luna -c cobalt
bash setup.sh -t helius -c all
```

Uninstall a theme managed by the installer:

```bash
bash setup.sh uninstall -t luna -c cobalt
```

The default is all 18 themes. Themes install under `${XDG_DATA_HOME:-$HOME/.local/share}/icons`. Select your preferred theme in your desktop cursor settings.

The previous Cold, Neutral and Warm themes remain in Git history; the new installer does not remove existing legacy installations.

## Build

Python 3 is the only build dependency. The generator uses the shared Xcursor source and the palette definitions in `palettes/`.

```bash
python3 build.py --directory dist
python3 build.py --package packages
```

The directory build places the themes under `dist/helius/` and `dist/luna/`. Packaging produces nine archives, one per color family (for example, `monoyou-cursors-cobalt.tar.gz`). Each archive contains both the Helius and Luna variants. Use `-c cobalt --package packages` to build a single pair. Manual extraction and managed installation are separate; do not extract themes over existing managed theme directories. GitHub Actions also builds the packages.

## Credits & License

Based on [Simp1e Adw Dark](https://gitlab.com/cursors/simp1e).

Licensed under the [GNU GPL v3](src/COPYING).
