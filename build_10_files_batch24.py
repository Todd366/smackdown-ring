from pathlib import Path
import py_compile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

FILES = {
    "ring_core/memory_recent_checkpoints.py": (
        "def recent_checkpoints(memories: list[dict], room_id: str | None = None, limit: int = 10) -> list[dict]:\n"
        "    safe_limit = max(1, int(limit))\n"
        "    matched = [\n"
        "        dict(m) for m in memories\n"
        "        if m.get(\"kind\") == \"checkpoint\"\n"
        "        and not m.get(\"superseded_by_id\")\n"
        "        and (room_id is None or m.get(\"room_id\") == room_id)\n"
        "    ]\n"
        "    return matched[-safe_limit:]\n"
    ),
    "ring_core/relay_retry_queue.py": (
        "def queue_failed_targets(targets: list[str], delivered_targets: set[str]) -> list[str]:\n"
        "    done = {str(x).strip() for x in delivered_targets if str(x).strip()}\n"
        "    queued: list[str] = []\n"
        "    for raw in targets:\n"
        "        if not isinstance(raw, str):\n"
        "            continue\n"
        "        pid = raw.strip()\n"
        "        if pid and pid not in done and pid not in queued:\n"
        "            queued.append(pid)\n"
        "    return queued\n"
    ),
    "ring_core/state_version_check.py": (
        "def inspect_state_version(state: dict) -> dict:\n"
        "    ver = state.get(\"version\")\n"
        "    has_ver = ver is not None\n"
        "    return {\n"
        "        \"has_version\": has_ver,\n"
        "        \"version\": ver,\n"
        "        \"keys_count\": len(state) if isinstance(state, dict) else 0,\n"
        "    }\n"
    ),
    "ring_core/room_message_counts.py": (
        "from collections import Counter\n\n\n"
        "def message_counts_by_room(messages: list[dict]) -> dict[str, int]:\n"
        "    counts: Counter[str] = Counter()\n"
        "    for msg in messages:\n"
        "        room = str(msg.get(\"room_id\") or \"main-ring\").strip() or \"main-ring\"\n"
        "        counts[room] += 1\n"
        "    return dict(sorted(counts.items()))\n"
    ),
    "ring_core/string_list_clean.py": (
        "def clean_string_list(values: list[object] | None) -> list[str]:\n"
        "    if not values:\n"
        "        return []\n"
        "    out: list[str] = []\n"
        "    for item in values:\n"
        "        if item is None:\n"
        "            continue\n"
        "        text = str(item).strip()\n"
        "        if text and text not in out:\n"
        "            out.append(text)\n"
        "    return out\n"
    ),
    "ops/checkpoints_recent.py": (
        "import argparse\n"
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.memory_recent_checkpoints import recent_checkpoints\n\n\n"
        "def main() -> None:\n"
        "    parser = argparse.ArgumentParser(description=\"Show recent active checkpoint memories\")\n"
        "    parser.add_argument(\"--room\", default=None)\n"
        "    parser.add_argument(\"--limit\", type=int, default=10)\n"
        "    args = parser.parse_args()\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    memories = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        memories = data.get(\"memories\") or []\n"
        "    print(json.dumps(recent_checkpoints(memories, room_id=args.room, limit=args.limit), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/room_msg_counts.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.room_message_counts import message_counts_by_room\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    messages = []\n"
        "    if state_file.exists():\n"
        "        data = json.loads(state_file.read_text(encoding=\"utf-8\"))\n"
        "        messages = data.get(\"messages\") or []\n"
        "    print(json.dumps(message_counts_by_room(messages), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "ops/state_version.py": (
        "import json\n"
        "from pathlib import Path\n\n\n"
        "from ring_core.state_version_check import inspect_state_version\n\n\n"
        "def main() -> None:\n"
        "    root = Path(__file__).resolve().parent.parent\n"
        "    state_file = root / \"ring_state.json\"\n"
        "    data = json.loads(state_file.read_text(encoding=\"utf-8\")) if state_file.exists() else {}\n"
        "    print(json.dumps(inspect_state_version(data), indent=2))\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    main()\n"
    ),
    "docs/CLI_REFERENCE.md": (
        "# Smackdown Ring CLI & Ops Reference\n\n"
        "- Run `python relay_cli.py --help` for interactive and scripted relay commands.\n"
        "- Run scripts in `ops/` for state counts, room summaries, memory recall, journal checks, and backup hygiene.\n"
        "- Run `python -m unittest discover -v` to execute the test suite.\n"
    ),
    "test_batch24.py": (
        "import unittest\n\n\n"
        "from ring_core.memory_recent_checkpoints import recent_checkpoints\n"
        "from ring_core.relay_retry_queue import queue_failed_targets\n"
        "from ring_core.room_message_counts import message_counts_by_room\n"
        "from ring_core.state_version_check import inspect_state_version\n"
        "from ring_core.string_list_clean import clean_string_list\n\n\n"
        "class TestSmackdownBatch24(unittest.TestCase):\n"
        "    def test_checkpoints_retry_queue_state_ver_room_counts_and_clean_list(self) -> None:\n"
        "        mems = [{\"memory_id\": \"m1\", \"kind\": \"checkpoint\", \"room_id\": \"main-ring\", \"summary\": \"CP1\"}]\n"
        "        cps = recent_checkpoints(mems, room_id=\"main-ring\", limit=5)\n"
        "        self.assertEqual(len(cps), 1)\n\n"
        "        retry = queue_failed_targets([\"A\", \"B\", \"C\"], {\"A\"})\n"
        "        self.assertEqual(retry, [\"B\", \"C\"])\n\n"
        "        ver = inspect_state_version({\"version\": 1, \"memories\": mems})\n"
        "        self.assertTrue(ver[\"has_version\"])\n\n"
        "        rc = message_counts_by_room([{\"room_id\": \"main-ring\"}, {\"room_id\": \"main-ring\"}])\n"
        "        self.assertEqual(rc[\"main-ring\"], 2)\n\n"
        "        cleaned = clean_string_list([\" x \", \"\", None, \"x\", \"y\"])\n"
        "        self.assertEqual(cleaned, [\"x\", \"y\"])\n\n\n"
        "if __name__ == \"__main__\":\n"
        "    unittest.main()\n"
    ),
}


def main() -> None:
    created = []
    for rel, content in FILES.items():
        target = ROOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(rel)

    for rel in created:
        if rel.endswith(".py"):
            py_compile.compile(str(ROOT / rel), doraise=True)

    print(f"WROTE & COMPILED {len(created)} FILES (BATCH 24):")
    for item in created:
        print(f"  - {item}")

    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=ROOT)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
