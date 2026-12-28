"""Hai phương pháp xếp hạng: baseline đếm từ khóa trùng và TF-IDF + cosine."""
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from src.preprocess import clean_text


def make_keyword_vectorizer():
    # binary=True: mỗi từ chỉ tính 1 lần -> điểm = số từ khóa (khác nhau) trùng khớp
    return CountVectorizer(preprocessor=clean_text, stop_words="english", binary=True)


def make_tfidf_vectorizer(ngram_range=(1, 1), min_df=1, max_df=1.0, max_features=None):
    # sublinear_tf: tf -> 1 + ln(tf), giảm ảnh hưởng của từ lặp nhiều trong một bài.
    # norm="l2" (mặc định): tích vô hướng của hai vector chính là cosine similarity.
    return TfidfVectorizer(
        preprocessor=clean_text, stop_words="english", sublinear_tf=True,
        ngram_range=tuple(ngram_range), min_df=min_df, max_df=max_df,
        max_features=max_features)


def score(vectorizer, matrix, query):
    """Điểm của mọi tài liệu trong `matrix` đối với truy vấn."""
    query_vector = vectorizer.transform([query])
    return (matrix @ query_vector.T).toarray().ravel()


def rank(scores, k=None):
    """Chỉ số tài liệu theo điểm giảm dần, bỏ tài liệu điểm 0."""
    order = np.argsort(-scores, kind="stable")
    order = order[scores[order] > 0]
    return order[:k]


def top_terms(vectorizer, names, matrix, query, doc_index, n=5):
    """Từ khóa đóng góp: cosine = tổng (trọng số truy vấn x trọng số tài liệu)."""
    product = matrix[doc_index].multiply(vectorizer.transform([query])).tocsr()
    order = np.argsort(-product.data)[:n]
    return [{"term": str(names[product.indices[i]]),
             "contribution": round(float(product.data[i]), 4)} for i in order]
