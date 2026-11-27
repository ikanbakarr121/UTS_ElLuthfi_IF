"""Membersihkan dataset goodbooks-10k menjadi data/books_clean.csv.

Sumber: https://github.com/zygmuntz/goodbooks-10k (CC BY-SA 4.0)
Letakkan books.csv, book_tags.csv, dan tags.csv di folder data/raw/,
lalu jalankan:  python scripts/prepare_data.py
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
OUT = BASE / "data" / "books_clean.csv"

# Tag Goodreads -> genre (Bahasa Indonesia)
GENRE_MAP = {
    "fantasy": "Fantasi",
    "science-fiction": "Fiksi Ilmiah", "sci-fi": "Fiksi Ilmiah",
    "romance": "Romansa",
    "mystery": "Misteri",
    "thriller": "Thriller",
    "horror": "Horor",
    "historical-fiction": "Fiksi Sejarah",
    "classics": "Klasik",
    "young-adult": "Remaja",
    "childrens": "Anak-anak", "children": "Anak-anak",
    "biography": "Biografi & Memoar", "memoir": "Biografi & Memoar",
    "autobiography": "Biografi & Memoar",
    "self-help": "Pengembangan Diri",
    "business": "Bisnis",
    "science": "Sains",
    "history": "Sejarah",
    "philosophy": "Filsafat",
    "psychology": "Psikologi",
    "poetry": "Puisi",
    "graphic-novels": "Komik & Novel Grafis", "comics": "Komik & Novel Grafis",
    "manga": "Komik & Novel Grafis",
    "humor": "Humor",
    "religion": "Agama", "christian": "Agama",
}

LANG_MAP = {
    "eng": "Inggris", "en-US": "Inggris", "en-GB": "Inggris", "en-CA": "Inggris", "en": "Inggris",
    "ind": "Indonesia", "ara": "Arab", "fre": "Prancis", "spa": "Spanyol",
    "ger": "Jerman", "jpn": "Jepang",
}


def main_genre(book_tags: pd.DataFrame, tags: pd.DataFrame) -> pd.Series:
    """Genre utama = genre dengan jumlah penandaan (tag count) terbesar."""
    merged = book_tags.merge(tags, on="tag_id")
    merged = merged[merged["tag_name"].isin(GENRE_MAP)]
    merged["genre"] = merged["tag_name"].map(GENRE_MAP)
    per_genre = merged.groupby(["goodreads_book_id", "genre"])["count"].sum().reset_index()
    best = per_genre.sort_values("count", ascending=False).drop_duplicates("goodreads_book_id")
    return best.set_index("goodreads_book_id")["genre"]


def main() -> None:
    books = pd.read_csv(RAW / "books.csv")
    book_tags = pd.read_csv(RAW / "book_tags.csv")
    tags = pd.read_csv(RAW / "tags.csv")

    genres = main_genre(book_tags, tags)

    clean = pd.DataFrame({
        "book_id": books["book_id"],
        "goodreads_book_id": books["goodreads_book_id"],
        "title": books["title"].str.strip(),
        "authors": books["authors"].str.strip(),
        "year": books["original_publication_year"].round().astype("Int64"),
        "language": books["language_code"].map(LANG_MAP).fillna(
            books["language_code"].apply(lambda x: "Tidak diketahui" if pd.isna(x) else "Lainnya")),
        "genre": books["goodreads_book_id"].map(genres).fillna("Lainnya"),
        "average_rating": books["average_rating"],
        "ratings_count": books["ratings_count"],
        "ratings_1": books["ratings_1"], "ratings_2": books["ratings_2"],
        "ratings_3": books["ratings_3"], "ratings_4": books["ratings_4"],
        "ratings_5": books["ratings_5"],
    })

    # Skor rekomendasi (weighted rating, rumus Bayesian ala IMDb):
    # WR = v/(v+m)*R + m/(v+m)*C
    C = clean["average_rating"].mean()
    m = clean["ratings_count"].quantile(0.50)
    v = clean["ratings_count"]
    R = clean["average_rating"]
    clean["score"] = (v / (v + m) * R + m / (v + m) * C).round(4)

    clean = clean.dropna(subset=["title", "authors"])
    clean.to_csv(OUT, index=False)
    print(f"Tersimpan {len(clean)} buku ke {OUT}")
    print(clean["genre"].value_counts().to_string())


if __name__ == "__main__":
    main()
