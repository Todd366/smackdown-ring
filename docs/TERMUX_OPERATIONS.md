# Smackdown Ring on Termux

- Keep the repository and virtual environment inside `~/smackdown-ring`.
- Use atomic writes and append-only JSONL journaling so unexpected shell interruptions never lose state.
- Run `bash ops/verify_ring.sh` regularly after applying batches or edits.
