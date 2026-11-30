
"""Implementasi enkripsi dan dekripsi AES-256-GCM."""

import base64
import json
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from core.hashing import serialize_data
from core.key_manager import load_aes_key


# Identitas protokol yang ikut diautentikasi.
AAD = b"SECURE-DATA-EXCHANGE-V1"

NONCE_SIZE = 12


def encrypt_data(data):
    """Mengenkripsi data menggunakan AES-256-GCM."""

    key = load_aes_key()

    if len(key) != 32:
        raise ValueError("Kunci AES harus berukuran 256-bit.")

    # Mengubah data menjadi bytes JSON.
    plaintext = serialize_data(data)

    # Membuat nonce acak sepanjang 12 byte.
    nonce = os.urandom(NONCE_SIZE)

    # Melakukan enkripsi AES-GCM.
    aesgcm = AESGCM(key)

    ciphertext = aesgcm.encrypt(
        nonce,
        plaintext,
        AAD
    )

    # Mengubah bytes menjadi Base64 agar dapat disimpan sebagai JSON.
    package = {
        "algorithm": "AES-256-GCM",
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii")
    }

    return package


def decrypt_data(package):
    """Mendekripsi paket menggunakan AES-256-GCM."""

    if package.get("algorithm") != "AES-256-GCM":
        raise ValueError("Algoritma enkripsi tidak dikenali.")

    key = load_aes_key()

    try:
        nonce = base64.b64decode(
            package["nonce"],
            validate=True
        )

        ciphertext = base64.b64decode(
            package["ciphertext"],
            validate=True
        )

    except (KeyError, ValueError, TypeError) as error:
        raise ValueError("Format paket enkripsi tidak valid.") from error

    if len(nonce) != NONCE_SIZE:
        raise ValueError("Ukuran nonce tidak valid.")

    try:
        aesgcm = AESGCM(key)

        # Dekripsi sekaligus verifikasi authentication tag.
        plaintext = aesgcm.decrypt(
            nonce,
            ciphertext,
            AAD
        )

    except InvalidTag as error:
        raise ValueError(
            "Autentikasi gagal! Data mungkin telah diubah "
            "atau kunci AES tidak sesuai."
        ) from error

    try:
        return json.loads(plaintext.decode("utf-8"))

    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError("Data hasil dekripsi tidak valid.") from error
