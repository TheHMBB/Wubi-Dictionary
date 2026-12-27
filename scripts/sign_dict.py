#!/usr/bin/env python3
"""Sign dictionary files with the maintainer ECDSA P-256 key.

The private key PEM comes from the DICT_SIGNING_KEY environment variable
(GitHub Actions secret). For each path argument (default:
wubi86_frost.dict.yaml) writes <path>.sig containing the base64-encoded
DER signature over the exact file bytes; Trime verifies it with the
embedded public key before applying an update. manifest.json is signed
the same way, which transitively covers every file hash it lists.
"""

import base64
import os
import sys

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


def main() -> int:
    pem = os.environ.get("DICT_SIGNING_KEY", "")
    if not pem:
        print("DICT_SIGNING_KEY is not set", file=sys.stderr)
        return 1
    key = serialization.load_pem_private_key(pem.encode(), password=None)
    paths = sys.argv[1:] or ["wubi86_frost.dict.yaml"]
    for path in paths:
        data = open(path, "rb").read()
        signature = key.sign(data, ec.ECDSA(hashes.SHA256()))
        with open(path + ".sig", "w", encoding="ascii") as f:
            f.write(base64.b64encode(signature).decode() + "\n")
        print(f"signed {path} ({len(data)} bytes) -> {path}.sig")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
