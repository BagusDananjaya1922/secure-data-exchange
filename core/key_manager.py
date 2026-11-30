
"""Pengelolaan kunci AES-256 dan pasangan kunci RSA."""

import os
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


BASE_DIR = Path(__file__).resolve().parent.parent
KEYS_DIR = BASE_DIR / "keys"

AES_KEY_FILE = KEYS_DIR / "aes.key"
RSA_PRIVATE_FILE = KEYS_DIR / "rsa_private.pem"
RSA_PUBLIC_FILE = KEYS_DIR / "rsa_public.pem"


def generate_keys():
    """Membuat kunci AES-256 dan pasangan kunci RSA."""

    KEYS_DIR.mkdir(parents=True, exist_ok=True)

    files = [AES_KEY_FILE, RSA_PRIVATE_FILE, RSA_PUBLIC_FILE]

    if any(path.exists() for path in files):
        raise FileExistsError(
            "File kunci sudah ada. Pembuatan kunci dibatalkan."
        )

    # Membuat kunci AES-256.
    aes_key = AESGCM.generate_key(bit_length=256)

    # Membuat pasangan kunci RSA 2048-bit.
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    # Menyimpan kunci AES.
    AES_KEY_FILE.write_bytes(aes_key)

    # Menyimpan private key RSA.
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    RSA_PRIVATE_FILE.write_bytes(private_pem)

    # Menyimpan public key RSA.
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    RSA_PUBLIC_FILE.write_bytes(public_pem)

    # Membatasi akses file pada Linux.
    for path in files:
        os.chmod(path, 0o600)

    return True


def load_aes_key():
    """Memuat kunci AES-256."""

    if not AES_KEY_FILE.exists():
        raise FileNotFoundError("Kunci AES belum dibuat.")

    key = AES_KEY_FILE.read_bytes()

    if len(key) != 32:
        raise ValueError("Ukuran kunci AES tidak valid.")

    return key


def load_rsa_private_key():
    """Memuat kunci privat RSA."""

    if not RSA_PRIVATE_FILE.exists():
        raise FileNotFoundError("Kunci privat RSA belum dibuat.")

    return serialization.load_pem_private_key(
        RSA_PRIVATE_FILE.read_bytes(),
        password=None
    )


def load_rsa_public_key():
    """Memuat kunci publik RSA."""

    if not RSA_PUBLIC_FILE.exists():
        raise FileNotFoundError("Kunci publik RSA belum dibuat.")

    return serialization.load_pem_public_key(
        RSA_PUBLIC_FILE.read_bytes()
    )


def keys_exist():
    """Memeriksa kelengkapan file kunci."""

    return all(
        path.exists()
        for path in [
            AES_KEY_FILE,
            RSA_PRIVATE_FILE,
            RSA_PUBLIC_FILE
        ]
    )
