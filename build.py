#!/usr/bin/env python3
"""Build MonoYou Xcursor themes from the shared monochromatic cursor source."""
import argparse
from array import array
from bisect import bisect_right
from functools import lru_cache
import gzip
import json
import os
from pathlib import Path
import re
import shutil
import struct
import sys
import tarfile
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "src" / "cursors"
MODES = ("helius", "luna")
COLORS = ("amber", "amethyst", "cobalt", "copper", "crimson", "lagoon", "pine", "rose", "slate")
MARKER = ".monoyou-cursors"


def rgb(hex_color):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", hex_color):
        raise ValueError(f"Invalid palette color: {hex_color}")
    return tuple(int(hex_color[i:i+2], 16) for i in (1, 3, 5))


def frame_regions(data):
    """Yield pixel ranges; keep Xcursor TOC, dimensions, hotspots and delays unchanged."""
    if len(data) < 16 or data[:4] != b"Xcur":
        raise ValueError("Invalid Xcursor header")
    header, _, count = struct.unpack_from("<III", data, 4)
    if header < 16 or header + count * 12 > len(data):
        raise ValueError("Invalid Xcursor table")
    for i in range(count):
        kind, nominal, pos = struct.unpack_from("<III", data, header + i * 12)
        if kind != 0xfffd0002:
            continue
        if pos + 36 > len(data):
            raise ValueError("Invalid Xcursor frame")
        size, actual_kind, actual_nominal, _, w, h, x, y, _ = struct.unpack_from("<9I", data, pos)
        start = pos + size
        end = start + w * h * 4
        if size < 36 or actual_kind != kind or actual_nominal != nominal or not (0 < w and 0 < h and x < w and y < h and end <= len(data)):
            raise ValueError("Invalid Xcursor image metadata")
        yield start, end


def recolorer(colors):
    # These exact opaque values identify body, outline and badge in the
    # original monochromatic cursor. Interpolate antialiased pixels while
    # retaining the original alpha and black shadow.
    thresholds = (0, 22, 74, 146, 255)
    shades = ((0, 0, 0), *(rgb(colors[k]) for k in ("base","overlay2","subtext","text")))

    @lru_cache(maxsize=65536)
    def transform(pixel):
        alpha = pixel >> 24
        if alpha == 0:
            return 0
        gray = (pixel & 255) * 255 / alpha
        k = max(0, min(len(thresholds)-2, bisect_right(thresholds, gray)-1))
        frac = (gray-thresholds[k])/(thresholds[k+1]-thresholds[k])
        channels = [round(max(0,min(255, round(a+(b-a)*frac)))*alpha/255)
                    for a,b in zip(shades[k], shades[k+1])]
        return alpha << 24 | channels[0] << 16 | channels[1] << 8 | channels[2]
    return transform


def recolor(data, transform):
    dest = bytearray(data)
    for start, end in frame_regions(data):
        pixels = array("I")
        pixels.frombytes(data[start:end])
        if sys.byteorder != "little":
            pixels.byteswap()
        changed = array("I", map(transform, pixels))
        if sys.byteorder != "little":
            changed.byteswap()
        dest[start:end] = changed.tobytes()
    return dest


def name(mode, color):
    return f"MonoYou-Cursors-{mode.title()}-{color.title()}"


def build_variant(output, mode, color):
    colors = json.loads((ROOT/"palettes"/mode/f"{color}.json").read_text())
    transform = recolorer(colors)
    theme = output/mode/name(mode,color)
    cursors = theme/"cursors"
    cursors.mkdir(parents=True)
    for source in sorted(SOURCE.iterdir()):
        dest = cursors/source.name
        if source.is_symlink():
            target = os.readlink(source)
            if Path(target).name != target or not (SOURCE/target).exists():
                raise ValueError(f"Unsafe or broken cursor alias: {source}")
            dest.symlink_to(target)
        elif source.is_file():
            dest.write_bytes(recolor(source.read_bytes(), transform))
        else:
            raise ValueError(f"Unexpected cursor source: {source}")
    (theme/"index.theme").write_text(f"[Icon Theme]\nName={theme.name}\nComment=MonoYou {mode.title()} {color.title()} cursor theme\n")
    shutil.copyfile(ROOT/"src"/"COPYING", theme/"COPYING")
    return theme


