import pytest
from tests.Network_tests import crypto


def test_xor_encrypt_roundtrip():
    data = b'Hello, BranchOut!'
    key = b'key'

    encrypted = crypto.xor_encrypt(data, key)
    assert encrypted != data

    decrypted = crypto.xor_encrypt(encrypted, key)
    assert decrypted == data


def test_sha256_and_verify_integrity():
    data = b'some payload'
    digest = crypto.compute_sha256_hex(data)
    # compute_sha256_hex should be stable and hex string length 64
    assert isinstance(digest, str)
    assert len(digest) == 64

    # verify_integrity should be True when comparing identical bytes
    assert crypto.verify_integrity(data, data) is True


def test_payload_integrity_on_transfer():
    """
    Simulate exporting a payload and transferring it; the receiver verifies
    integrity using the SHA-256 digest. This test models the happy path of
    detecting an unmodified payload.
    """
    payload = b'exported-database-chunk'
    checksum = crypto.compute_sha256_hex(payload)

    # Receiver recalculates checksum and verifies matches
    received_payload = payload  # simulate intact transfer
    received_ok = crypto.verify_integrity(payload, received_payload)
    assert received_ok is True

    # Simulate corrupted transfer
    corrupted = payload + b'corruption'
    assert crypto.verify_integrity(payload, corrupted) is False
