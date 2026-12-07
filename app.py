"""Secure Data Exchange - AES-256-GCM, SHA-256, dan RSA-PSS.

Berkas ini hanya mengatur tampilan dan alur halaman. Seluruh logika
kriptografi tetap berada di core/ dan services/ tanpa perubahan.
"""

import json
from copy import deepcopy
from datetime import date

import streamlit as st

import ui.components as c
from core.encryption import decrypt_data, encrypt_data
from core.hashing import generate_sha256
from core.key_manager import keys_exist
from services.exchange_service import receive_attendance, send_attendance
from ui.theme import inject_theme


# =========================================================
# KONFIGURASI
# =========================================================

st.set_page_config(
    page_title="Secure Data Exchange",
    page_icon="🔐",
    layout="wide",
)
inject_theme()


# =========================================================
# SESSION STATE
# =========================================================

PAGE_DASHBOARD = "Dashboard"
PAGE_ALICE = "Pengiriman Alice"
PAGE_BOB = "Penerimaan Bob"
PAGE_TESTS = "Pengujian Keamanan"
PAGE_METHODS = "Metode & Penjelasan"

NAV_ITEMS = [
    ("dashboard", PAGE_DASHBOARD, ":material/grid_view:"),
    ("alice", PAGE_ALICE, ":material/send:"),
    ("bob", PAGE_BOB, ":material/move_to_inbox:"),
    ("tests", PAGE_TESTS, ":material/security:"),
    ("methods", "Metode & Penjelasan", ":material/menu_book:"),
]

st.session_state.setdefault("page", PAGE_DASHBOARD)
st.session_state.setdefault("exchange_package", None)
st.session_state.setdefault("receive_result", None)
st.session_state.setdefault("receive_error", None)
st.session_state.setdefault("security_tests", {})
st.session_state.setdefault("manual_tamper_result", None)


def go(page_name: str) -> None:
    """Callback navigasi (berjalan sebelum rerun, jadi sidebar langsung benar)."""
    st.session_state.page = page_name


# =========================================================
# SIDEBAR
# =========================================================

keys_ok = keys_exist()

with st.sidebar:
    c.brand()
    c.side_label("Navigasi")
    with st.container(key="nav"):
        for slug, name, icon_code in NAV_ITEMS:
            st.button(
                name,
                key=f"nav_{slug}",
                icon=icon_code,
                type="primary" if st.session_state.page == name else "secondary",
                on_click=go,
                args=(name,),
                **c.STRETCH,
            )
    c.side_methods()
    c.key_status(keys_ok)


# =========================================================
# PEMERIKSAAN KUNCI
# =========================================================

if not keys_ok:
    c.page_header(
        "alert", "Kunci tidak ditemukan", "Kunci kriptografi", "belum tersedia",
        "Aplikasi tidak dapat berjalan tanpa kunci AES dan RSA.",
    )
    c.banner(
        "err",
        "Kunci kriptografi belum tersedia",
        "Periksa file di dalam folder keys/ lalu muat ulang halaman ini.",
    )
    st.stop()


# =========================================================
# LOGIKA PENGUJIAN (tidak diubah, hanya dibungkus fungsi)
# =========================================================

def run_data_tampering_test() -> dict:
    """Ubah data presensi, hitung ulang hash, pakai tanda tangan RSA lama."""
    package = st.session_state.exchange_package
    try:
        payload = decrypt_data(package["package"])
        original_status = payload["attendance_data"]["status"]
        changed_status = (
            "Alpha"
            if original_status != "Alpha"
            else "Hadir"
        )
        payload["attendance_data"]["status"] = changed_status

        payload["sha256"] = generate_sha256(payload["attendance_data"])

        manipulated_package = deepcopy(package)
        manipulated_package["package"] = encrypt_data(payload)

        result = receive_attendance(manipulated_package)
    except Exception as error:
        return {"verdict": "error", "title": "Pengujian gagal dijalankan", "text": str(error)}

    rejected = result["status"] == "DITOLAK"
    return {
        "verdict": "pass" if rejected else "fail",
        "title": "LULUS" if rejected else "Tidak sesuai harapan",
        "text": (
            "Sistem berhasil menolak data yang tanda tangannya tidak sesuai."
            if rejected
            else "Pengujian tidak sesuai harapan: data yang dimanipulasi tidak ditolak."
        ),
        "changes": [
            ("Status asli", original_status),
            ("Status diubah", changed_status),
            ("Hash baru", payload["sha256"]),
        ],
        "facts": [
            ("Status", result["status"], "err" if rejected else "ok"),
            ("SHA-256", "Valid" if result["hash_valid"] else "Tidak valid", "ok" if result["hash_valid"] else "err"),
            ("RSA Signature", "Valid" if result["signature_valid"] else "Tidak valid", "ok" if result["signature_valid"] else "err"),
        ],
    }


