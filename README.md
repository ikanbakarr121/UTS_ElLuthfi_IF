# RakPilih — Katalog & Rekomendasi Buku Populer

Prototipe website Flask untuk tugas Rekayasa Perangkat Lunak. Pengguna (mahasiswa) dapat mencari,
menyaring, mengurutkan, dan membandingkan 10.000 buku populer berdasarkan rating pembaca.

Data: [goodbooks-10k](https://github.com/zygmuntz/goodbooks-10k) (CC BY-SA 4.0). Rincian di `data/SUMBER_DATA.md`.

## Fitur

| Halaman | URL | Kebutuhan |
|---|---|---|
| Beranda: ringkasan data, buku paling direkomendasikan, pintasan genre | `/` | FR-01, FR-06 |
| Katalog: tabel buku, pencarian judul/penulis, filter genre/bahasa/rating, pengurutan, paginasi | `/katalog` | FR-01–FR-04, FR-07 |
| Detail buku: info, distribusi rating 1–5, buku serupa | `/buku/<id>` | FR-05 |
| Statistik: jumlah buku & rata-rata rating per genre, sebaran rating | `/statistik` | FR-06 |
| Tentang data: sumber, lisensi, keterbatasan | `/tentang` | FR-08 |

## Menjalankan secara lokal

Prasyarat: Python 3.11 atau lebih baru.

```bash
# 1. Masuk ke folder project
cd rakpilih

# 2. Buat dan aktifkan virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 3. Pasang dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi
python app.py
```

Buka http://127.0.0.1:5000 di browser.

Data olahan `data/books_clean.csv` sudah disertakan, jadi aplikasi langsung bisa dijalankan.
Untuk membuat ulang data dari sumber aslinya, ikuti langkah di `data/SUMBER_DATA.md`.

## Menjalankan pengujian

```bash
python -m pytest -v
```

Terdapat 11 skenario uji otomatis (TC-01 s.d. TC-11) di `tests/test_app.py`. Skenario TC-12
(tampilan layar 375 px) diuji manual dengan browser; bukti ada di `docs/screenshots/`.

## Struktur folder

```
rakpilih/
├── app.py                 # aplikasi Flask (route & filter template)
├── data_service.py        # pemuatan data, pencarian, filter, urutan, statistik
├── conftest.py            # penanda root untuk pytest
├── requirements.txt
├── README.md
├── data/
│   ├── books_clean.csv    # data olahan (CC BY-SA 4.0)
│   └── SUMBER_DATA.md     # sitasi, lisensi, langkah pemuatan data
├── scripts/
│   └── prepare_data.py    # pembersihan data mentah -> books_clean.csv
├── templates/             # base, index, katalog, detail, statistik, tentang, 404
├── static/
│   └── style.css
├── tests/
│   └── test_app.py        # skenario uji TC-01 s.d. TC-11
└── docs/
    └── screenshots/       # bukti tampilan halaman & fitur
```

## Catatan keamanan

Aplikasi tidak memakai API key, kata sandi, atau kredensial apa pun, dan tidak menyimpan data pribadi pengguna.
