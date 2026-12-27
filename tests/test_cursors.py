from array import array
import ctypes
import ctypes.util
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest

import build

class CursorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root=Path(cls.temp.name)
        cls.output=cls.root/"generated"
        for mode in build.MODES:
            for color in build.COLORS:
                build.build_variant(cls.output,mode,color)

    def test_all_names_metadata_alpha_and_aliases(self):
        sources=sorted(build.SOURCE.iterdir())
        for mode in build.MODES:
            for color in build.COLORS:
                theme=self.output/mode/build.name(mode,color)
                palette=json.loads((build.ROOT/"palettes"/mode/f"{color}.json").read_text())
                self.assertIn(build.name(mode,color),(theme/"index.theme").read_text())
                self.assertEqual(sorted(p.name for p in (theme/"cursors").iterdir()),[p.name for p in sources])
                transform=build.recolorer(palette)
                for source in sources:
                    target=theme/"cursors"/source.name
                    if source.is_symlink():
                        self.assertTrue(target.is_symlink())
                        self.assertEqual(os.readlink(source),os.readlink(target))
                        self.assertTrue(target.exists())
                        continue
                    a,b=source.read_bytes(),target.read_bytes()
                    self.assertEqual(len(a),len(b))
                    regions=list(build.frame_regions(a))
                    self.assertEqual(regions,list(build.frame_regions(b)))
                    offset=0
                    for start,end in regions:
                        self.assertEqual(a[offset:start],b[offset:start])
                        # The high byte is alpha in little-endian ARGB Xcursor.
                        self.assertEqual(a[start+3:end:4],b[start+3:end:4])
                        offset=end
                    self.assertEqual(a[offset:],b[offset:])
                for value,role in [(22,"base"),(74,"overlay2"),(146,"subtext")]:
                    pixel=0xff000000 | (value<<16) | (value<<8) | value
                    self.assertEqual(transform(pixel),0xff000000|int(palette[role][1:],16))

    def test_real_xcursor_loader(self):
        lib=ctypes.util.find_library("Xcursor")
        if not lib:
            self.skipTest("libXcursor not installed")
        x=ctypes.CDLL(lib)
        x.XcursorFilenameLoadAllImages.argtypes=[ctypes.c_char_p]
        x.XcursorFilenameLoadAllImages.restype=ctypes.c_void_p
        x.XcursorImagesDestroy.argtypes=[ctypes.c_void_p]
        for theme in self.output.glob("*/*"):
            for name in ("left_ptr","pointer","text","copy","not-allowed","wait","progress"):
                result=x.XcursorFilenameLoadAllImages(os.fsencode(theme/"cursors"/name))
                self.assertTrue(result,f"Cannot load {theme.name}/{name}")
                x.XcursorImagesDestroy(result)

    def test_archive_and_reproducibility(self):
        for color in build.COLORS:
            a=self.root/f"{color}.tar.gz"
            b=self.root/f"{color}-2.tar.gz"
            build.archive_family(a,self.output,color)
            build.archive_family(b,self.output,color)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with tarfile.open(a) as tar:
                self.assertEqual({m.name.split("/")[0] for m in tar.getmembers()},
                                 {build.name(mode,color) for mode in build.MODES})
                for m in tar.getmembers():
                    if m.issym():
                        self.assertEqual(Path(m.linkname).name,m.linkname)

    def test_isolated_setup_and_uninstall(self):
        env={**os.environ,"XDG_DATA_HOME":str(self.root/"xdg")}
        subprocess.run(["bash",str(build.ROOT/"setup.sh"),"-t","luna","-c","cobalt"],env=env,check=True)
        target=self.root/"xdg/icons"/build.name("luna","cobalt")
        self.assertTrue((target/"cursors/left_ptr").exists())
        self.assertTrue((target/build.MARKER).is_file())
        subprocess.run(["bash",str(build.ROOT/"setup.sh"),"uninstall","-t","luna","-c","cobalt"],env=env,check=True)
        self.assertFalse(target.exists())

if __name__ == "__main__":
    unittest.main()