def run_manual_data_tampering_test() -> None:
    """Memanipulasi status sesuai pilihan pengguna."""

    package = st.session_state.exchange_package
    new_status = st.session_state.manual_tamper_status

    try:
        # Membuka salinan payload, bukan mengubah paket asli.
        payload = decrypt_data(package["package"])

        attendance = payload["attendance_data"]
        original_status = attendance["status"]

        if new_status == original_status:
            st.session_state.manual_tamper_result = {
                "verdict": "error",
                "title": "Status tidak berubah",
                "text": "Pilih status yang berbeda dari data awal.",
            }
            return

        # Mengubah status sesuai pilihan pengguna.
        attendance["status"] = new_status

        # Hash dihitung ulang, tetapi tanda tangan RSA lama dipertahankan.
        payload["sha256"] = generate_sha256(attendance)

        # Membuat paket manipulasi baru.
        manipulated_package = deepcopy(package)
        manipulated_package["package"] = encrypt_data(payload)

        # Bob melakukan pemeriksaan.
        result = receive_attendance(manipulated_package)

        rejected = result["status"] == "DITOLAK"

        st.session_state.manual_tamper_result = {
            "verdict": "pass" if rejected else "fail",
            "title": "LULUS" if rejected else "Tidak sesuai harapan",
            "text": (
                "Bob berhasil menolak data dengan tanda tangan RSA yang tidak sesuai."
                if rejected
                else "Data hasil manipulasi tidak ditolak oleh sistem."
            ),
            "changes": [
                ("Status awal", original_status),
                ("Status setelah manipulasi", new_status),
                ("Hash baru", payload["sha256"]),
            ],
            "facts": [
                (
                    "Status Bob",
                    result["status"],
                    "err" if rejected else "ok",
                ),
                (
                    "SHA-256",
                    "Valid" if result["hash_valid"] else "Tidak valid",
                    "ok" if result["hash_valid"] else "err",
                ),
                (
                    "RSA Signature",
                    "Valid" if result["signature_valid"] else "Tidak valid",
                    "ok" if result["signature_valid"] else "err",
                ),
            ],
        }

    except Exception as error:
        st.session_state.manual_tamper_result = {
            "verdict": "error",
            "title": "Pengujian gagal dijalankan",
            "text": str(error),
        }



def run_ciphertext_tampering_test() -> dict:
    """Ubah satu karakter ciphertext tanpa membuat ulang tag AES-GCM."""
    package = st.session_state.exchange_package
    try:
        damaged_package = deepcopy(package)

        ciphertext = damaged_package["package"]["ciphertext"]

        replacement = "A" if ciphertext[0] != "A" else "B"
        damaged_ciphertext = replacement + ciphertext[1:]
        damaged_package["package"]["ciphertext"] = damaged_ciphertext

        receive_attendance(damaged_package)

    except ValueError as error:
        return {
            "verdict": "pass",
            "title": "LULUS",
            "text": "Paket ditolak oleh autentikasi AES-GCM.",
            "detail": str(error),
            "changes": [
                ("Ciphertext sebelum", ciphertext),
                ("Ciphertext sesudah", damaged_ciphertext),
            ],
        }
    except Exception as error:
        return {"verdict": "error", "title": "Terjadi kesalahan", "text": str(error)}

    return {
        "verdict": "fail",
        "title": "Tidak sesuai harapan",
        "text": "Pengujian tidak sesuai harapan: paket tidak ditolak.",
    }


def run_normal_test() -> dict:
    """Memastikan paket normal masih lolos seluruh pemeriksaan."""
    package = st.session_state.exchange_package
    try:
        result = receive_attendance(package)
    except Exception as error:
        return {"verdict": "error", "title": "Pengujian gagal dijalankan", "text": str(error)}

    passed = (
        result["status"] == "DITERIMA"
        and result["hash_valid"]
        and result["signature_valid"]
    )
    return {
        "verdict": "pass" if passed else "fail",
        "title": "LULUS" if passed else "Tidak sesuai harapan",
        "text": (
            "Dekripsi berhasil, SHA-256 valid, RSA-PSS valid, dan data diterima."
            if passed
            else "Paket normal tidak lolos seluruh pemeriksaan keamanan."
        ),
        "facts": [
            ("Dekripsi AES-GCM", "Berhasil", "ok"),
            ("SHA-256", "Valid" if result["hash_valid"] else "Tidak valid", "ok" if result["hash_valid"] else "err"),
            ("RSA-PSS", "Valid" if result["signature_valid"] else "Tidak valid", "ok" if result["signature_valid"] else "err"),
        ],
    }


