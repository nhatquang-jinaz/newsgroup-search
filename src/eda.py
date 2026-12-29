"""Kiểm tra chất lượng, loại dòng lỗi, chia train/validation/test và vẽ biểu đồ EDA."""
import hashlib
import json
from datetime import date

import pandas as pd
from sklearn.datasets import _twenty_newsgroups
from sklearn.model_selection import train_test_split

from src import config
from src.data import load_raw, pkz_path
from src.plots import bar_chart, histogram
from src.preprocess import clean_text


def clean_frame(raw):
    """Trả về (bài giữ lại, bài bị loại kèm lý do). Loại trùng TRƯỚC khi chia tập."""
    frame = raw.copy()
    frame["clean"] = frame["text"].fillna("").map(clean_text)
    frame["n_tokens"] = frame["clean"].str.split().str.len()

    reason = pd.Series("", index=frame.index)
    reason[frame["n_tokens"] < config.MIN_TOKENS] = "quá ngắn hoặc rỗng"
    duplicated = frame["clean"].duplicated(keep="first") & (reason == "")
    reason[duplicated] = "trùng nội dung"

    removed = frame[reason != ""][["source_file", "category", "n_tokens"]].assign(
        reason=reason[reason != ""])
    # Xáo trộn (seed cố định): khi nhiều bài bằng điểm, thứ tự trả về không được thiên về
    # chủ đề đứng đầu bảng chữ cái (quan trọng với baseline vì điểm là số nguyên).
    kept = frame[reason == ""].sample(frac=1, random_state=config.SEED).reset_index(drop=True)
    kept.insert(0, "doc_id", range(len(kept)))
    return kept, removed


def split_frame(frame, seed=config.SEED):
    """Chia phân tầng theo chủ đề: 70% train, 15% validation, 15% test."""
    rest, test = train_test_split(
        frame, test_size=config.TEST_SIZE, stratify=frame["category"], random_state=seed)
    val_share = config.VAL_SIZE / (1 - config.TEST_SIZE)
    train, val = train_test_split(
        rest, test_size=val_share, stratify=rest["category"], random_state=seed)
    frame = frame.copy()
    frame["split"] = "train"
    frame.loc[val.index, "split"] = "val"
    frame.loc[test.index, "split"] = "test"
    return frame


def write_report(report):
    """Bản đọc được của báo cáo chất lượng dữ liệu (dán vào báo cáo môn học)."""
    q = report["train_tokens"]
    lines = [
        "# Báo cáo chất lượng dữ liệu (tự sinh bởi src/eda.py)", "",
        f"- Nguồn: {report['source']} ({report['source_file']}), {report['source_checksum']}",
        f"- Ngày của tệp dữ liệu trên máy: {report['downloaded']}",
        f"- Số bài thuộc {len(config.CATEGORIES)} chủ đề: {report['raw_rows']}",
        f"- Giá trị thiếu ở cột nội dung: {report['missing_text']}",
    ]
    lines += [f"- Bị loại, {reason}: {n} bài" for reason, n in report["removed_by_reason"].items()]
    lines += [
        f"- Còn lại: {report['kept_rows']} bài (danh sách dòng bị loại: removed_rows.csv)",
        f"- Độ dài (số từ, train): nhỏ nhất {q['min']:.0f}, trung vị {q['50%']:.0f}, "
        f"trung bình {q['mean']:.0f}, lớn nhất {q['max']:.0f}",
        f"- Ngoại lệ độ dài (> Q3 + 1,5 IQR, train): {report['train_long_outliers']} bài, được giữ lại",
        "", "## Phân bố chủ đề theo tập", "", "| Chủ đề | train | val | test |", "|---|---|---|---|",
    ]
    lines += [f"| {c} | {n['train']} | {n['val']} | {n['test']} |"
              for c, n in report["category_by_split"].items()]
    lines += [
        "", "## Quyết định rút ra từ EDA", "",
        "- Các chủ đề khá cân bằng: chia phân tầng, không cần lấy mẫu lại.",
        "- Độ dài lệch phải mạnh: dùng sublinear_tf và chuẩn hoá L2 để bài dài không lấn át.",
        "- Sau khi bỏ header/quote nhiều bài gần như rỗng: loại bài dưới "
        f"{config.MIN_TOKENS} từ.",
        "- Có bài trùng nội dung: loại trước khi chia tập để tránh một bài nằm ở hai tập.",
    ]
    (config.REPORT_DIR / "data_quality.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    raw, source = load_raw()
    kept, removed = clean_frame(raw)
    frame = split_frame(kept)
    train = frame[frame["split"] == "train"]

    config.PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    frame.to_csv(config.PROCESSED_FILE, index=False)
    removed.to_csv(config.REPORT_DIR / "removed_rows.csv", index=False)

    q1, q3 = train["n_tokens"].quantile([0.25, 0.75])
    report = {
        "source": source,
        "source_url": _twenty_newsgroups.ARCHIVE.url,
        "source_file": pkz_path().name,
        "source_checksum": "sha256:" + hashlib.sha256(pkz_path().read_bytes()).hexdigest(),
        "downloaded": date.fromtimestamp(pkz_path().stat().st_mtime).isoformat(),
        "raw_rows": len(raw),
        "missing_text": int(raw["text"].isna().sum()),
        "removed_by_reason": removed["reason"].value_counts().to_dict(),
        "kept_rows": len(frame),
        "split_sizes": frame["split"].value_counts().to_dict(),
        "category_by_split": pd.crosstab(frame["category"], frame["split"]).to_dict("index"),
        "train_tokens": {k: float(v) for k, v in train["n_tokens"].describe().items()},
        "train_long_outliers": int((train["n_tokens"] > q3 + 1.5 * (q3 - q1)).sum()),
    }
    (config.REPORT_DIR / "data_quality.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    write_report(report)

    counts = train["category"].value_counts().sort_index()
    bar_chart(counts.index, counts.values, "Số bài theo chủ đề (train)", "Số bài",
              "eda_categories.png", horizontal=True)
    histogram(train["n_tokens"].clip(upper=600), "Độ dài bài viết (train; cột cuối gộp mọi bài từ 600 từ)",
              "Số từ", "eda_length.png")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
