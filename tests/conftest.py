"""Mô hình tí hon tạo từ dữ liệu giả, để kiểm thử chạy được mà không cần tải dữ liệu."""
import joblib
import pandas as pd
import pytest

from app.app import create_app
from src.features import make_tfidf_vectorizer
from src.preprocess import display_text

DOCS = [
    ("sci.space", "The space shuttle launch was delayed by NASA. Contact john@example.com"),
    ("sci.space", "A satellite in orbit sends telescope images of planets."),
    ("rec.autos", "My car engine makes noise and the brake pads are worn."),
    ("rec.autos", "Buying a used car from a dealer <script>alert(1)</script>"),
]


@pytest.fixture
def client(tmp_path):
    frame = pd.DataFrame(DOCS, columns=["category", "text"])
    frame["doc_id"] = range(len(frame))
    vectorizer = make_tfidf_vectorizer().fit(frame["text"])
    matrix = vectorizer.transform(frame["text"])
    frame["text"] = frame["text"].map(display_text)
    path = tmp_path / "model.joblib"
    joblib.dump({"vectorizer": vectorizer, "matrix": matrix, "docs": frame}, path)
    return create_app(path).test_client()
