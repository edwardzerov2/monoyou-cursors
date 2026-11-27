# MonoYou Cursors

Minimal Xcursor themes available in three tonal variants: **Cold**, **Neutral** and **Warm**.

## Editions

- **Original** — Monochromatic badges.
- **Semantic** — Subtle, color-coded badges.

Both editions are available in all three tonal variants.

## Installation

### Automatic

Run the interactive installer:

```sh
curl -fsSL https://raw.githubusercontent.com/edwardzerov2/monoyou-cursors/main/install.sh | bash
```

### Manual

Clone the repository:

```sh
git clone https://github.com/edwardzerov2/monoyou-cursors.git
cd monoyou-cursors
```

Install your preferred theme:

```sh
icon_dir="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
mkdir -p "$icon_dir"
cp -a cursor-themes/MonoYou-Cursors-Cold "$icon_dir/"
```

Replace `Cold` with `Neutral` or `Warm` for other variants. Append `-Semantic` for the Semantic edition.

Select the installed theme in your desktop's cursor settings.

## Credits & License

Based on [Simp1e Adw Dark](https://gitlab.com/cursors/simp1e).

Licensed under the [GNU GPL v3](cursor-themes/COPYING).
