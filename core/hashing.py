
"""Implementasi hashing SHA-256 untuk data presensi."""

import hashlib
import hmac
import json


def serialize_data(data):
    """Mengubah data menjadi JSON bytes secara konsisten."""

    json_data = json.dumps(
        data,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":")
    )

    return json_data.encode("utf-8")


def generate_sha256(data):
    """Menghasilkan hash SHA-256 dari data."""

    if isinstance(data, dict) or isinstance(data, list):
        data = serialize_data(data)

    if isinstance(data, str):
        data = data.encode("utf-8")

    if not isinstance(data, bytes):
        raise TypeError("Data harus berupa dict, list, str, atau bytes.")

    return hashlib.sha256(data).hexdigest()


def verify_sha256(data, expected_hash):
    """Memeriksa apakah hash data sesuai dengan hash sebelumnya."""

    actual_hash = generate_sha256(data)

    return hmac.compare_digest(
        actual_hash,
        expected_hash
    )
