import unittest

from app.services.signature import hmac_sha256_hex, signature_valid


class TestSignature(unittest.TestCase):
    def test_valid(self) -> None:
        body = b'{"a":1}'
        sig = hmac_sha256_hex("test_secret", body)
        self.assertTrue(signature_valid("test_secret", body, sig))

    def test_invalid(self) -> None:
        body = b'{"a":1}'
        self.assertFalse(signature_valid("test_secret", body, "deadbeef"))
        self.assertFalse(signature_valid("test_secret", body, None))


if __name__ == "__main__":
    unittest.main()