TESTS = {
    "normal": run_normal_test,
    "data": run_data_tampering_test,
    "cipher": run_ciphertext_tampering_test,
}


def run_security_test(key: str) -> None:
    st.session_state.security_tests[key] = TESTS[key]()


def run_all_security_tests() -> None:
    for key in TESTS:
        run_security_test(key)


# =========================================================
# CALLBACK PENERIMAAN BOB (logika asli, dipindah ke callback)
# =========================================================

def verify_package() -> None:
    package = st.session_state.exchange_package
    st.session_state.receive_error = None
    try:
        st.session_state.receive_result = receive_attendance(package)
    except Exception as error:
        st.session_state.receive_result = None
        st.session_state.receive_error = str(error)


# =========================================================
# DASHBOARD
# =========================================================

def render_dashboard() -> None:
    package = st.session_state.exchange_package
    result = st.session_state.receive_result
    tests = st.session_state.security_tests

    with st.container(key="hero"):
        left, right = st.columns([1.1, 1], gap="large", vertical_alignment="center")
        with left:
            c.hero_copy()
            with st.container(key="hero-actions"):
                b1, b2 = st.columns(2, gap="small")
                with b1:
                    st.button(
                        "Mulai Pengiriman", key="cta_send", type="primary",
                        icon=":material/send:", on_click=go, args=(PAGE_ALICE,), **c.STRETCH,
                    )
                with b2:
                    st.button(
                        "Uji Keamanan", key="cta_tests", type="secondary",
                        icon=":material/security:", on_click=go, args=(PAGE_TESTS,), **c.STRETCH,
                    )
        with right:
            c.hero_visual()

    c.section("00", "Apa fungsi aplikasi?", "Memahami perjalanan data, bukan sekadar melihat hasil.")
    c.render(
        c.kv([
            ("Alice", "Pihak pengirim yang memasukkan data presensi."),
            ("Bob", "Pihak penerima yang mendekripsi dan memverifikasi paket."),
            ("AES-256-GCM", "Melindungi kerahasiaan isi dan mengautentikasi ciphertext."),
            ("SHA-256", "Membuat sidik jari digital untuk membantu mendeteksi perubahan."),
            ("RSA-PSS", "Memverifikasi tanda tangan digital Alice dengan public key."),
        ])
    )

    c.section("01", "Algoritma yang digunakan", "Tiga lapisan perlindungan dengan peran yang berbeda.")
    c.spec_strip()

    c.section("02", "Alur komunikasi Alice ke Bob", "Dari data presensi mentah sampai keputusan diterima atau ditolak.")
    c.flow_diagram()

    c.section("03", "Status sistem")
    col_keys, col_session = st.columns(2, gap="medium")

    with col_keys:
        with st.container(key="card-keys"):
            c.render(c.card_title("Kunci kriptografi", c.badge("Tersedia", "ok")))
            c.render(c.status_rows([
                ("Kunci AES-256", "Tersedia", "ok"),
                ("Pasangan kunci RSA-2048", "Tersedia", "ok"),
                ("Lokasi penyimpanan", "Folder keys/", "ok"),
            ]))
            c.render('<p class="card-note">Isi kunci tidak pernah ditampilkan di antarmuka dan tidak ikut dalam paket yang diunduh.</p>')

    with col_session:
        with st.container(key="card-session"):
            c.render(c.card_title("Sesi aplikasi"))
            verdict = result["status"] if result else "Belum diverifikasi"
            verdict_tone = "idle" if not result else ("ok" if result["status"] == "DITERIMA" else "bad")
            c.render(c.status_rows([
                ("Paket dari Alice", "Tersedia" if package else "Belum ada", "ok" if package else "idle"),
                ("Verifikasi Bob", verdict, verdict_tone),
                ("Pengujian keamanan", f"{len(tests)} dari 3 dijalankan", "ok" if len(tests) == 3 else "idle"),
            ]))
            c.render('<p class="card-note">Status ini hanya berlaku selama sesi browser berjalan.</p>')

    c.render(
        '<p class="card-note">Catatan: aplikasi ini merupakan simulasi lokal, '
        "bukan koneksi langsung ke sistem akademik.</p>"
    )


# =========================================================
# PENGIRIMAN ALICE
# =========================================================

