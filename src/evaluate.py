"""Đánh giá MỘT LẦN trên test (thí nghiệm 4) với cấu hình đã chọn ở validation."""
import json
import sys
import time

import joblib
import numpy as np
import pandas as pd

from app.search_service import SearchService
from src import config
from src.features import make_keyword_vectorizer, rank, score
from src.metrics import evaluate, summarize
from src.plots import grouped_barh, grouped_bars, heatmap

RESULT_FILE = config.REPORT_DIR / "test_results.json"


def confidence_interval(values, n=2000, seed=config.SEED):
    """Khoảng tin cậy 95% bằng bootstrap trên các truy vấn."""
    rng = np.random.default_rng(seed)
    means = rng.choice(np.asarray(values), size=(n, len(values))).mean(axis=1)
    return [float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))]


def time_full_search(queries, k=10, repeats=5):
    """Thời gian một lần tìm đầy đủ như API: xếp hạng + từ khóa đóng góp + đoạn trích."""
    service = SearchService(config.MODEL_FILE)
    times = []
    for query in queries["query"]:
        runs = []
        for _ in range(repeats):
            start = time.perf_counter()
            service.search(query, k)
            runs.append((time.perf_counter() - start) * 1000)
        times.append(np.median(runs))
    return {"mean": float(np.mean(times)), "p95": float(np.quantile(times, 0.95)), "k": k}


def worst_queries(table, vectorizer, matrix, doc_categories, n=8):
    """Các truy vấn kém nhất, kèm chủ đề hay bị nhầm sang và từ truy vấn mô hình nhận được."""
    rows = []
    for _, row in table.sort_values(["p@10", "rr"], kind="stable").head(n).iterrows():
        found = doc_categories[rank(score(vectorizer, matrix, row["query"]), 10)]
        wrong = found[found != row["category"]].value_counts()
        vector = vectorizer.transform([row["query"]])
        names = vectorizer.get_feature_names_out()
        order = np.argsort(-vector.data)
        rows.append({
            "n_matched": int((score(vectorizer, matrix, row["query"]) > 0).sum()),
            "out_of_vocab": [w for w in vectorizer.build_analyzer()(row["query"])
                             if " " not in w and w not in vectorizer.vocabulary_],
            "query_id": row["query_id"], "query": row["query"], "category": row["category"],
            "p@10": float(row["p@10"]), "rr": float(row["rr"]),
            "confused_with": {k: int(v) for k, v in wrong.head(2).items()},
            "query_weights": {str(names[vector.indices[i]]): round(float(vector.data[i]), 2)
                              for i in order},
        })
    return rows


def plot_results(results):
    """Vẽ biểu đồ test từ kết quả đã lưu (không đọc lại tập test)."""
    methods, labels = results["methods"], config.CATEGORIES
    grouped_bars(["P@5", "P@10", "MRR"],
                 {n: [s[m] for m in ("p@5", "p@10", "mrr")] for n, s in methods.items()},
                 "Kết quả cuối trên test", "test_compare.png")
    by_method = [("Keyword Overlap", "baseline_p@10_by_category"), ("TF-IDF", "p@10_by_category")]
    grouped_barh(labels, {n: [results[key][c] for c in labels] for n, key in by_method},
                 "P@10 theo chủ đề truy vấn (test, 4 truy vấn mỗi chủ đề)", "Precision@10",
                 "test_by_category.png")
    heatmap(np.array(results["confusion"]), labels,
            "Tỉ lệ chủ đề trong các bài TF-IDF trả về (mỗi hàng cộng bằng 1)",
            "test_confusion.png")


