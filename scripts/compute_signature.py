#!/usr/bin/env python3
"""Print HMAC-SHA256 hex of a file's raw bytes (default secret: test_secret). Usage: python scripts/compute_signature.py mock_payloads/payment_authorized.json"""
import argparse
import hashlib
import hmac
import sys
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path, help="Path to JSON body file (exact bytes are hashed)")
    p.add_argument("--secret", default="test_secret")
    args = p.parse_args()
    body = args.file.read_bytes()
    sig = hmac.new(args.secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    print(sig, flush=True)


if __name__ == "__main__":
    main()
    sys.exit(0)