def render_alice() -> None:
    c.page_header(
        "send", "Pengirim · Alice", "Pengiriman", "Alice",
        "Masukkan data presensi mahasiswa. Sistem akan membuat hash, "
        "tanda tangan digital, dan paket terenkripsi.",
    )

    form_col, side_col = st.columns([1.35, 1], gap="large")

    with form_col:
        with st.form("attendance_form", border=False):
            c.render('<div class="form-title">Data presensi</div><div class="form-sub">Semua kolom wajib diisi.</div>')

            col_nim, col_nama = st.columns(2)
            nim = col_nim.text_input(
                "Nomor Induk Mahasiswa (NIM)",
                placeholder="Contoh: 230101001",
            )
            nama = col_nama.text_input(
                "Nama Mahasiswa",
                placeholder="Nama lengkap mahasiswa",
            )

            col_mk, col_tgl = st.columns(2)
            mata_kuliah = col_mk.text_input(
                "Mata Kuliah",
                value="Kriptografi",
            )
            tanggal = col_tgl.date_input(
                "Tanggal Perkuliahan",
                value=date.today(),
            )

            status = st.radio(
                "Status Kehadiran",
                ["Hadir", "Izin", "Sakit", "Alpha"],
                horizontal=True,
            )

            submitted = st.form_submit_button(
                "Buat dan Kirim Paket",
                type="primary",
                icon=":material/lock:",
                **c.STRETCH,
            )

        if submitted:
            if not nim.strip() or not nama.strip() or not mata_kuliah.strip():
                c.banner("err", "Data belum lengkap", "Semua kolom harus diisi.")
            else:
                data = {
                    "nim": nim.strip(),
                    "nama": nama.strip(),
                    "mata_kuliah": mata_kuliah.strip(),
                    "tanggal": tanggal.isoformat(),
                    "status": status,
                }

                try:
                    package = send_attendance(data)

                    st.session_state.exchange_package = package
                    st.session_state.receive_result = None
                    st.session_state.receive_error = None
                    st.session_state.security_tests = {}
                    st.session_state.manual_tamper_result = None

                    c.banner("ok", "Paket berhasil dibuat dan dienkripsi", "Paket siap diterima Bob di halaman Penerimaan Bob.")

                except Exception as error:
                    c.banner("err", "Gagal membuat paket", str(error))

    with side_col:
        with st.container(key="card-pipeline"):
            has_package = bool(st.session_state.exchange_package)
            c.render(c.card_title(
                "Proses di balik tombol",
                c.badge("Selesai", "ok") if has_package else c.badge("Menunggu", "mute"),
            ))
            c.render(c.pipeline_steps(has_package))
            c.render('<p class="card-note">Ketiga langkah dijalankan berurutan oleh layanan pertukaran data. Antarmuka ini tidak mengubah prosesnya.</p>')

        c.render('<div style="height:.3rem"></div>')
        c.render(c.card_title("Data Asli (Plaintext)"))
        c.render('<p class="card-note">Plaintext adalah data dalam bentuk asli yang masih dapat dibaca manusia.</p>')
        plaintext_preview = {
            "nim": nim.strip() if nim else "",
            "nama": nama.strip() if nama else "",
            "mata_kuliah": mata_kuliah.strip() if mata_kuliah else "",
            "tanggal": tanggal.isoformat(),
            "status": status,
        }
        st.code(json.dumps(plaintext_preview, indent=4, ensure_ascii=False), language="json", wrap_lines=True)

    package = st.session_state.exchange_package
    if not package:
        return

    c.section("", "Paket data yang dikirim")

    package_json = json.dumps(
        package,
        indent=4,
        ensure_ascii=False,
    )

    c.section("", "Hasil aktual proses pengamanan")
    try:
        payload = decrypt_data(package["package"])
        attendance = payload["attendance_data"]
        received_hash = payload["sha256"]
        signature = payload["signature"]
        encrypted = package["package"]
    except Exception as error:
        c.banner("err", "Tidak dapat membaca hasil paket", str(error))
        return

    plaintext_json = json.dumps(attendance, indent=4, ensure_ascii=False)

    sha_col, rsa_col, aes_col = st.columns(3, gap="medium")
    with sha_col:
        with st.container(key="card-hash-result"):
            c.render(c.card_title("1. SHA-256 — Sidik Jari Digital", c.badge("Dihasilkan", "ok")))
            c.copy_button("Salin Hash", received_hash, "copy_hash")
            st.code(received_hash, language="text", wrap_lines=True)
            c.render('<p class="card-note">Nilai hash digunakan untuk membantu mendeteksi perubahan data.</p>')
    with rsa_col:
        with st.container(key="card-signature-result"):
            c.render(c.card_title("2. RSA-PSS — Tanda Tangan", c.badge("Berhasil", "ok")))
            c.render('<p class="card-note">Private key Alice digunakan untuk membuat tanda tangan. Private key tidak ditampilkan.</p>')
            with st.expander("Lihat signature lengkap"):
                c.copy_button("Salin Signature", signature, "copy_signature")
                st.code(signature, language="text", wrap_lines=True)
    with aes_col:
        with st.container(key="card-aes-result"):
            c.render(c.card_title("3. AES-256-GCM — Enkripsi", c.badge("Terenkripsi", "info")))
            c.render(c.kv([
                ("Nonce", encrypted["nonce"]),
                ("Ciphertext", f"{len(encrypted['ciphertext'])} karakter"),
            ], one_column=True, mono_keys=("Nonce",)))
            c.copy_button("Salin Ciphertext", encrypted["ciphertext"], "copy_ciphertext")
            c.render('<p class="card-note">Authentication tag merupakan bagian dari ciphertext pada implementasi AESGCM ini.</p>')

    c.section("", "Sebelum dan sesudah enkripsi")
    c.plaintext_ciphertext_comparison(plaintext_json, encrypted["ciphertext"])

    with st.container(key="card-package"):
        head, action = st.columns([2.2, 1], vertical_alignment="center")
        with head:
            c.render(
                '<div style="display:flex;gap:.5rem;flex-wrap:wrap;align-items:center">'
                + str(c.badge("Alice → Bob", "info"))
                + str(c.badge("AES-256-GCM", "ok"))
                + "</div>"
            )
        with action:
            st.download_button(
                "Unduh Paket JSON",
                data=package_json,
                file_name="attendance_package.json",
                mime="application/json",
                icon=":material/download:",
                **c.STRETCH,
            )

        tab_json, tab_outline = st.tabs(["Paket JSON", "Struktur paket"])
        with tab_json:
            st.code(package_json, language="json", wrap_lines=True)
        with tab_outline:
            if isinstance(package, dict):
                c.package_outline(package)
            c.render('<p class="card-note">Hanya nama field dan ukurannya yang ditampilkan di tab ini.</p>')


