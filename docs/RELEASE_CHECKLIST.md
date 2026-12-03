# Smackdown Ring Release Checklist

- Compile all Python modules cleanly with `py_compile`.
- Run the full test suite via `python -m unittest discover -v` with zero failures.
- Verify `ring_state.json`, `ring_journal.jsonl`, and `backups/` integrity before live relay sessions.
