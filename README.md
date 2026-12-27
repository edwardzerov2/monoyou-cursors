# MonoYou Cursors

Monochromatic Xcursor themes for Helius and Luna. See the [MonoYou website](https://edwardzerov2.github.io/monoyou-colors/) for palettes and the ecosystem.

## Installation

### From release

Install with curl and Python 3.12+:

```bash
curl -fsSL https://raw.githubusercontent.com/edwardzerov2/monoyou-cursors/main/install.sh | bash -s -- -c cobalt
```

Omit `-c` to install all colors, or use `-t helius` / `-t luna` to install a single mode. From a local checkout, use `bash install.sh uninstall -c cobalt` to remove a managed pair. The installer resolves the latest stable release, verifies the SHA-256 checksums, and stages all selected packages before installing.

For manual installation, download a color pair from the [latest release](https://github.com/edwardzerov2/monoyou-cursors/releases/latest). Each archive includes both Helius and Luna.

Extract the two theme directories into your user icon directory:

```bash
mkdir -p "${XDG_DATA_HOME:-$HOME/.local/share}/icons"
tar -xzf monoyou-cursors-cobalt.tar.gz -C "${XDG_DATA_HOME:-$HOME/.local/share}/icons"
```

Select your preferred cursor theme in your desktop settings. To verify the archive, download `SHA256SUMS` alongside it and run `sha256sum --ignore-missing -c SHA256SUMS`.

Manual extraction and managed installation are separate. Do not extract over a theme installed by either managed installer; remove manually installed directories before switching to managed installation.

### From source

Requires Git and Python 3.

```bash
git clone https://github.com/edwardzerov2/monoyou-cursors.git
cd monoyou-cursors
bash setup.sh -c cobalt
```

Omit the color filter to install all families. Use `-t helius` or `-t luna` to install a single mode.

```bash
bash setup.sh uninstall -c cobalt
```

## Build

```bash
python3 build.py --package dist
```

Add `-c cobalt` to build a single color pair. Use `--directory dist` instead to generate unpacked themes.

## Credits & License

Based on [Simp1e Adw Dark](https://gitlab.com/cursors/simp1e). Licensed under the [GNU GPL v3](src/COPYING).