# =========================================================
# PENERIMAAN BOB
# =========================================================

def render_bob() -> None:
    c.page_header(
        "inbox", "Penerima · Bob", "Penerimaan", "Bob",
        "Bob menerima paket dari Alice, mendekripsi data, dan memeriksa keasliannya.",
    )

    package = st.session_state.exchange_package

    if not package:
        c.empty_state(
            "inbox",
            "Belum ada paket masuk",
            "Kirim data presensi lebih dulu melalui halaman Pengiriman Alice, "
            "lalu kembali ke sini untuk memverifikasinya.",
        )
        _, middle, _ = st.columns([1, 1, 1])
        with middle:
            st.button(
                "Buka Pengiriman Alice", key="bob_to_alice", type="primary",
                icon=":material/send:", on_click=go, args=(PAGE_ALICE,), **c.STRETCH,
            )
        return

    left, right = st.columns([1, 1.45], gap="large")

    with left:
        with st.container(key="card-inbox"):
            c.render(c.card_title("Paket dari Alice", c.badge("Tersedia", "info")))
            size = len(json.dumps(package, ensure_ascii=False))
            c.render(c.kv(
                [
                    ("Pengirim", "Alice"),
                    ("Penerima", "Bob"),
                    ("Enkripsi", "AES-256-GCM"),
                    ("Ukuran JSON", f"{size:,} karakter"),
                ]
            ))
            c.render('<div style="height:.4rem"></div>')
            st.button(
                "Terima dan Verifikasi Data",
                key="btn_verify",
                type="primary",
                icon=":material/verified_user:",
                on_click=verify_package,
                **c.STRETCH,
            )
            with st.expander("Preview JSON terenkripsi"):
                st.code(json.dumps(package, indent=4, ensure_ascii=False), language="json", wrap_lines=True)

    result = st.session_state.receive_result
    error_text = st.session_state.receive_error
    payload_preview = None
    decryption_ok = False
    try:
        payload_preview = decrypt_data(package["package"])
        decryption_ok = True
    except Exception:
        payload_preview = None

    with right:
        if error_text:
            c.banner("err", "Paket gagal diproses", error_text, big=False)
            c.render('<p class="card-note">Paket ditolak sebelum data presensi dapat dibaca. Tidak ada data yang ditampilkan.</p>')

        elif result:
            accepted = result["status"] == "DITERIMA"

            if accepted:
                c.banner("ok", "DATA DITERIMA", result["message"], icon_name="shield-check", big=True)
            else:
                c.banner("err", "DATA DITOLAK", result["message"], icon_name="shield-x", big=True)

            c.render('<div style="height:.2rem"></div>')
            aes_ok = decryption_ok
            hash_valid = bool(result["hash_valid"])
            signature_valid = bool(result["signature_valid"])
            received_hash = payload_preview.get("sha256", "-") if payload_preview else "-"
            bob_hash = (
                generate_sha256(payload_preview["attendance_data"])
                if payload_preview
                else "-"
            )
            signature_preview = payload_preview.get("signature", "-") if payload_preview else "-"

            aes_card, hash_card, rsa_card = st.columns(3, gap="small")
            with aes_card:
                c.render(c.card_title("Dekripsi AES", c.badge("Berhasil" if aes_ok else "Gagal", "ok" if aes_ok else "err")))
                c.render('<p class="card-note">AES key membuka paket. GCM memeriksa tag autentikasi.</p>')
            with hash_card:
                c.render(c.card_title("SHA-256", c.badge("Valid" if hash_valid else "Tidak valid", "ok" if hash_valid else "err")))
                c.render('<p class="card-note">Bob membandingkan sidik jari data yang dihitung dengan hash dari Alice.</p>')
                with st.expander("Bandingkan hash"):
                    c.render(c.kv([
                        ("Bob menghitung", bob_hash),
                        ("Alice mengirim", received_hash),
                    ], one_column=True, mono_keys=("Bob menghitung", "Alice mengirim")))
            with rsa_card:
                c.render(c.card_title("RSA-PSS", c.badge("Valid" if signature_valid else "Tidak valid", "ok" if signature_valid else "err")))
                c.render('<p class="card-note">Public key Alice digunakan untuk memeriksa tanda tangan terhadap data.</p>')
                with st.expander("Signature yang diperiksa"):
                    st.code(signature_preview, language="text", wrap_lines=True)

            c.check_list([
                (
                    "Dekripsi AES-256-GCM",
                    aes_ok,
                    "Ciphertext berhasil dibuka dan tag autentikasi cocok."
                    if aes_ok else "Dekripsi gagal karena autentikasi GCM tidak cocok.",
                ),
                (
                    "Hash SHA-256",
                    bool(result["hash_valid"]),
                    "Hash data cocok dengan hash yang dikirim."
                    if result["hash_valid"]
                    else "Hash data tidak cocok. Isi data berubah.",
                ),
                (
                    "Tanda tangan RSA",
                    bool(result["signature_valid"]),
                    "Tanda tangan digital sah."
                    if result["signature_valid"]
                    else "Tanda tangan digital tidak sah.",
                ),
            ])

            if accepted:
                attendance = result.get("attendance_data") or {}
                c.attendance_record(attendance)
                with st.expander("Lihat JSON mentah"):
                    st.code(
                        json.dumps(attendance, indent=4, ensure_ascii=False),
                        language="json",
                        wrap_lines=True,
                    )
            else:
                c.render('<p class="card-note">Data presensi tidak ditampilkan karena paket tidak lolos verifikasi.</p>')

        else:
            c.empty_state(
                "shield",
                "Menunggu verifikasi",
                "Tekan Terima dan Verifikasi Data. Hasil dekripsi, hash, dan tanda tangan akan muncul di sini.",
            )


