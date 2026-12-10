import hashlib
import unittest

from app.passwords import hash_password, needs_password_upgrade, unsafe_seed_hash, verify_password


class PasswordTests(unittest.TestCase):
    def test_new_hash_is_salted_and_verifiable(self):
        first = hash_password('synthetic password')
        second = hash_password('synthetic password')
        self.assertNotEqual(first, second)
        self.assertTrue(first.startswith('pbkdf2_sha256$600000$'))
        self.assertTrue(verify_password('synthetic password', first))
        self.assertFalse(verify_password('wrong password', first))
        self.assertFalse(needs_password_upgrade(first))

    def test_legacy_hash_requires_upgrade(self):
        legacy = hashlib.sha256(b'old test password').hexdigest()
        self.assertTrue(needs_password_upgrade(legacy))
        self.assertTrue(verify_password('old test password', legacy))
        self.assertFalse(verify_password('incorrect', legacy))
        self.assertFalse(unsafe_seed_hash(legacy))

    def test_reject_malformed_or_unbounded_hashes(self):
        for stored in (None, '', 'bad', 'pbkdf2_sha256$999999999$' + 'a' * 32 + '$' + 'b' * 64, 'é' * 64):
            self.assertFalse(verify_password('test', stored))
            self.assertFalse(needs_password_upgrade(stored))
            self.assertFalse(unsafe_seed_hash(stored))

    def test_known_seed_fingerprint(self):
        self.assertTrue(unsafe_seed_hash('240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9'))
        self.assertFalse(unsafe_seed_hash(hash_password('new synthetic password')))

    def test_unicode_password(self):
        self.assertTrue(verify_password('ação de teste 🔒', hash_password('ação de teste 🔒')))


if __name__ == '__main__':
    unittest.main()
