
"""Implementasi tanda tangan digital menggunakan RSA-PSS."""

import base64

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding

from core.hashing import serialize_data
from core.key_manager import (
    load_rsa_private_key,
    load_rsa_public_key
)


def sign_data(data):
    """Membuat tanda tangan digital menggunakan private key RSA."""

    private_key = load_rsa_private_key()

    # Mengubah data menjadi bytes JSON yang konsisten.
    message = serialize_data(data)

    # Membuat tanda tangan digital RSA-PSS.
    signature = private_key.sign(
        message,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    # Mengubah tanda tangan menjadi Base64.
    return base64.b64encode(signature).decode("ascii")


def verify_signature(data, signature):
    """Memverifikasi tanda tangan menggunakan public key RSA."""

    public_key = load_rsa_public_key()

    try:
        # Mengembalikan tanda tangan dari format Base64.
        signature_bytes = base64.b64decode(
            signature,
            validate=True
        )

        message = serialize_data(data)

        # Memverifikasi tanda tangan digital.
        public_key.verify(
            signature_bytes,
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        return True

    except (InvalidSignature, ValueError, TypeError):
        return False
