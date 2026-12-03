from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
target = ROOT / "ring_core/memory_recent_by_author.py"
content = target.read_text(encoding="utf-8")

alias_block = (
    "\n\ndef memories_by_author(\n"
    "    memories: list[dict],\n"
    "    author_id: str,\n"
    "    room_id: str | None = None,\n"
    "    limit: int = 10,\n"
    ") -> list[dict]:\n"
    "    return recent_memories_by_author(memories, author_id, room_id=room_id, limit=limit)\n"
)

if "def memories_by_author(" not in content:
    target.write_text(content + alias_block, encoding="utf-8")

py_compile.compile(str(target), doraise=True)
proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
if proc.returncode != 0:
    sys.exit(proc.returncode)
