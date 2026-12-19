import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
import zipfile

SKIP_DIRS = {".venv", "__pycache__", ".git", "exports"}


def create_bundle(base_dir: Path, out_dir: Optional[Path] = None) -> Path:
    root = base_dir.resolve()
    dest_dir = (out_dir or (root / "exports")).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bundle_path = dest_dir / f"smackdown-ring-bundle-{stamp}.zip"

    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(root)
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            zf.write(p, arcname=str(Path("smackdown-ring") / rel))
    return bundle_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Smackdown Ring bundle")
    parser.add_argument("--out-dir", default=None)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    out = Path(args.out_dir) if args.out_dir else None
    created = create_bundle(root, out)
    print(f"Bundle written: {created} ({created.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
