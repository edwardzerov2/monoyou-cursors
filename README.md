# MonoYou Cursors

Xcursor themes in Cold, Neutral and Warm. Each variant comes with monochromatic
badges by default and a **[Semantic]** edition with colored drag-and-drop badges.

![MonoYou Cursors in Cold, Neutral and Warm](preview.svg)

## Installation

```sh
icon_dir="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
mkdir -p "$icon_dir"
cp -a cursor-themes/MonoYou-Cursors-Cold "$icon_dir/"
```

Replace `Cold` with `Neutral` or `Warm` to install another variant.
Append `-Semantic` to install the edition with colored badges. For example,
use `cursor-themes/MonoYou-Cursors-Cold-Semantic` for Cold [Semantic].

Select the theme in your desktop's cursor settings.

## Credits

Based on [Simp1e Adw Dark](https://gitlab.com/cursors/simp1e) and distributed
under the [GNU General Public License version 3](cursor-themes/COPYING).