def main(force=False):
    if RESULT_FILE.exists() and not force:
        raise SystemExit("Test đã được đánh giá (reports/test_results.json). Không chạy lại "
                         "để chỉnh mô hình. Chỉ dùng --force khi tái lập từ đầu.")
    frame = pd.read_csv(config.PROCESSED_FILE).fillna({"text": ""})
    queries = pd.read_csv(config.QUERIES_FILE)
    queries = queries[queries["split"] == "test"]
    train = frame[frame["split"] == "train"]
    test = frame[frame["split"] == "test"].reset_index(drop=True)
    model = joblib.load(config.MODEL_FILE)

    methods = {"Keyword Overlap": make_keyword_vectorizer().fit(train["text"]),
               "TF-IDF": model["vectorizer"]}
    summary, tables = {}, {}
    for name, vectorizer in methods.items():
        matrix = vectorizer.transform(test["text"])
        tables[name] = evaluate(vectorizer, matrix, test["category"], queries, repeats=5)
        summary[name] = summarize(tables[name])
        summary[name]["p@10_ci95"] = confidence_interval(tables[name]["p@10"])

    # Ma trận lỗi: chủ đề của Top-10 theo chủ đề truy vấn (TF-IDF)
    vectorizer = model["vectorizer"]
    matrix = vectorizer.transform(test["text"])
    labels = config.CATEGORIES
    confusion = np.zeros((len(labels), len(labels)))
    for query in queries.itertuples():
        for i in rank(score(vectorizer, matrix, query.query), 10):
            confusion[labels.index(query.category), labels.index(test.at[i, "category"])] += 1
    confusion /= np.maximum(confusion.sum(axis=1, keepdims=True), 1)

    # Thời gian trên toàn bộ chỉ mục mà web sử dụng
    web = summarize(evaluate(vectorizer, model["matrix"], model["docs"]["category"],
                             queries, repeats=5))

    per_query = pd.concat([t.assign(method=n) for n, t in tables.items()])
    per_query.to_csv(config.REPORT_DIR / "test_per_query.csv", index=False)
    by_category = tables["TF-IDF"].groupby("category")["p@10"].mean().reindex(labels)
    base_by_category = (tables["Keyword Overlap"].groupby("category")["p@10"].mean()
                        .reindex(labels))
    # So sánh theo cặp: cùng truy vấn, TF-IDF trừ baseline
    diff = tables["TF-IDF"]["p@10"] - tables["Keyword Overlap"]["p@10"]
    paired = {"mean_diff_p@10": float(diff.mean()), "ci95": confidence_interval(diff),
              "tfidf_better": int((diff > 1e-9).sum()), "equal": int((diff.abs() <= 1e-9).sum()),
              "tfidf_worse": int((diff < -1e-9).sum())}

    results = {
        "n_queries": len(queries), "n_docs": len(test), "methods": summary,
        "p@10_by_category": by_category.to_dict(),
        "confusion": confusion.round(4).tolist(),
        "baseline_p@10_by_category": base_by_category.to_dict(),
        "paired": paired,
        "worst_queries": worst_queries(tables["TF-IDF"], vectorizer, matrix, test["category"]),
        "api_search_time_ms": time_full_search(queries),
        "web_index_time_ms": {"mean": web["time_ms_mean"], "p95": web["time_ms_p95"],
                              "n_docs": len(model["docs"])},
    }
    RESULT_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    plot_results(results)
    write_summary(results)
    print(RESULT_FILE.read_text(encoding="utf-8"))


def write_summary(results):
    """Ghi bảng kết quả và các truy vấn kém nhất (để dán vào báo cáo)."""
    lines = ["# Kết quả trên test (tự sinh bởi src/evaluate.py)", "",
             f"{results['n_queries']} truy vấn, {results['n_docs']} bài.", "",
             "| Phương pháp | P@5 | P@10 | KTC 95% của P@10 | MRR | Xếp hạng TB (ms) |",
             "|---|---|---|---|---|---|"]
    lines += [f"| {n} | {s['p@5']:.3f} | {s['p@10']:.3f} | {s['p@10_ci95'][0]:.3f} – "
              f"{s['p@10_ci95'][1]:.3f} | {s['mrr']:.3f} | {s['time_ms_mean']:.2f} |"
              for n, s in results["methods"].items()]
    pair, api = results["paired"], results["api_search_time_ms"]
    lines += ["", f"TF-IDF trừ baseline (P@10, theo cặp truy vấn): {pair['mean_diff_p@10']:+.3f}, "
              f"KTC 95% {pair['ci95'][0]:+.3f} đến {pair['ci95'][1]:+.3f}; tốt hơn "
              f"{pair['tfidf_better']}, bằng {pair['equal']}, kém hơn {pair['tfidf_worse']} truy vấn.",
              "", f"Một lần tìm đầy đủ trên chỉ mục web (k={api['k']}): trung bình "
              f"{api['mean']:.1f} ms, p95 {api['p95']:.1f} ms.",
              "", "## Truy vấn TF-IDF kém nhất", "",
              "| Truy vấn | Chủ đề | P@10 | Số bài có điểm > 0 | Từ ngoài từ vựng |",
              "|---|---|---|---|---|"]
    lines += [f"| {r['query']} | {r['category']} | {r['p@10']:.1f} | {r['n_matched']} | "
              f"{', '.join(r['out_of_vocab']) or '-'} |" for r in results["worst_queries"]]
    (config.REPORT_DIR / "test_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if "--plots" in sys.argv:
        plot_results(json.loads(RESULT_FILE.read_text(encoding="utf-8")))
    else:
        main(force="--force" in sys.argv)
