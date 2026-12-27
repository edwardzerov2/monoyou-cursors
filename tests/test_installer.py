import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "cursors"
LABEL = "Cursors"
FAMILIES = ("amber","amethyst","cobalt","copper","crimson","lagoon","pine","rose","slate")
MARKER = ".monoyou-" + PROJECT

class ReleaseInstaller(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.packages = cls.root/"packages"
        subprocess.run([sys.executable,str(ROOT/"build.py"),"--package",str(cls.packages)],check=True,capture_output=True)
        cls.manifest = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(cls.packages.glob("*.tar.gz")))
        cls.bin=cls.root/"bin"
        cls.bin.mkdir()
        curl=cls.bin/"curl"
        curl.write_text("""#!/usr/bin/env python3
import os,sys,shutil
from pathlib import Path
args=sys.argv[1:]
url=next(x for x in args if x.startswith('https://'))
with open(os.environ['REQUESTS'],'a') as f:f.write(url+'\\n')
target=args[args.index('-o')+1]
if '/releases/latest/download/SHA256SUMS' in url:
    print(os.environ.get('REDIRECT','302 '+url.replace('/latest/download/','/download/v2.0.0/')),end='')
elif '/releases/download/v2.0.0/' in url:
    name=url.rsplit('/',1)[-1]
    if name=='SHA256SUMS':
        source=Path(os.environ['MANIFEST'])
    elif name==os.environ.get('OVERRIDE_NAME'):
        source=Path(os.environ['OVERRIDE_PATH'])
    else:
        source=Path(os.environ['PACKAGES'])/name
    shutil.copyfile(source,target)
else:
    raise SystemExit('Unexpected URL: '+url)
""")
        curl.chmod(0o755)

    def setUp(self):
        temp=tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(temp.cleanup)
        self.work=Path(temp.name)
        self.man=self.work/"SHA256SUMS"
        self.man.write_text(self.manifest)
        self.requests=self.work/"requests"
        self.data=self.work/"data"
        self.env={**os.environ,"PATH":str(self.bin)+os.pathsep+os.environ["PATH"],"PACKAGES":str(self.packages),
                  "MANIFEST":str(self.man),"REQUESTS":str(self.requests),"XDG_DATA_HOME":str(self.data)}

    def run_install(self,*args,check=True):
        return subprocess.run(["bash",str(ROOT/"install.sh"),*args],env=self.env,
                              capture_output=True,text=True,check=check)

    def test_default_all_and_managed_marker(self):
        self.run_install()
        icons=self.data/"icons"
        self.assertEqual({p.name for p in icons.iterdir()},
                         {f"MonoYou-{LABEL}-{m}-{c.title()}" for m in ("Helius","Luna") for c in FAMILIES})
        for p in icons.iterdir():
            self.assertTrue((p/MARKER).is_file())
        self.assertEqual(len(self.requests.read_text().splitlines()),11)

    def test_color_pair_and_selective_uninstall(self):
        self.run_install("-c","Cobalt")
        icons=self.data/"icons"
        self.assertEqual({p.name for p in icons.iterdir()},{f"MonoYou-{LABEL}-{m}-Cobalt" for m in ("Helius","Luna")})
        old_requests=self.requests.read_text()
        self.run_install("uninstall","-t","luna","-c","cobalt")
        self.assertEqual({p.name for p in icons.iterdir()},{f"MonoYou-{LABEL}-Helius-Cobalt"})
        self.assertEqual(self.requests.read_text(),old_requests)

    def test_selected_mode_and_reinstall(self):
        self.run_install("-t","Luna","-c","cobalt")
        icons=self.data/"icons"
        self.assertEqual({p.name for p in icons.iterdir()},{f"MonoYou-{LABEL}-Luna-Cobalt"})
        self.run_install("-t","luna","-c","cobalt")
        self.assertTrue((icons/f"MonoYou-{LABEL}-Luna-Cobalt"/MARKER).is_file())

    def test_bad_digest_prevents_all_installation(self):
        lines=self.manifest.splitlines()
        name=f"monoyou-{PROJECT}-slate.tar.gz"
        changed=[("0"*64+"  "+name) if line.endswith("  "+name) else line for line in lines]
        self.man.write_text("\n".join(changed)+"\n")
        result=self.run_install(check=False)
        self.assertNotEqual(result.returncode,0)
        self.assertIn("checksum mismatch",result.stderr)
        self.assertFalse((self.data/"icons").exists())

    def test_unmanaged_theme_is_preserved(self):
        theme=self.data/"icons"/f"MonoYou-{LABEL}-Helius-Cobalt"
        theme.mkdir(parents=True)
        sentinel=theme/"custom.txt"
        sentinel.write_text("keep")
        result=self.run_install("-c","cobalt",check=False)
        self.assertNotEqual(result.returncode,0)
        self.assertIn("unmanaged",result.stderr)
        self.assertEqual(sentinel.read_text(),"keep")
        self.assertFalse(self.requests.exists())

    def test_archive_traversal_rejected(self):
        archive=self.work/"bad.tar.gz"
        with tarfile.open(archive,"w:gz") as tar:
            member=tarfile.TarInfo("../escape")
            member.size=1
            tar.addfile(member,io.BytesIO(b"x"))
        name=f"monoyou-{PROJECT}-cobalt.tar.gz"
        self.man.write_text("\n".join(
            hashlib.sha256(archive.read_bytes()).hexdigest()+"  "+name if line.endswith("  "+name) else line
            for line in self.manifest.splitlines())+"\n")
        self.env.update(OVERRIDE_NAME=name,OVERRIDE_PATH=str(archive))
        result=self.run_install("-c","cobalt",check=False)
        self.assertNotEqual(result.returncode,0)
        self.assertIn("Unsafe archive member",result.stderr)
        self.assertFalse((self.data/"icons").exists())

    def test_untrusted_redirect_refused(self):
        self.env["REDIRECT"]="302 https://example.com/releases/download/v2.0.0/SHA256SUMS"
        result=self.run_install("-c","cobalt",check=False)
        self.assertNotEqual(result.returncode,0)
        self.assertFalse((self.data/"icons").exists())

if __name__=="__main__":
    unittest.main()
