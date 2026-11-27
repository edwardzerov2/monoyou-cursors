#!/bin/sh
set -eu

usage() {
    printf 'Usage: %s install|uninstall [Cold|Neutral|Warm|All] [Original|Semantic|All]\n' "$0"
    printf 'Defaults: All variants and editions.\n'
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
    install|uninstall) action=$1 ;;
    *) usage >&2; exit 2 ;;
esac

[ "$#" -le 3 ] || { usage >&2; exit 2; }

case "${2-All}" in
    Cold|Neutral|Warm) variants=$2 ;;
    All) variants='Cold Neutral Warm' ;;
    *) usage >&2; exit 2 ;;
esac

edition=${3-All}
themes=

for variant in $variants; do
    name="MonoYou-Cursors-$variant"

    case "$edition" in
        Original) themes="$themes $name" ;;
        Semantic) themes="$themes $name-Semantic" ;;
        All|Both) themes="$themes $name $name-Semantic" ;;
        *) usage >&2; exit 2 ;;
    esac
done

repo_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)

case "${XDG_DATA_HOME:-}" in
    /*) icon_dir="$XDG_DATA_HOME/icons" ;;
    *) icon_dir="$HOME/.local/share/icons" ;;
esac

for theme in $themes; do
    source_dir="$repo_dir/cursor-themes/$theme"
    target="$icon_dir/$theme"

    if [ "$action" = install ] && {
        [ ! -f "$source_dir/index.theme" ] ||
        [ ! -d "$source_dir/cursors" ]
    }; then
        printf 'Theme not found or incomplete: %s\n' "$theme" >&2
        exit 1
    fi

    if [ -L "$target" ] || {
        [ -e "$target" ] && {
            [ ! -d "$target" ] || {
                [ ! -f "$target/.monoyou-cursors" ] &&
                ! cmp -s "$source_dir/index.theme" "$target/index.theme"
            }
        }
    }; then
        printf 'Cannot manage existing path: %s\n' "$target" >&2
        exit 1
    fi
done

if [ "$action" = uninstall ]; then
    for theme in $themes; do
        target="$icon_dir/$theme"

        if [ -d "$target" ]; then
            rm -r -- "$target"
            printf 'Removed: %s\n' "$theme"
        fi
    done

    exit 0
fi

mkdir -p -- "$icon_dir"

staging=$(mktemp -d "$icon_dir/.monoyou-cursors.XXXXXX")
backup=
target=

cleanup() {
    if [ -n "$backup" ] &&
       [ -d "$backup" ] &&
       [ ! -e "$target" ]; then

        if ! mv -T -- "$backup" "$target"; then
            printf 'Previous theme preserved at %s\n' "$backup" >&2
            return
        fi
    fi

    rm -rf -- "$staging"
}

trap cleanup EXIT
trap 'exit 1' HUP INT TERM

for theme in $themes; do
    cp -a -- "$repo_dir/cursor-themes/$theme" "$staging/$theme"
    touch "$staging/$theme/.monoyou-cursors"
done

for theme in $themes; do
    target="$icon_dir/$theme"
    backup="$staging/previous-$theme"

    if [ -d "$target" ]; then
        mv -T -- "$target" "$backup"
    fi

    mv -T -- "$staging/$theme" "$target"
    backup=

    printf 'Installed: %s\n' "$theme"
done

printf '\nSelect your theme in your desktop cursor settings.\n'
