"""Huấn luyện offline: chạy thí nghiệm 1-3 trên VALIDATION, chọn cấu hình, lưu mô hình.

Vectorizer chỉ fit trên train. Tập test không được đọc trong tệp này.
"""
import itertools
import json
import platform
import sys

import joblib
import pandas as pd
import sklearn
from sklearn.model_selection import train_test_split

from src import config
from src.features import make_keyword_vectorizer, make_tfidf_vectorizer
from src.metrics import evaluate, summarize
from src.plots import grouped_bars, line_chart
from src.preprocess import display_text

METRICS = ["p@5", "p@10", "mrr"]
VALIDATION_FILE = config.REPORT_DIR / "validation_results.json"


def run(vectorizer, train_docs, eval_docs, queries, repeats=1):
    """Fit trên train, biến đổi kho eval, đánh giá bằng bộ truy vấn."""
    vectorizer.fit(train_docs["text"])
    matrix = vectorizer.transform(eval_docs["text"])
    result = summarize(evaluate(vectorizer, matrix, eval_docs["category"], queries, repeats))
    result["vocab_size"] = len(vectorizer.vocabulary_)
    return result


def best_row(table):
    """Cao nhất theo P@10, rồi MRR, rồi từ vựng nhỏ hơn."""
    return table.sort_values([config.SELECT_METRIC, "mrr", "vocab_size"],
                             ascending=[False, False, True]).iloc[0]


def plot_results(results):
    """Vẽ biểu đồ TN1-TN3 từ kết quả đã lưu (không cần huấn luyện lại)."""
    for key, name, title in [("exp1", "exp1.png", "TN1: Keyword Overlap và TF-IDF (validation)"),
                             ("exp2", "exp2.png", "TN2: Unigram và (1,2)-gram (validation)")]:
        data = results[key]
        grouped_bars(["P@5", "P@10", "MRR"],
                     {k: [v[m] for m in METRICS] for k, v in data.items()}, title, name)
    for param in ("min_df", "max_df", "max_features"):
        rows = [r for r in results["ablation"] if r["param"] == param]
        line_chart([r["value"] for r in rows], [r["p@10"] for r in rows],
                   f"TN3: ảnh hưởng của {param}", param, f"exp3_{param}.png")


def main():
    frame = pd.read_csv(config.PROCESSED_FILE).fillna({"text": ""})
    queries = pd.read_csv(config.QUERIES_FILE)
    val_queries = queries[queries["split"] == "val"]
    train = frame[frame["split"] == "train"]
    val = frame[frame["split"] == "val"]
    config.REPORT_DIR.mkdir(exist_ok=True)

    # Thí nghiệm 3 (lưới đầy đủ, gồm cả n-gram) -> cũng là nơi chọn cấu hình
    rows = []
    grid = itertools.product(config.NGRAM_VALUES, config.MIN_DF_VALUES,
                             config.MAX_DF_VALUES, config.MAX_FEATURES_VALUES)
    for ngram, min_df, max_df, max_features in grid:
        params = dict(ngram_range=ngram, min_df=min_df, max_df=max_df,
                      max_features=max_features)
        result = run(make_tfidf_vectorizer(**params), train, val, val_queries)
        rows.append({"ngram": f"{ngram[0]},{ngram[1]}", "min_df": min_df, "max_df": max_df,
                     "max_features": max_features or 0, **result})
    table = pd.DataFrame(rows)
    table.to_csv(config.REPORT_DIR / "exp3_grid_validation.csv", index=False)

    best = best_row(table)
    params = {
        "ngram_range": [int(x) for x in best["ngram"].split(",")],
        "min_df": int(best["min_df"]), "max_df": float(best["max_df"]),
        "max_features": int(best["max_features"]) or None,
    }

    # Thí nghiệm 1: Keyword Overlap và TF-IDF (cấu hình đã chọn)
    exp1 = {
        "Keyword Overlap": run(make_keyword_vectorizer(), train, val, val_queries, 5),
        "TF-IDF": run(make_tfidf_vectorizer(**params), train, val, val_queries, 5),
    }
    # Thí nghiệm 2: unigram và (1,2)-gram, các tham số khác giữ cố định
    exp2 = {name: run(make_tfidf_vectorizer(**{**config.REFERENCE, "ngram_range": ngram}),
                      train, val, val_queries, 5)
            for name, ngram in [("Unigram", (1, 1)), ("Unigram + bigram", (1, 2))]}

    # Thí nghiệm 3: mỗi biểu đồ chỉ thay đổi một tham số quanh cấu hình tham chiếu
    ablation = []
    for key, values in [("min_df", config.MIN_DF_VALUES), ("max_df", config.MAX_DF_VALUES),
                        ("max_features", config.MAX_FEATURES_VALUES)]:
        for value in values:
            result = run(make_tfidf_vectorizer(**{**config.REFERENCE, key: value}),
                         train, val, val_queries, 5)
            label = value if value is not None else "tất cả"
            ablation.append({"param": key, "value": label, **result})

    # Độ biến thiên qua 5 seed chia train/validation (test được giữ nguyên, không dùng)
    pool = frame[frame["split"] != "test"]
    seed_scores = []
    for seed in range(5):
        part_train, part_val = train_test_split(
            pool, test_size=len(val), stratify=pool["category"], random_state=seed)
        seed_scores.append(run(make_tfidf_vectorizer(**params), part_train, part_val,
                               val_queries)["p@10"])

    # Lưu mô hình: vectorizer fit trên train; chỉ mục tìm kiếm gồm toàn bộ bài viết
    vectorizer = make_tfidf_vectorizer(**params).fit(train["text"])
    docs = frame[["doc_id", "category", "split"]].copy()
    docs["text"] = frame["text"].map(display_text)
    config.MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump({"vectorizer": vectorizer, "matrix": vectorizer.transform(frame["text"]),
                 "docs": docs}, config.MODEL_FILE, compress=3)

    summary = {
        "params": params, "sublinear_tf": True, "stop_words": "english",
        "seed": config.SEED, "vocab_size": len(vectorizer.vocabulary_),
        "n_train": len(train), "n_index": len(frame), "categories": config.CATEGORIES,
        "versions": {"python": platform.python_version(), "sklearn": sklearn.__version__},
    }
    config.CONFIG_FILE.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    results = {"n_queries": len(val_queries), "exp1": exp1, "exp2": exp2,
               "ablation": ablation, "seed_p@10": seed_scores, "n_configs": len(table)}
    VALIDATION_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2),
                               encoding="utf-8")
    plot_results(results)
    print("Cấu hình được chọn:", params)
    for name, result in {**exp1, **exp2}.items():
        print(f"{name:18s}", {k: round(v, 4) for k, v in result.items()})


if __name__ == "__main__":
    if "--plots" in sys.argv:
        plot_results(json.loads(VALIDATION_FILE.read_text(encoding="utf-8")))
    else:
        main()
