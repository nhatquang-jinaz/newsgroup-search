"""Ứng dụng Flask: 3 màn hình và API GET /api/search?q=&k=&category=, GET /api/doc/<doc_id>"""
import json
import logging
import time

from flask import Flask, jsonify, render_template, request, send_from_directory
from werkzeug.exceptions import HTTPException

from app.search_service import SearchService, split_foreign_words
from src import config

MAX_QUERY_LENGTH = 2000
DEFAULT_K, MAX_K = 10, 50


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def create_app(model_file=config.MODEL_FILE):
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.logger.setLevel(logging.INFO)
    # Nạp mô hình MỘT lần khi khởi động
    service = SearchService(model_file) if model_file.exists() else None

    def error(message, status):
        return jsonify({"error": message}), status

    @app.get("/")
    def home():
        return render_template("index.html", max_length=MAX_QUERY_LENGTH,
                               categories=config.CATEGORIES,
                               data=read_json(config.REPORT_DIR / "data_quality.json"))

    @app.get("/search")
    def search_page():
        return render_template("search.html", max_k=MAX_K, default_k=DEFAULT_K,
                               max_length=MAX_QUERY_LENGTH,
                               categories=service.categories if service else [])

    @app.get("/dashboard")
    def dashboard():
        return render_template(
            "dashboard.html",
            test=read_json(config.REPORT_DIR / "test_results.json"),
            validation=read_json(config.REPORT_DIR / "validation_results.json"),
            data=read_json(config.REPORT_DIR / "data_quality.json"),
            model=read_json(config.CONFIG_FILE))

    @app.get("/figures/<path:name>")
    def figures(name):
        return send_from_directory(config.FIGURE_DIR, name)

    @app.get("/api/search")
    def api_search():
        start = time.perf_counter()
        if service is None:
            return error("Chưa có mô hình. Hãy chạy: python run_pipeline.py", 503)

        query = request.args.get("q", "").strip()
        if not query:
            return error("Thiếu tham số q (nội dung cần tìm).", 400)
        if len(query) > MAX_QUERY_LENGTH:
            return error(f"q dài quá {MAX_QUERY_LENGTH} ký tự.", 400)

        raw_k = request.args.get("k", str(DEFAULT_K))
        if not (raw_k.isascii() and raw_k.isdigit() and len(raw_k) <= 3
                and 1 <= int(raw_k) <= MAX_K):
            return error(f"k phải là số nguyên từ 1 đến {MAX_K}.", 400)

        category = request.args.get("category", "")
        if category and category not in service.categories:
            return error("category không hợp lệ.", 400)

        usable, ignored = split_foreign_words(query)
        results = service.search(usable, int(raw_k), category or None)
        notes = []
        if ignored:
            notes.append(f"Đã bỏ qua từ không phải tiếng Anh: {', '.join(ignored[:10])}.")
        if not service.has_known_terms(usable):
            notes.append("Truy vấn nằm ngoài miền: không có từ nào thuộc từ vựng của mô hình "
                         "(dữ liệu là tiếng Anh).")
        elif not results:
            notes.append("Không có bài viết phù hợp.")
        message = " ".join(notes) or None
        took_ms = round((time.perf_counter() - start) * 1000, 2)
        app.logger.info("search length=%d k=%s category=%s results=%d took_ms=%s",
                        len(query), raw_k, category or "-", len(results), took_ms)
        return jsonify({"query": query, "k": int(raw_k), "category": category or None,
                        "count": len(results), "took_ms": took_ms, "message": message,
                        "ignored_words": ignored,
                        "results": results})

    @app.get("/api/doc/<int:doc_id>")
    def api_doc(doc_id):
        if service is None:
            return error("Chưa có mô hình. Hãy chạy: python run_pipeline.py", 503)
        doc = service.document(doc_id)
        if doc is None:
            return error("Không có bài viết này.", 404)
        return jsonify(doc)

    @app.errorhandler(Exception)
    def handle_error(exception):
        if isinstance(exception, HTTPException):
            if request.path.startswith("/api/"):
                return error(exception.description, exception.code)
            return exception
        app.logger.exception("Lỗi không mong đợi")
        return error("Lỗi máy chủ.", 500)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
