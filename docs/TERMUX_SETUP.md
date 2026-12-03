# Running Smackdown Ring in Termux

1. Enter the project directory and activate the virtual environment (`source .venv/bin/activate`).
2. Run `bash ops/verify_ring.sh` to verify compilation and all unit tests.
3. Start the hub with `bash ops/start_ring.sh` and interact via `relay_cli.py` or HTTP endpoints.
