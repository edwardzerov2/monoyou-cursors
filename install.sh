#!/usr/bin/env bash
set -euo pipefail

main() {
    if [[ ${1:-} == --help || ${1:-} == -h ]]; then
        printf '%s\n' 'Usage: install.sh [-t|--theme helius|luna|all] [-c|--color COLOR|all]' 'Download and build MonoYou Cursors from source. Requires Git and Python 3.'
        return
    fi
    work=$(mktemp -d)
    trap 'rm -rf -- "$work"' EXIT
    git clone --quiet --depth 1 --branch main https://github.com/edwardzerov2/monoyou-cursors.git "$work/source"
    bash "$work/source/setup.sh" "$@"
}
main "$@"
