#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
action=--install
case ${1:-} in
    install) shift ;;
    uninstall) action=--uninstall; shift ;;
esac
exec python3 "$root/build.py" "$action" "$@"
