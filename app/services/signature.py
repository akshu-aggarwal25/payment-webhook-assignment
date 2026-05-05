import hmac
import hashlib


def hmac_sha256_hex(secret: str, body: bytes) -> str:
    return hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()


def signature_valid(secret: str, body: bytes, provided: str | None) -> bool:
    if not provided:
        return False
    expected = hmac_sha256_hex(secret, body)
    return hmac.compare_digest(expected, provided.strip())