def archive_family(output, stage, color):
    with output.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w") as tar:
                for mode in MODES:
                    root=stage/mode/name(mode,color)
                    for path in [root, *sorted(root.rglob("*"))]:
                        info=tar.gettarinfo(str(path),str(Path(root.name)/path.relative_to(root)))
                        info.uid=info.gid=info.mtime=0
                        info.uname=info.gname=""
                        info.mode=0o755 if path.is_dir() else 0o777 if path.is_symlink() else 0o644
                        if path.is_file() and not path.is_symlink():
                            with path.open("rb") as f:
                                tar.addfile(info,f)
                        else:
                            tar.addfile(info)


def icon_dir():
    data = Path(os.environ.get("XDG_DATA_HOME", ""))
    return (data if data.is_absolute() else Path.home()/".local/share")/"icons"


def install(stage, selected, remove=False):
    target = icon_dir()
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError(f"Invalid icon directory: {target}")
    if not target.exists() and remove:
        return
    target.mkdir(parents=True,exist_ok=True)
    for mode,color in selected:
        dest = target/name(mode,color)
        if dest.is_symlink() or (dest.exists() and (not dest.is_dir() or not (dest/MARKER).is_file() or (dest/MARKER).is_symlink())):
            raise ValueError(f"Refusing to replace unmanaged path: {dest}")
    with TemporaryDirectory(prefix=".monoyou-cursors-",dir=target) as temp:
        work = Path(temp)
        replacements = []
        for mode,color in selected:
            dest = target/name(mode,color)
            new = work/dest.name
            if not remove:
                shutil.copytree(stage/mode/dest.name,new,symlinks=True)
                (new/MARKER).touch()
            replacements.append((dest,new,work/(dest.name+".backup")))
        applied=[]
        try:
            for dest,new,backup in replacements:
                if dest.exists():
                    dest.rename(backup)
                applied.append((dest,new,backup))
                if not remove:
                    new.rename(dest)
        except BaseException:
            for dest,new,backup in reversed(applied):
                if dest.exists():
                    dest.rename(new)
                if backup.exists():
                    backup.rename(dest)
            raise
    print(target)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("-t","--theme",type=str.lower,choices=(*MODES,"all"),default="all")
    p.add_argument("-c","--color",type=str.lower,choices=(*COLORS,"all"),default="all")
    actions=p.add_mutually_exclusive_group(required=True)
    actions.add_argument("--directory",type=Path,metavar="DIR")
    actions.add_argument("--package",type=Path,metavar="DIR")
    actions.add_argument("--install",action="store_true")
    actions.add_argument("--uninstall",action="store_true")
    a=p.parse_args()
    modes=MODES if a.theme=="all" else (a.theme,)
    colors=COLORS if a.color=="all" else (a.color,)
    selected=[(mode,color) for mode in modes for color in colors]
    if a.uninstall:
        install(None,selected,True)
        return
    if a.package and a.theme!="all":
        p.error("--package requires both Helius and Luna")
    dest=(a.directory or a.package)
    if dest:
        dest=dest.absolute()
        dest.parent.mkdir(parents=True,exist_ok=True)
        if a.directory and (dest.exists() or dest.is_symlink()):
            p.error(f"Output already exists: {dest}")
    with TemporaryDirectory(prefix=".monoyou-build-",dir=dest.parent if dest else None) as temp:
        work=Path(temp)
        stage=work/"themes"
        for mode,color in selected:
            build_variant(stage,mode,color)
        if a.install:
            install(stage,selected)
        elif a.directory:
            stage.rename(dest)
            print(dest)
        else:
            dest.mkdir(parents=True,exist_ok=True)
            for color in colors:
                archive_family(work/f"monoyou-cursors-{color}.tar.gz",stage,color)
            for archive in sorted(work.glob("*.tar.gz")):
                archive.replace(dest/archive.name)
            print(dest)


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,KeyError) as exc:
        raise SystemExit(f"Error: {exc}")
