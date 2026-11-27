"""RakPilih — prototipe website katalog & rekomendasi buku populer (Flask)."""
from flask import Flask, abort, render_template, request

from data_service import SORT_OPTIONS, BookRepository, parse_query


def create_app(repo: BookRepository | None = None) -> Flask:
    app = Flask(__name__)
    repo = repo or BookRepository()

    @app.template_filter("tahun")
    def tahun(value):
        """Tampilkan tahun; tahun negatif berarti Sebelum Masehi."""
        try:
            y = int(value)
        except (TypeError, ValueError):
            return "-"
        return f"{abs(y)} SM" if y < 0 else str(y)

    @app.template_filter("ribuan")
    def ribuan(value):
        try:
            return f"{int(value):,}".replace(",", ".")
        except (TypeError, ValueError):
            return "-"

    @app.template_filter("koma")
    def koma(value, digits=2):
        try:
            return f"{float(value):.{digits}f}".replace(".", ",")
        except (TypeError, ValueError):
            return "-"

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            summary=repo.summary(),
            top_books=repo.top(8),
            genres=repo.genres(),
        )

    @app.route("/katalog")
    def katalog():
        query = parse_query(request.args)
        result = repo.search(query)
        return render_template(
            "katalog.html",
            query=query,
            result=result,
            genres=repo.genres(),
            languages=repo.languages(),
            sort_options=SORT_OPTIONS,
        )

    @app.route("/buku/<int:book_id>")
    def detail(book_id: int):
        book = repo.get(book_id)
        if book is None:
            abort(404)
        return render_template("detail.html", book=book)

    @app.route("/statistik")
    def statistik():
        return render_template(
            "statistik.html",
            summary=repo.summary(),
            genre_stats=repo.genre_stats(),
            buckets=repo.rating_buckets(),
        )

    @app.route("/tentang")
    def tentang():
        return render_template("tentang.html", summary=repo.summary())

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("404.html"), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False, port=5000)