# =========================================================
# PENGUJIAN KEAMANAN
# =========================================================


def _render_test_result(outcome: dict) -> None:
    tone = {"pass": "ok", "fail": "err", "error": "warn"}[outcome["verdict"]]

    c.banner(tone, outcome["title"], outcome["text"])

    if outcome.get("changes"):
        c.render(c.kv(outcome["changes"]))

    if outcome.get("facts"):
        c.render(c.kv(
            [
                (label, c.badge(value, t))
                for label, value, t in outcome["facts"]
            ],
        ))

    if outcome.get("detail"):
        st.caption(outcome["detail"])



def render_tests() -> None:
    c.page_header(
        "flask", "Uji ketahanan", "Pengujian", "Keamanan",
        "Uji kemampuan sistem dalam menolak data atau paket yang dimanipulasi.",
    )

    package = st.session_state.exchange_package

    if not package:
        c.empty_state(
            "flask",
            "Belum ada paket untuk diuji",
            "Buat paket terlebih dahulu melalui halaman Pengiriman Alice. "
            "Pengujian dilakukan pada salinan paket tersebut.",
        )
        _, middle, _ = st.columns([1, 1, 1])
        with middle:
            st.button(
                "Buka Pengiriman Alice", key="tests_to_alice", type="primary",
                icon=":material/send:", on_click=go, args=(PAGE_ALICE,), **c.STRETCH,
            )
        return

    tests = st.session_state.security_tests
    passed = sum(1 for t in tests.values() if t["verdict"] == "pass")
    c.tally(len(tests), passed, len(tests) - passed)

    # Membaca status asli dari paket Alice.
    try:
        original_payload = decrypt_data(package["package"])
        original_status = original_payload["attendance_data"]["status"]
    except Exception as error:
        c.banner("err", "Gagal membaca data awal", str(error))
        return

    # Pengguna hanya dapat memilih status yang berbeda.
    status_options = [
        status for status in ["Hadir", "Izin", "Sakit", "Alpha"]
        if status != original_status
    ]

    if st.session_state.get("manual_tamper_status") not in status_options:
        st.session_state.manual_tamper_status = status_options[0]

    st.button(
        "Jalankan Semua Pengujian", key="btn_run_all", type="secondary",
        icon=":material/play_arrow:", on_click=run_all_security_tests,
    )

    col_normal, col_data, col_cipher = st.columns(3, gap="medium")

    with col_normal:
        with st.container(key="card-test-normal"):
            c.render(
                '<div class="tnum">SKENARIO 01</div>'
                '<div class="tcard-h">Pengiriman normal</div>'
                '<p class="tcard-p">Alice mengirim paket tanpa manipulasi. Bob menjalankan seluruh pemeriksaan.</p>'
            )
            c.render(c.kv(
                [("Harapan", "DITERIMA"), ("Yang diperiksa", "AES, SHA-256, RSA-PSS")],
                one_column=True,
            ))
            c.render('<div style="height:.3rem"></div>')
            st.button(
                "Uji Pengiriman Normal", key="btn_test_normal", type="primary",
                on_click=run_security_test, args=("normal",), **c.STRETCH,
            )
            if "normal" in tests:
                _render_test_result(tests["normal"])

    with col_data:
        with st.container(key="card-test-data"):
            c.render(
                '<div class="tnum">SKENARIO 02</div>'
                '<div class="tcard-h">Manipulasi data presensi</div>'
                '<p class="tcard-p">Data presensi akan diubah, hash dihitung ulang, '
                "tetapi tanda tangan RSA lama tetap digunakan.</p>"
            )
            c.render(c.kv(
                [("Yang diubah", "Status kehadiran"), ("Harapan", "DITOLAK, signature tidak cocok")],
                one_column=True,
            ))
            c.render('<div style="height:.3rem"></div>')
            st.button(
                "Uji Manipulasi Data", key="btn_test_data", type="primary",
                on_click=run_security_test, args=("data",), **c.STRETCH,
            )
            if "data" in tests:
                _render_test_result(tests["data"])
            # -------------------------------------------------
            # MANIPULASI MANUAL OLEH PENGGUNA
            # -------------------------------------------------

            st.divider()

            c.render(
                '<div class="tnum">PENGUJIAN MANUAL</div>'
                '<div class="tcard-h">Ubah status kehadiran sendiri</div>'
                '<p class="tcard-p">Pilih status baru. Sistem akan '
                'mensimulasikan manipulasi dan meminta Bob memverifikasi data.</p>'
            )

            st.caption(f"Status asli dari Alice: {original_status}")

            st.selectbox(
                "Ubah status menjadi",
                options=status_options,
                key="manual_tamper_status",
            )

            st.button(
                "Jalankan Simulasi Manipulasi",
                key="btn_manual_tamper",
                type="secondary",
                icon=":material/edit:",
                on_click=run_manual_data_tampering_test,
                **c.STRETCH,
            )

            manual_result = st.session_state.manual_tamper_result

            if manual_result:
                _render_test_result(manual_result)

    with col_cipher:
        with st.container(key="card-test-cipher"):
            c.render(
                '<div class="tnum">SKENARIO 03</div>'
                '<div class="tcard-h">Manipulasi ciphertext</div>'
                '<p class="tcard-p">Ciphertext akan diubah tanpa membuat ulang '
                "tag autentikasi AES-GCM.</p>"
            )
            c.render(c.kv(
                [("Yang diubah", "Karakter pertama ciphertext"), ("Harapan", "Ditolak oleh tag AES-GCM")],
                one_column=True,
            ))
            c.render('<div style="height:.3rem"></div>')
            st.button(
                "Uji Manipulasi Ciphertext", key="btn_test_cipher", type="primary",
                on_click=run_security_test, args=("cipher",), **c.STRETCH,
            )
            if "cipher" in tests:
                _render_test_result(tests["cipher"])

    c.render(
        '<p class="card-note">Pengujian dilakukan pada salinan paket. '
        "Paket asli dari Alice tidak diubah.</p>"
    )


