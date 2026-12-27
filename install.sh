#!/usr/bin/env bash
# Keep the entry point last so a truncated piped script cannot start an install.
set -euo pipefail

main() {
    python3 - "$@" <<'PYTHON'
import argparse
import configparser
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory, mkdtemp

PROJECT = "cursors"
LABEL = "Cursors"
MODES = ("helius", "luna")
FAMILIES = ("amber", "amethyst", "cobalt", "copper", "crimson", "lagoon", "pine", "rose", "slate")
MARKER = ".monoyou-" + PROJECT
RELEASES_URL = f"https://github.com/edwardzerov2/monoyou-{PROJECT}/releases"


def name(mode, family):
    return f"MonoYou-{LABEL}-{mode.title()}-{family.title()}"


def asset(family):
    return f"monoyou-{PROJECT}-{family}.tar.gz"


def resolve_release():
    result = subprocess.run(["curl", "-sS", "--proto", "=https", "--retry", "2",
                             "--connect-timeout", "10", "--max-time", "120",
                             "-o", "/dev/null", "-w", "%{http_code} %{redirect_url}",
                             f"{RELEASES_URL}/latest/download/SHA256SUMS"],
                            check=True, capture_output=True, text=True)
    status, _, location = result.stdout.strip().partition(" ")
    prefix = RELEASES_URL + "/download/"
    pattern = re.escape(prefix) + r"(v(\d+)\.\d+\.\d+)/SHA256SUMS"
    match = re.fullmatch(pattern, location)
    if status not in {"301","302","303","307","308"} or not match or int(match[2]) < 2:
        raise ValueError("Stable MonoYou 2.x release with SHA256SUMS unavailable")
    return prefix + match[1]


def download(base, filename, destination):
    subprocess.run(["curl", "-fsSL", "--proto", "=https", "--proto-redir", "=https",
                    "--retry", "2", "--connect-timeout", "10", "--max-time", "120",
                    f"{base}/{filename}", "-o", str(destination)], check=True)


def read_checksums(path):
    found = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64})[ \t]+\*?([A-Za-z0-9_.-]+)", line)
        if not match:
            raise ValueError("Invalid SHA256SUMS entry")
        digest, filename = match.groups()
        if filename in found:
            raise ValueError(f"Duplicate SHA256SUMS entry: {filename}")
        found[filename] = digest.lower()
    if not {asset(family) for family in FAMILIES} <= found.keys():
        raise ValueError("Incomplete release checksum manifest")
    return found


def extract_archive(archive, destination, expected_roots):
    if not hasattr(tarfile, "data_filter"):
        raise ValueError("Python 3.12+ (or Python with tarfile extraction filters) is required.")
    roots = set(expected_roots)
    with tarfile.open(archive, "r:gz") as package:
        members = {}
        for member in package.getmembers():
            path = PurePosixPath(member.name)
            if (path.is_absolute() or not path.parts or path.parts[0] not in roots
                    or ".." in path.parts or "\\" in member.name or path in members
                    or not (member.isdir() or member.isfile() or member.issym())):
                raise ValueError(f"Unsafe archive member: {member.name}")
            if member.issym():
                link = PurePosixPath(member.linkname)
                if (len(link.parts) != 1 or link.name in ("", ".", "..")
                        or link.is_absolute() or "\\" in member.linkname):
                    raise ValueError(f"Unsafe icon alias: {member.name}")
            members[path] = member
        if {path.parts[0] for path in members} != roots:
            raise ValueError("Archive does not contain the requested color pair")
        for path, member in members.items():
            for parent in path.parents:
                if parent in members and not members[parent].isdir():
                    raise ValueError(f"Archive path traverses a file or link: {path}")
            if member.issym() and path.parent / member.linkname not in members:
                raise ValueError(f"Missing icon alias target: {member.name}")
        package.extractall(destination, filter="data")
    for root in roots:
        theme = destination / root
        index = theme / "index.theme"
        if not theme.is_dir() or theme.is_symlink() or not index.is_file() or index.is_symlink():
            raise ValueError(f"Invalid theme directory: {root}")
        config = configparser.ConfigParser(interpolation=None)
        config.read(index, encoding="utf-8")
        if config["Icon Theme"]["Name"] != root:
            raise ValueError(f"Invalid theme name: {root}")
        if PROJECT == "cursors":
            representative = theme / "cursors" / "left_ptr"
            if not representative.is_file() or representative.read_bytes()[:4] != b"Xcur":
                raise ValueError(f"Invalid cursor payload: {root}")
        else:
            representative = theme / "64x64" / "places" / "folder.svg"
            if not representative.is_file():
                raise ValueError(f"Missing folder icon: {root}")
        for item in theme.rglob("*"):
            if item.is_symlink() and not item.resolve(strict=True).is_relative_to(theme.resolve()):
                raise ValueError(f"Unsafe icon alias: {item}")


