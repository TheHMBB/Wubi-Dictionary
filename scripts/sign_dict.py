#!/usr/bin/env python3
"""Sign wubi86_frost.dict.yaml with the maintainer ECDSA P-256 key.

The private key PEM comes from the DICT_SIGNING_KEY environment variable
(GitHub Actions secret). Writes wubi86_frost.dict.yaml.sig containing the
base64-encoded DER signature over the exact dictionary bytes; Trime
verifies it with the embedded public key before applying an update.
"""

import base64
import os
import sys

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

DICT_PATH = "wubi86_frost.dict.yaml"
SIG_PATH = DICT_PATH + ".sig"


def main() -> int:
    pem = os.environ.get("DICT_SIGNING_KEY", "")
    if not pem:
        print("DICT_SIGNING_KEY is not set", file=sys.stderr)
        return 1
    key = serialization.load_pem_private_key(pem.encode(), password=None)
    data = open(DICT_PATH, "rb").read()
    signature = key.sign(data, ec.ECDSA(hashes.SHA256()))
    with open(SIG_PATH, "w", encoding="ascii") as f:
        f.write(base64.b64encode(signature).decode() + "\n")
    print(f"signed {DICT_PATH} ({len(data)} bytes) -> {SIG_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
