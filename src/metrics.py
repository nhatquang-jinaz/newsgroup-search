"""Precision@K, MRR, thời gian phản hồi. Bài "liên quan" = cùng chủ đề với truy vấn."""
import time

import numpy as np
import pandas as pd

from src.features import rank, score


def precision_at_k(relevant, k):
    """`relevant`: danh sách True/False theo thứ hạng. Thiếu kết quả tính là sai."""
    return sum(relevant[:k]) / k


def reciprocal_rank(relevant):
    for position, is_relevant in enumerate(relevant, start=1):
        if is_relevant:
            return 1 / position
    return 0.0


def evaluate(vectorizer, matrix, doc_categories, queries, repeats=1):
    """Trả về bảng kết quả từng truy vấn. Nhãn chủ đề chỉ dùng ở đây."""
    doc_categories = np.asarray(doc_categories)
    rows = []
    for query in queries.itertuples():
        times = []
        for _ in range(repeats):
            start = time.perf_counter()
            order = rank(score(vectorizer, matrix, query.query))
            times.append((time.perf_counter() - start) * 1000)
        relevant = list(doc_categories[order] == query.category)
        rows.append({
            "query_id": query.query_id, "category": query.category, "query": query.query,
            "p@5": precision_at_k(relevant, 5), "p@10": precision_at_k(relevant, 10),
            "rr": reciprocal_rank(relevant), "time_ms": float(np.median(times)),
        })
    return pd.DataFrame(rows)


def summarize(results):
    return {
        "p@5": float(results["p@5"].mean()), "p@10": float(results["p@10"].mean()),
        "mrr": float(results["rr"].mean()), "time_ms_mean": float(results["time_ms"].mean()),
        "time_ms_p95": float(results["time_ms"].quantile(0.95)),
    }