def icon_directory():
    candidate = Path(os.environ.get("XDG_DATA_HOME", ""))
    return (candidate if candidate.is_absolute() else Path.home()/".local/share")/"icons"


def validate_destinations(target, names):
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError(f"Invalid icon directory: {target}")
    for theme in names:
        path = target / theme
        marker = path / MARKER
        if path.is_symlink() or (path.exists() and
                (not path.is_dir() or not marker.is_file() or marker.is_symlink())):
            raise ValueError(f"Refusing to replace unmanaged path: {path}. Move a manually installed theme aside first.")


def apply(target, selected, stage=None):
    validate_destinations(target, selected)
    remove = stage is None
    if remove and not target.exists():
        return
    target.mkdir(parents=True, exist_ok=True)
    # Stage every component on the destination filesystem before changing
    # any installed directory. A failed install restores previous themes.
    work = Path(mkdtemp(prefix=".monoyou-"+PROJECT+"-", dir=target))
    pending = []
    applied = []
    preserve_work = False
    try:
        for theme in selected:
            candidate = work / theme
            dest = target / theme
            backup = work / (theme + ".previous")
            if not remove:
                shutil.copytree(stage/theme, candidate, symlinks=True)
                (candidate/MARKER).touch()
            pending.append((dest, candidate, backup))
        for dest, candidate, backup in pending:
            if dest.exists():
                dest.rename(backup)
            applied.append((dest, candidate, backup))
            if not remove:
                candidate.rename(dest)
    except BaseException:
        try:
            for dest, candidate, backup in reversed(applied):
                if dest.exists():
                    dest.rename(candidate)
                if backup.exists():
                    backup.rename(dest)
        except BaseException:
            preserve_work = True
            print(f"Rollback incomplete; backups preserved at {work}", file=sys.stderr)
            raise
        raise
    finally:
        if not preserve_work:
            shutil.rmtree(work)
    print(target)


def run():
    parser = argparse.ArgumentParser(prog="install.sh", description=f"Install MonoYou {LABEL} from the latest verified paired release.")
    parser.add_argument("action", choices=("install", "uninstall"), nargs="?", default="install")
    parser.add_argument("-t", "--theme", choices=(*MODES, "all"), default="all", type=str.lower)
    parser.add_argument("-c", "--color", choices=(*FAMILIES, "all"), default="all", type=str.lower)
    args = parser.parse_args()
    modes = MODES if args.theme == "all" else (args.theme,)
    families = FAMILIES if args.color == "all" else (args.color,)
    selected = [name(mode, family) for family in families for mode in modes]
    target = icon_directory()
    validate_destinations(target, selected)
    if args.action == "uninstall":
        apply(target, selected)
        return

    with TemporaryDirectory(prefix=f"monoyou-{PROJECT}-") as temp:
        work = Path(temp)
        manifest = work/"SHA256SUMS"
        base = resolve_release()
        download(base, "SHA256SUMS", manifest)
        checksums = read_checksums(manifest)
        # A stable release's manifest and assets must agree; a release change
        # during installation cannot cause a partial or mixed installation.
        stage = work/"themes"
        stage.mkdir()
        for family in families:
            filename = asset(family)
            package = work/filename
            download(base, filename, package)
            if hashlib.sha256(package.read_bytes()).hexdigest() != checksums[filename]:
                raise ValueError(f"Release asset checksum mismatch: {filename}")
            unpacked = work/family
            unpacked.mkdir()
            extract_archive(package, unpacked, [name(mode, family) for mode in MODES])
            for mode in modes:
                theme = name(mode,family)
                (unpacked/theme).rename(stage/theme)
        apply(target, selected, stage)
    print(f"Installed {len(selected)} MonoYou {LABEL} themes. Select them in System Settings.")


try:
    run()
except (OSError, ValueError, KeyError, configparser.Error, subprocess.CalledProcessError, tarfile.TarError) as exc:
    raise SystemExit(f"Error: {exc}")
PYTHON
}

main "$@"
