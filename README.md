# Secure Data Exchange

**Implementasi Secure Data Exchange untuk Pengiriman Data Rekapitulasi Presensi Mahasiswa Menggunakan AES, SHA-256, dan Tanda Tangan Digital RSA**

## Deskripsi

Secure Data Exchange merupakan aplikasi berbasis Python dan Streamlit yang menyimulasikan proses pengiriman data rekapitulasi presensi mahasiswa secara aman dari Alice (pengirim) kepada Bob (penerima).

Aplikasi ini mengimplementasikan tiga teknik kriptografi:

- **AES-256-GCM** untuk mengenkripsi dan melindungi kerahasiaan serta integritas paket data.
- **SHA-256** untuk menghasilkan nilai hash sebagai pemeriksaan integritas data.
- **RSA-PSS dengan SHA-256** untuk membuat dan memverifikasi tanda tangan digital.

Aplikasi ini dibuat sebagai implementasi pembelajaran mata kuliah Kriptografi. Alice dan Bob disimulasikan dalam satu aplikasi lokal, bukan melalui jaringan komputer yang sebenarnya.

## Fitur

1. Dashboard informasi sistem.
2. Pengiriman data presensi oleh Alice.
3. Pembuatan hash SHA-256.
4. Pembuatan tanda tangan digital RSA-PSS.
5. Enkripsi paket menggunakan AES-256-GCM.
6. Penerimaan dan dekripsi paket oleh Bob.
7. Verifikasi hash dan tanda tangan digital.
8. Pengujian manipulasi data secara manual.
9. Pengujian manipulasi ciphertext.
10. Penolakan data yang gagal melewati pemeriksaan keamanan.

## Teknologi

- Python
- Streamlit
- Cryptography
- Pandas

## Struktur Proyek

```text
secure-data-exchange/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── core/
│   ├── key_manager.py
│   ├── hashing.py
│   ├── encryption.py
│   └── digital_signature.py
├── services/
│   └── exchange_service.py
├── ui/
│   ├── components.py
│   └── theme.py
├── keys/
│   └── .gitkeep
└── exchange/
    └── .gitkeep
```

## Persyaratan

- Python 3.10 atau lebih baru.
- pip.
- Browser web modern.

## Instalasi

Clone repositori:

```bash
git clone https://github.com/BagusDananjaya1922/secure-data-exchange.git
cd secure-data-exchange
```

Buat virtual environment:

```bash
python -m venv .venv
```

Aktifkan virtual environment di Linux:

```bash
source .venv/bin/activate
```

Instal dependensi:

```bash
pip install -r requirements.txt
```

## Konfigurasi Kunci

Aplikasi membutuhkan:

- Kunci AES 256-bit.
- Kunci privat RSA 2048-bit.
- Kunci publik RSA.

Buat kunci untuk instalasi baru dengan menjalankan:

```bash
python -c "from core.key_manager import generate_keys; generate_keys()"
```

Kunci disimpan secara lokal di direktori `keys/`. Jangan mengunggah atau membagikan kunci privat RSA dan kunci AES.

**Penting:** Jangan jalankan perintah pembuatan kunci tersebut pada instalasi yang sudah memiliki kunci. Gunakan kunci yang sudah ada.

## Menjalankan Aplikasi

```bash
streamlit run app.py
```

Aplikasi dapat diakses melalui alamat lokal yang ditampilkan Streamlit, biasanya:

```text
http://localhost:8501
```

## Alur Kerja Sistem

### 1. Alice sebagai Pengirim

1. Alice memasukkan data presensi mahasiswa.
2. Sistem menghasilkan hash SHA-256.
3. Sistem membuat tanda tangan digital menggunakan private key RSA.
4. Data, hash, dan tanda tangan digabungkan menjadi payload.
5. Payload dienkripsi menggunakan AES-256-GCM.
6. Paket terenkripsi disiapkan untuk Bob.

### 2. Bob sebagai Penerima

1. Bob menerima paket terenkripsi.
2. Sistem mendekripsi paket menggunakan AES-256-GCM.
3. Sistem memeriksa hash SHA-256.
4. Sistem memverifikasi tanda tangan digital menggunakan public key RSA.
5. Data diterima apabila kedua pemeriksaan berhasil.

## Pengujian Keamanan

Pengujian dilakukan melalui halaman Pengujian Keamanan pada aplikasi.

| Pengujian | Hasil yang diharapkan |
|---|---|
| Pengiriman normal Alice ke Bob | DITERIMA |
| Manipulasi status presensi | DITOLAK |
| Manipulasi ciphertext | Ditolak oleh autentikasi AES-GCM |

Pada pengujian manipulasi data, hash dihitung ulang setelah data diubah, tetapi tanda tangan RSA lama dipertahankan. Dengan demikian, pengujian menunjukkan bahwa pemeriksaan tanda tangan digital dapat mendeteksi perubahan data.

Pada pengujian manipulasi ciphertext, perubahan pada ciphertext menyebabkan pemeriksaan autentikasi AES-GCM gagal.

## Catatan Keamanan

Proyek ini merupakan simulasi pembelajaran pada satu komputer. Proyek belum mengimplementasikan pertukaran kunci melalui jaringan, autentikasi identitas pengguna secara eksternal, maupun infrastruktur distribusi kunci.

Kunci AES dan RSA disimpan secara lokal. Pengguna harus menjaga kerahasiaan kunci dan tidak mengunggahnya ke repositori publik.

## Lisensi dan Penggunaan

Proyek ini dibuat untuk keperluan pembelajaran dan tugas mata kuliah Kriptografi.
