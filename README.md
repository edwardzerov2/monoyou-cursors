# MonoYou Cursors

Monochromatic Xcursor themes for Helius and Luna. See the [MonoYou website](https://edwardzerov2.github.io/monoyou-colors/) for palettes and the ecosystem.

## Installation

### Automatic

Requires Bash, curl and Python 3.12+.

```bash
curl -fsSL https://raw.githubusercontent.com/edwardzerov2/monoyou-cursors/main/install.sh | bash
```

Install only a color pair by replacing `bash` with `bash -s -- -c cobalt`. Add `-t helius` or `-t luna` to select one mode. The installer verifies the release checksums before installation. To remove a managed pair, run `bash install.sh uninstall -c cobalt` from a local checkout.

### Manual

#### From release

Download your preferred color pair from the [latest release](https://github.com/edwardzerov2/monoyou-cursors/releases/latest). Verify downloaded archives with `sha256sum --ignore-missing -c SHA256SUMS` (download `SHA256SUMS` alongside them).

```bash
mkdir -p "${XDG_DATA_HOME:-$HOME/.local/share}/icons"
tar -xzf monoyou-cursors-cobalt.tar.gz -C "${XDG_DATA_HOME:-$HOME/.local/share}/icons"
```

Select your preferred cursor theme in desktop settings. Manual extraction and managed installation are separate; do not extract over themes installed by the installer.

#### From source

Requires Git, Bash and Python 3.

```bash
git clone https://github.com/edwardzerov2/monoyou-cursors.git
cd monoyou-cursors
bash setup.sh -c cobalt
```

Omit `-c` to install all families. Use `-t helius` or `-t luna` to limit installation to one mode.

## Credits & License

Based on [Simp1e Adw Dark](https://gitlab.com/cursors/simp1e). Licensed under the [GNU GPL v3](src/COPYING).