# =========================================================
# METODE & PENJELASAN
# =========================================================


def render_methods() -> None:
    c.page_header(
        "menu_book", "Belajar kriptografi", "Metode", "& Penjelasan",
        "Istilah dan fungsi setiap algoritma dijelaskan dengan bahasa sederhana.",
    )

    c.section("", "Kamus istilah")
    c.glossary([
        ("Plaintext", "Data asli yang masih dapat dibaca manusia."),
        ("Ciphertext", "Data yang sudah dienkripsi dan tidak lagi terbaca seperti semula."),
        ("Encryption", "Proses mengamankan isi data."),
        ("Decryption", "Proses membuka kembali data terenkripsi."),
        ("Hash", "Sidik jari digital hasil perhitungan terhadap data."),
        ("Digital Signature", "Tanda tangan digital untuk verifikasi keaslian data."),
        ("Nonce", "Nilai unik acak yang digunakan dalam proses enkripsi."),
        ("Private Key", "Kunci rahasia untuk membuat tanda tangan RSA."),
        ("Public Key", "Kunci untuk memverifikasi tanda tangan RSA."),
    ])

    c.section("01", "Perbedaan fungsi algoritma")
    col_aes, col_sha, col_rsa = st.columns(3, gap="medium")
    with col_aes:
        with st.container(key="method-aes"):
            c.render(c.card_title("AES-256-GCM", c.badge("Kerahasiaan", "info")))
            c.render('<p class="card-note">Mengubah plaintext menjadi ciphertext. GCM juga mengautentikasi ciphertext agar perubahan dapat ditolak.</p>')
    with col_sha:
        with st.container(key="method-sha"):
            c.render(c.card_title("SHA-256", c.badge("Integritas", "ok")))
            c.render('<p class="card-note">Menghasilkan hash tetap sepanjang 256 bit. Bob membandingkan hash baru dengan hash yang diterima.</p>')
    with col_rsa:
        with st.container(key="method-rsa"):
            c.render(c.card_title("RSA-PSS", c.badge("Keaslian", "warn")))
            c.render('<p class="card-note">Public key memverifikasi tanda tangan data. Ini bukan bukti identitas pihak luar; kepercayaan pada public key tetap diperlukan.</p>')

    c.section("02", "Mode demonstrasi")
    c.render('<p class="card-note">Mode berikut mengikuti proses backend yang benar-benar dijalankan. Tidak ada status atau data hasil palsu.</p>')

    package = st.session_state.exchange_package
    receive_result = st.session_state.receive_result
    active = 6 if receive_result else (5 if package else 1)

    steps = [
        ("Alice mengisi data", "Pengguna memasukkan NIM, nama, mata kuliah, tanggal, dan status."),
        ("Sistem membuat SHA-256", "Hash dihitung dari data presensi."),
        ("Sistem membuat tanda tangan", "Private key Alice menandatangani data dengan RSA-PSS."),
        ("Payload dienkripsi", "Data, hash, dan signature digabung lalu dienkripsi dengan AES-256-GCM."),
        ("Bob mendekripsi dan memverifikasi", "Bob membuka paket, memeriksa hash, lalu memverifikasi tanda tangan."),
        ("Hasil penerimaan ditampilkan", "Paket diterima hanya jika seluruh pemeriksaan berhasil."),
    ]

    for index, (title, text) in enumerate(steps, start=1):
        tone = "ok" if index <= active else "mute"
        c.render(
            f'<div class="demo-step"><div class="demo-number">{index}</div>'
            f'<div><h3>{c.esc(title)}</h3><p>{c.esc(text)}</p>'
            f'<div style="height:.45rem"></div>{c.badge("Sudah dijalankan" if index <= active else "Belum dijalankan", tone)}</div></div>'
        )


# =========================================================
# ROUTING
# =========================================================

PAGES = {
    PAGE_DASHBOARD: render_dashboard,
    PAGE_ALICE: render_alice,
    PAGE_BOB: render_bob,
    PAGE_TESTS: render_tests,
    PAGE_METHODS: render_methods,
}

PAGES[st.session_state.page]()