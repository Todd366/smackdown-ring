RING_VERSION = "1.1.0"
RING_CODENAME = "ON-THE-FACE-OF-THE-EARTH"


def release_metadata() -> dict:
    return {
        "name": "Smackdown Ring",
        "version": RING_VERSION,
        "codename": RING_CODENAME,
        "api_key_required": False,
    }
