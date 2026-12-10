"""Versioned password hashes; legacy SHA-256 is accepted only for migration."""
import hashlib
import hmac
import re
import secrets

_ITERATIONS = 600_000
_SCHEME = 'pbkdf2_sha256'
_LEGACY = re.compile(r'[0-9a-f]{64}')
_CURRENT = re.compile(r'pbkdf2_sha256\$600000\$([0-9a-f]{32})\$([0-9a-f]{64})')
# Fingerprint of the former public demo administrator password, not a credential.
_UNSAFE_SEED = '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9'


def hash_password(raw: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', raw.encode('utf-8'), salt, _ITERATIONS)
    return f'{_SCHEME}${_ITERATIONS}${salt.hex()}${digest.hex()}'


def needs_password_upgrade(stored: str) -> bool:
    return isinstance(stored, str) and _LEGACY.fullmatch(stored) is not None


def unsafe_seed_hash(stored: str) -> bool:
    return isinstance(stored, str) and stored.isascii() and hmac.compare_digest(stored, _UNSAFE_SEED)


def verify_password(raw: str, stored: str) -> bool:
    if not isinstance(raw, str) or not isinstance(stored, str):
        return False
    match = _CURRENT.fullmatch(stored)
    if match:
        salt, expected = match.groups()
        digest = hashlib.pbkdf2_hmac('sha256', raw.encode('utf-8'), bytes.fromhex(salt), _ITERATIONS)
        return hmac.compare_digest(digest, bytes.fromhex(expected))
    if needs_password_upgrade(stored):
        return hmac.compare_digest(hashlib.sha256(raw.encode('utf-8')).hexdigest(), stored)
    return False
