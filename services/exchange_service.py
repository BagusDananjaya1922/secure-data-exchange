
"""Layanan pertukaran data presensi antara Alice dan Bob."""

from core.encryption import encrypt_data, decrypt_data
from core.hashing import generate_sha256, verify_sha256
from core.digital_signature import sign_data, verify_signature


def send_attendance(attendance_data):
    """
    Proses Alice sebagai pengirim:
    1. Membuat hash SHA-256.
    2. Membuat tanda tangan digital RSA.
    3. Menggabungkan data menjadi payload.
    4. Mengenkripsi payload dengan AES-256-GCM.
    """

    if not isinstance(attendance_data, dict) or not attendance_data:
        raise ValueError("Data presensi harus berupa dictionary dan tidak boleh kosong.")

    digest = generate_sha256(attendance_data)
    signature = sign_data(attendance_data)

    payload = {
        "attendance_data": attendance_data,
        "sha256": digest,
        "signature": signature
    }

    encrypted_package = encrypt_data(payload)

    return {
        "sender": "Alice",
        "recipient": "Bob",
        "package": encrypted_package
    }


def receive_attendance(exchange_package):
    """
    Proses Bob sebagai penerima:
    1. Mendekripsi paket AES.
    2. Memeriksa struktur payload.
    3. Memverifikasi hash SHA-256.
    4. Memverifikasi tanda tangan RSA.
    5. Menentukan status penerimaan.
    """

    if not isinstance(exchange_package, dict):
        raise ValueError("Format paket pertukaran tidak valid.")

    if exchange_package.get("sender") != "Alice":
        raise ValueError("Identitas pengirim tidak valid.")

    if exchange_package.get("recipient") != "Bob":
        raise ValueError("Identitas penerima tidak valid.")

    if not isinstance(exchange_package.get("package"), dict):
        raise ValueError("Paket terenkripsi tidak valid.")

    # Bob membuka paket menggunakan AES.
    payload = decrypt_data(exchange_package["package"])

    if not isinstance(payload, dict):
        raise ValueError("Payload hasil dekripsi tidak valid.")

    required_fields = {"attendance_data", "sha256", "signature"}

    if not required_fields.issubset(payload):
        raise ValueError("Struktur payload tidak lengkap.")

    attendance_data = payload["attendance_data"]
    stored_hash = payload["sha256"]
    signature = payload["signature"]

    if not isinstance(attendance_data, dict):
        raise ValueError("Data presensi tidak valid.")

    if not isinstance(stored_hash, str) or not isinstance(signature, str):
        raise ValueError("Hash atau tanda tangan tidak valid.")

    # Memeriksa integritas menggunakan SHA-256.
    hash_valid = verify_sha256(attendance_data, stored_hash)

    # Memeriksa keaslian menggunakan tanda tangan RSA.
    signature_valid = verify_signature(attendance_data, signature)

    accepted = hash_valid and signature_valid

    return {
        "status": "DITERIMA" if accepted else "DITOLAK",
        "hash_valid": hash_valid,
        "signature_valid": signature_valid,
        "attendance_data": attendance_data if accepted else None,
        "message": (
            "Data presensi berhasil diverifikasi."
            if accepted
            else "Data ditolak karena pemeriksaan keamanan gagal."
        )
    }
