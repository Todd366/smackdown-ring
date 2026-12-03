import json
from pathlib import Path
import subprocess
import sys


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=root)
    print(json.dumps({"unittest_passed": proc.returncode == 0, "returncode": proc.returncode}))
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
