"""Simple cryptographic helpers used by networking tests.

Provides a hashing utility (SHA-256) and a tiny XOR-based symmetric
encrypt/decrypt for tests. XOR is NOT secure and is only used here to
provide a deterministic reversible transformation for unit tests.
"""
import hashlib
import itertools
from typing import Iterable


def compute_sha256_hex(data: bytes) -> str:
    """Return the SHA-256 hex digest for the given bytes."""
    return hashlib.sha256(data).hexdigest()


def xor_encrypt(data: bytes, key: bytes) -> bytes:
    """Encrypt/decrypt data with a repeating-key XOR (symmetric).

    This is intentionally simple for testability. Calling xor_encrypt
    twice with the same key recovers the original.
    """
    return bytes(a ^ b for a, b in zip(data, itertools.cycle(key)))


def verify_integrity(original: bytes, transformed: bytes) -> bool:
    """Check whether the SHA-256 of two byte sequences matches."""
    return compute_sha256_hex(original) == compute_sha256_hex(transformed)
