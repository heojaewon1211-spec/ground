"""python packaging/build.py NAME: builds dist/NAME with PyInstaller (pip install pyinstaller)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Loaded only when needed, so PyInstaller cannot see them.
LATE = "json hashlib fnmatch shlex re glob subprocess difflib datetime locale math statistics random decimal fractions calendar textwrap unicodedata urllib.parse base64 csv html".split()
sys.exit(subprocess.call([sys.executable, "-m", "PyInstaller", "--onefile", "--console", "--noconfirm", "--name", sys.argv[1],
                          "--paths", ROOT, "--add-data", os.path.join(ROOT, "groundlang", "GUIDE.md") + os.pathsep + "groundlang",
                          *[x for m in LATE for x in ("--hidden-import", m)], os.path.join(ROOT, "packaging", "ground.py")], cwd=ROOT))
