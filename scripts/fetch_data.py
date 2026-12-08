"""Download the dataset at a pinned Hub revision and verify its SHA-256 (used by the Docker build).

The mirror is byte-identical to the Kaggle file used for training (same SHA-256).
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

URL = ("https://huggingface.co/datasets/kheejay88/water_potability/resolve/"
       "5f896a0b01e0cc25789c0e38eabd7c547c1e92f3/water_potability.csv")
SHA256 = "904004bde729bfe3d2e195f46343bceead09e32a0eb95bb8184e7e20e029b2bf"
DEST = Path(__file__).resolve().parents[1] / "data" / "water_potability.csv"


def main() -> int:
    if DEST.exists() and hashlib.sha256(DEST.read_bytes()).hexdigest() == SHA256:
        print("dataset present, hash ok")
        return 0
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL, timeout=60) as resp:  # noqa: S310 - fixed https URL
        data = resp.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        print(f"hash mismatch: {digest}", file=sys.stderr)
        return 1
    DEST.write_bytes(data)
    print(f"downloaded {len(data):,} bytes, hash ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
