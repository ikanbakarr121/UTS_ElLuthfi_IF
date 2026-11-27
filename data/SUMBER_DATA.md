# Sumber Data

- **Nama dataset:** goodbooks-10k
- **Pembuat:** Zygmunt Zając
- **URL:** https://github.com/zygmuntz/goodbooks-10k
- **Asal data:** metadata dan rating publik Goodreads (snapshot sekitar 2017)
- **Lisensi:** Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0),
  https://creativecommons.org/licenses/by-sa/4.0/

## Berkas yang dipakai

| Berkas | Baris | Kegunaan |
|---|---|---|
| books.csv | 10.000 | judul, penulis, tahun, bahasa, rating, distribusi rating |
| book_tags.csv | 999.912 | tag/shelf pengguna per buku (untuk menentukan genre) |
| tags.csv | 34.252 | nama tag |

## Data olahan

`data/books_clean.csv` (10.000 baris, 16 kolom) dihasilkan oleh `scripts/prepare_data.py`.
Karena turunan dari data CC BY-SA 4.0, berkas ini juga dibagikan dengan lisensi CC BY-SA 4.0.

Perubahan yang dilakukan:
1. Memilih kolom yang relevan dan memberi nama baru (`original_publication_year` → `year`, dst.).
2. Menyatukan kode bahasa (eng, en-US, en-GB, en-CA → Inggris); kode kosong → "Tidak diketahui".
3. Menentukan genre utama dari tag dengan jumlah penandaan terbesar (pemetaan tag → genre ada di skrip).
4. Menghitung skor rekomendasi (weighted rating):
   `score = v/(v+m)·R + m/(v+m)·C`, dengan R = rata-rata rating buku, v = jumlah penilai,
   C = rata-rata rating seluruh buku, m = median jumlah penilai.

## Langkah memuat ulang data mentah

```bash
mkdir -p data/raw
curl -L -o data/raw/books.csv     https://raw.githubusercontent.com/zygmuntz/goodbooks-10k/master/books.csv
curl -L -o data/raw/book_tags.csv https://raw.githubusercontent.com/zygmuntz/goodbooks-10k/master/book_tags.csv
curl -L -o data/raw/tags.csv      https://raw.githubusercontent.com/zygmuntz/goodbooks-10k/master/tags.csv
python scripts/prepare_data.py
```
