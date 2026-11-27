# MonoYou Cursors

Minimal Xcursor themes available in three tonal variants: **Cold**, **Neutral** and **Warm**.

## Preview

### Cold

| Edition | Default | Link | Text | Progress | Copy | Help | Unavailable |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Original | ![Default](assets/cursors/cold-original-default.svg) | ![Link](assets/cursors/cold-original-pointer.svg) | ![Text](assets/cursors/cold-original-text.svg) | ![Progress](assets/cursors/cold-original-progress.svg) | ![Copy](assets/cursors/cold-original-copy.svg) | ![Help](assets/cursors/cold-original-help.svg) | ![Unavailable](assets/cursors/cold-original-not-allowed.svg) |
| Semantic | ![Default](assets/cursors/cold-original-default.svg) | ![Link](assets/cursors/cold-original-pointer.svg) | ![Text](assets/cursors/cold-original-text.svg) | ![Progress](assets/cursors/cold-original-progress.svg) | ![Copy](assets/cursors/cold-semantic-copy.svg) | ![Help](assets/cursors/cold-original-help.svg) | ![Unavailable](assets/cursors/cold-semantic-not-allowed.svg) |

### Neutral

| Edition | Default | Link | Text | Progress | Copy | Help | Unavailable |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Original | ![Default](assets/cursors/neutral-original-default.svg) | ![Link](assets/cursors/neutral-original-pointer.svg) | ![Text](assets/cursors/neutral-original-text.svg) | ![Progress](assets/cursors/neutral-original-progress.svg) | ![Copy](assets/cursors/neutral-original-copy.svg) | ![Help](assets/cursors/neutral-original-help.svg) | ![Unavailable](assets/cursors/neutral-original-not-allowed.svg) |
| Semantic | ![Default](assets/cursors/neutral-original-default.svg) | ![Link](assets/cursors/neutral-original-pointer.svg) | ![Text](assets/cursors/neutral-original-text.svg) | ![Progress](assets/cursors/neutral-original-progress.svg) | ![Copy](assets/cursors/neutral-semantic-copy.svg) | ![Help](assets/cursors/neutral-original-help.svg) | ![Unavailable](assets/cursors/neutral-semantic-not-allowed.svg) |

### Warm

| Edition | Default | Link | Text | Progress | Copy | Help | Unavailable |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Original | ![Default](assets/cursors/warm-original-default.svg) | ![Link](assets/cursors/warm-original-pointer.svg) | ![Text](assets/cursors/warm-original-text.svg) | ![Progress](assets/cursors/warm-original-progress.svg) | ![Copy](assets/cursors/warm-original-copy.svg) | ![Help](assets/cursors/warm-original-help.svg) | ![Unavailable](assets/cursors/warm-original-not-allowed.svg) |
| Semantic | ![Default](assets/cursors/warm-original-default.svg) | ![Link](assets/cursors/warm-original-pointer.svg) | ![Text](assets/cursors/warm-original-text.svg) | ![Progress](assets/cursors/warm-original-progress.svg) | ![Copy](assets/cursors/warm-semantic-copy.svg) | ![Help](assets/cursors/warm-original-help.svg) | ![Unavailable](assets/cursors/warm-semantic-not-allowed.svg) |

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

Install or update all themes:

```sh
bash setup.sh install
```

Uninstall all themes:

```sh
bash setup.sh uninstall
```

To manage specific themes, use:

```sh
bash setup.sh [action] [variant] [edition]
```

| Argument | Available values | Default |
|---|---|---|
| `action` | `install`, `uninstall` | — |
| `variant` | `Cold`, `Neutral`, `Warm`, `All` | `All` |
| `edition` | `Original`, `Semantic`, `All` | `All` |

Themes are installed in `${XDG_DATA_HOME:-$HOME/.local/share}/icons`.

Select your preferred cursor theme in your desktop environment settings.

## Credits & License

Based on [Simp1e Adw Dark](https://gitlab.com/cursors/simp1e).

Licensed under the [GNU GPL v3](cursor-themes/COPYING).
