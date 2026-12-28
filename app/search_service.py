"""Nạp mô hình đã lưu và trả lời truy vấn. Không huấn luyện gì ở đây."""
import re
import unicodedata

import joblib

from src import config
from src.features import rank, score, top_terms

SNIPPET_LENGTH = 300
WORD = re.compile(r"[^\W\d_]+")


def split_foreign_words(query):
    """Tách từ có chữ ngoài a-z (vd tiếng Việt có dấu) khỏi truy vấn.

    Nếu để nguyên, bước làm sạch sẽ chặt "chào" thành "ch", "o" và khớp bừa với từ vựng.
    """
    query = unicodedata.normalize("NFC", query)  # gộp dấu rời vào chữ cái
    foreign = [w for w in WORD.findall(query) if not w.isascii()]
    kept = WORD.sub(lambda m: m.group() if m.group().isascii() else " ", query)
    return kept, foreign


class SearchService:
    def __init__(self, model_file=config.MODEL_FILE):
        model = joblib.load(model_file)
        self.vectorizer = model["vectorizer"]
        self.matrix = model["matrix"]
        self.docs = model["docs"].reset_index(drop=True)
        self.categories = sorted(self.docs["category"].unique())
        # Tính một lần: get_feature_names_out() phải sắp xếp cả từ vựng, gọi lại rất chậm
        self.names = self.vectorizer.get_feature_names_out()

    def search(self, query, k, category=None):
        scores = score(self.vectorizer, self.matrix, query)
        if category:  # lọc theo chủ đề: tài liệu khác chủ đề bị đặt điểm 0
            scores = scores * (self.docs["category"] == category).to_numpy()
        results = []
        for position, i in enumerate(rank(scores, k), start=1):
            terms = top_terms(self.vectorizer, self.names, self.matrix, query, i)
            doc = self.docs.iloc[i]
            results.append({
                "rank": position, "doc_id": int(doc["doc_id"]),
                "score": round(float(scores[i]), 4), "category": doc["category"],
                "snippet": make_snippet(doc["text"], [t["term"] for t in terms]),
                "keywords": terms,
            })
        return results

    def document(self, doc_id):
        """Toàn văn một bài viết (đã làm sạch header, footer, trích dẫn), None nếu không có."""
        found = self.docs[self.docs["doc_id"] == doc_id]
        if found.empty:
            return None
        doc = found.iloc[0]
        return {"doc_id": doc_id, "category": doc["category"], "text": doc["text"]}

    def has_known_terms(self, query):
        return self.vectorizer.transform([query]).nnz > 0


def make_snippet(text, terms):
    """Cắt đoạn khoảng 300 ký tự quanh từ khóa đóng góp xuất hiện đầu tiên."""
    positions = [m.start() for t in terms
                 if (m := re.search(rf"\b{re.escape(t.split()[0])}\b", text, re.I))]
    start = max(min(positions, default=0) - 80, 0)
    piece = text[start:start + SNIPPET_LENGTH]
    return ("… " if start else "") + piece + (" …" if start + SNIPPET_LENGTH < len(text) else "")
