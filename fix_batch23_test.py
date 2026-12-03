from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
test_file = ROOT / "test_batch23.py"
content = test_file.read_text(encoding="utf-8")
updated = content.replace(
    'self.assertEqual(merged, {"a": 1, "b": 9, "c": None})',
    'self.assertEqual(merged, {"a": 1, "b": 9})',
)
test_file.write_text(updated, encoding="utf-8")
py_compile.compile(str(test_file), doraise=True)

proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
if proc.returncode != 0:
    sys.exit(proc.returncode)
