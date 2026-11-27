"""Skenario uji RakPilih. Jalankan: python -m pytest -v

Setiap test diberi kode TC-xx dan dikaitkan ke kebutuhan (FR/NFR) di SRS.
"""
import re
import time

import pytest

from app import create_app
from data_service import BookRepository, Query


@pytest.fixture(scope="module")
def repo():
    return BookRepository()


@pytest.fixture(scope="module")
def client(repo):
    app = create_app(repo)
    app.config["TESTING"] = True
    return app.test_client()


def rows(html: str) -> int:
    return len(re.findall(r'href="/buku/\d+"', html))


def test_tc01_halaman_utama_dan_navigasi(client):
    """TC-01 (FR-01, NFR-01): halaman utama tampil dengan navigasi & ringkasan data."""
    r = client.get("/")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    for menu in ["Beranda", "Katalog", "Statistik", "Tentang Data"]:
        assert menu in html
    assert "10.000" in html  # jumlah buku pada ringkasan


def test_tc02_katalog_menampilkan_data_dinamis(client):
    """TC-02 (FR-01): katalog menampilkan 20 buku per halaman dari CSV."""
    r = client.get("/katalog")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert rows(html) == 20
    assert "dari <strong>10.000</strong> buku" in html


def test_tc03_pencarian_judul_atau_penulis(client, repo):
    """TC-03 (FR-02): pencarian 'tolkien' mengembalikan buku yang penulisnya Tolkien."""
    page = repo.search(Query(q="tolkien"))
    assert page.total > 0
    assert all("tolkien" in (b["title"] + b["authors"]).lower() for b in page.items)
    html = client.get("/katalog?q=tolkien").get_data(as_text=True)
    assert "The Hobbit" in html


def test_tc04_filter_genre_dan_rating(repo):
    """TC-04 (FR-03): filter genre Fantasi + rating minimal 4,25 hanya berisi buku yang sesuai."""
    page = repo.search(Query(genre="Fantasi", min_rating=4.25))
    assert page.total > 0
    assert all(b["genre"] == "Fantasi" and b["average_rating"] >= 4.25 for b in page.items)


def test_tc05_pengurutan_rating(repo):
    """TC-05 (FR-04): urutan 'rating' tersusun menurun berdasarkan average_rating."""
    page = repo.search(Query(sort="rating"))
    ratings = [b["average_rating"] for b in page.items]
    assert ratings == sorted(ratings, reverse=True)


def test_tc06_detail_buku(client):
    """TC-06 (FR-05): detail buku menampilkan info, distribusi rating, dan buku serupa."""
    r = client.get("/buku/2")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "Harry Potter and the Sorcerer" in html
    assert "Distribusi rating" in html
    assert "Buku serupa" in html


def test_tc07_statistik(client, repo):
    """TC-07 (FR-06): halaman statistik menampilkan jumlah buku per genre yang totalnya 10.000."""
    r = client.get("/statistik")
    assert r.status_code == 200
    assert sum(g["jumlah"] for g in repo.genre_stats()) == 10000


def test_tc08_hasil_kosong(client):
    """TC-08 (FR-07): kata kunci yang tidak ada menampilkan pesan informatif, bukan error."""
    r = client.get("/katalog?q=zzzxxyyqq")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "Buku tidak ditemukan" in html


def test_tc09_input_tidak_valid(client):
    """TC-09 (NFR-04): parameter tidak valid & ID tidak ada tidak menyebabkan error 500."""
    assert client.get("/katalog?page=-5&min_rating=abc&sort=xyz").status_code == 200
    assert client.get("/katalog?page=99999").status_code == 200
    assert client.get("/buku/999999").status_code == 404


def test_tc10_xss_di_escape(client):
    """TC-10 (NFR-03): input pencarian berisi tag script ditampilkan sebagai teks (di-escape)."""
    html = client.get("/katalog?q=<script>alert(1)</script>").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_tc11_waktu_respons(client):
    """TC-11 (NFR-02): pencarian + filter + urut merespons < 1 detik di server lokal."""
    start = time.perf_counter()
    r = client.get("/katalog?q=the&genre=Fantasi&min_rating=4&sort=populer")
    elapsed = time.perf_counter() - start
    assert r.status_code == 200
    assert elapsed < 1.0, f"respons {elapsed:.3f} s"
