"""Lapisan data: memuat CSV dan menyediakan pencarian, filter, urutan, dan statistik.

Logika data dipisahkan dari route Flask agar mudah diuji dan dirawat (NFR-05).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).resolve().parent / "data" / "books_clean.csv"
PER_PAGE = 20

# Pilihan pengurutan: kunci -> (kolom, ascending, label)
SORT_OPTIONS = {
    "rekomendasi": ("score", False, "Rekomendasi (skor tertimbang)"),
    "rating": ("average_rating", False, "Rating tertinggi"),
    "populer": ("ratings_count", False, "Paling banyak dinilai"),
    "terbaru": ("year", False, "Tahun terbit terbaru"),
    "terlama": ("year", True, "Tahun terbit terlama"),
    "judul": ("title", True, "Judul (A-Z)"),
}
DEFAULT_SORT = "rekomendasi"


@dataclass
class Query:
    q: str = ""
    genre: str = ""
    language: str = ""
    min_rating: float = 0.0
    sort: str = DEFAULT_SORT
    page: int = 1


@dataclass
class Page:
    items: list[dict]
    total: int
    page: int
    pages: int


def _to_float(value, default=0.0, lo=0.0, hi=5.0) -> float:
    try:
        f = float(value)
    except (TypeError, ValueError):
        return default
    if math.isnan(f):
        return default
    return min(max(f, lo), hi)


def _to_int(value, default=1, lo=1) -> int:
    try:
        i = int(value)
    except (TypeError, ValueError):
        return default
    return max(i, lo)


def parse_query(args) -> Query:
    """Ubah parameter URL menjadi Query yang aman (NFR-04: input tidak valid tidak membuat error)."""
    sort = args.get("sort", DEFAULT_SORT)
    if sort not in SORT_OPTIONS:
        sort = DEFAULT_SORT
    return Query(
        q=(args.get("q") or "").strip()[:100],
        genre=(args.get("genre") or "").strip(),
        language=(args.get("language") or "").strip(),
        min_rating=_to_float(args.get("min_rating"), 0.0),
        sort=sort,
        page=_to_int(args.get("page"), 1),
    )


class BookRepository:
    def __init__(self, path: Path = DATA_FILE):
        df = pd.read_csv(path)
        df["year"] = df["year"].astype("Int64")
        self.df = df

    # ---------- daftar & pencarian ----------
    def genres(self) -> list[str]:
        g = sorted(self.df["genre"].unique())
        if "Lainnya" in g:
            g.remove("Lainnya")
            g.append("Lainnya")
        return g

    def languages(self) -> list[str]:
        return self.df["language"].value_counts().index.tolist()

    def search(self, query: Query) -> Page:
        df = self.df
        if query.q:
            mask = df["title"].str.contains(query.q, case=False, regex=False) | \
                df["authors"].str.contains(query.q, case=False, regex=False)
            df = df[mask]
        if query.genre:
            df = df[df["genre"] == query.genre]
        if query.language:
            df = df[df["language"] == query.language]
        if query.min_rating > 0:
            df = df[df["average_rating"] >= query.min_rating]

        col, asc, _ = SORT_OPTIONS[query.sort]
        df = df.sort_values(col, ascending=asc, na_position="last", kind="mergesort")

        total = len(df)
        pages = max(1, math.ceil(total / PER_PAGE))
        page = min(query.page, pages)
        start = (page - 1) * PER_PAGE
        items = df.iloc[start:start + PER_PAGE].to_dict("records")
        return Page(items=items, total=total, page=page, pages=pages)

    # ---------- detail ----------
    def get(self, book_id: int) -> dict | None:
        row = self.df[self.df["book_id"] == book_id]
        if row.empty:
            return None
        book = row.iloc[0].to_dict()
        counts = [int(book[f"ratings_{i}"]) for i in range(1, 6)]
        total = sum(counts) or 1
        book["distribution"] = [
            {"star": i, "count": c, "pct": round(c * 100 / total, 1)}
            for i, c in zip(range(5, 0, -1), reversed(counts))
        ]
        book["similar"] = (
            self.df[(self.df["genre"] == book["genre"]) & (self.df["book_id"] != book_id)]
            .sort_values("score", ascending=False).head(5).to_dict("records")
        )
        return book

    # ---------- statistik ----------
    def summary(self) -> dict:
        df = self.df
        return {
            "total_books": len(df),
            "total_authors": df["authors"].str.split(",").explode().str.strip().nunique(),
            "total_genres": df["genre"].nunique(),
            "avg_rating": round(df["average_rating"].mean(), 2),
            "total_ratings": int(df["ratings_count"].sum()),
        }

    def genre_stats(self) -> list[dict]:
        g = self.df.groupby("genre").agg(
            jumlah=("book_id", "count"),
            rata_rating=("average_rating", "mean"),
            total_penilaian=("ratings_count", "sum"),
        ).reset_index().sort_values("jumlah", ascending=False)
        g["rata_rating"] = g["rata_rating"].round(2)
        mx = g["jumlah"].max()
        g["bar"] = (g["jumlah"] * 100 / mx).round(1)
        return g.to_dict("records")

    def rating_buckets(self) -> list[dict]:
        bins = [0, 3.5, 3.75, 4.0, 4.25, 4.5, 5.01]
        labels = ["< 3,50", "3,50–3,74", "3,75–3,99", "4,00–4,24", "4,25–4,49", "≥ 4,50"]
        cut = pd.cut(self.df["average_rating"], bins=bins, labels=labels, right=False)
        counts = cut.value_counts().reindex(labels).fillna(0).astype(int)
        mx = counts.max() or 1
        return [{"label": k, "jumlah": int(v), "bar": round(v * 100 / mx, 1)} for k, v in counts.items()]

    def top(self, n: int = 8, genre: str | None = None) -> list[dict]:
        df = self.df if not genre else self.df[self.df["genre"] == genre]
        return df.sort_values("score", ascending=False).head(n).to_dict("records")
