#!/usr/bin/env bash
set -euo pipefail

repo='edwardzerov2/monoyou-cursors'
icon_dir="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
variants=(Cold Neutral Warm)
themes=()

for cmd in curl tar mktemp cp mkdir; do
    command -v "$cmd" >/dev/null || { printf 'Missing dependency: %s\n' "$cmd" >&2; exit 1; }
done

# Read from the terminal, even when the script is piped into Bash.
if ! exec 3</dev/tty; then
    printf 'An interactive terminal is required.\n' >&2
    exit 1
fi
printf '\nMonoYou Cursors Installer\n\n'
printf '  1. Cold\n  2. Neutral\n  3. Warm\n  4. All themes\n\n'
read -r -p 'Select a variant: ' variant <&3
case "$variant" in
    1|2|3)
        name="MonoYou-Cursors-${variants[variant-1]}"
        printf '\n  1. Original\n  2. Semantic\n  3. Both editions\n\n'
        read -r -p 'Select an edition: ' edition <&3
        case "$edition" in
            1) themes+=("$name") ;;
            2) themes+=("$name-Semantic") ;;
            3) themes+=("$name" "$name-Semantic") ;;
            *) printf 'Invalid edition.\n' >&2; exit 1 ;;
        esac ;;
    4)
        for name in "${variants[@]}"; do
            themes+=("MonoYou-Cursors-$name" "MonoYou-Cursors-$name-Semantic")
        done ;;
    *) printf 'Invalid variant.\n' >&2; exit 1 ;;
esac

workdir=$(mktemp -d)
trap 'rm -rf -- "$workdir"' EXIT
printf '\nDownloading MonoYou Cursors...\n'
curl -fSL --retry 2 "https://github.com/$repo/archive/refs/heads/main.tar.gz" -o "$workdir/source.tar.gz"
tar -xzf "$workdir/source.tar.gz" -C "$workdir"
source_dir="$workdir/monoyou-cursors-main/cursor-themes"

for theme in "${themes[@]}"; do
    if [[ ! -d "$source_dir/$theme/cursors" ]]; then
        printf 'Theme not found or incomplete: %s\n' "$theme" >&2
        exit 1
    fi
done
mkdir -p "$icon_dir"
for theme in "${themes[@]}"; do
    cp -a -- "$source_dir/$theme" "$icon_dir/"
    printf 'Installed: %s\n' "$theme"
done
printf '\nInstallation complete.\nSelect your theme in your desktop cursor settings.\n'
