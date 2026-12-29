"""Đọc 20 Newsgroups bằng scikit-learn và bỏ headers, footers, quotes.

fetch_20newsgroups đọc tệp data/raw/20news-bydate_py3.pkz (bộ nhớ đệm do chính scikit-learn
tạo ra). Nếu chưa có tệp này, scikit-learn tự tải bộ dữ liệu về (cần mạng).

Dùng:  python -m src.data
"""
import pandas as pd
from sklearn.datasets import fetch_20newsgroups

from src import config

PKZ_NAME = "20news-bydate_py3.pkz"


def pkz_path():
    return config.RAW_DIR / PKZ_NAME


def source_name(path):
    """Đổi đường dẫn đầy đủ (khác nhau giữa các máy) thành 'phần/chủ_đề/mã_bài'."""
    return "/".join(str(path).replace("\\", "/").split("/")[-3:])


def load_raw():
    """Trả về (bảng bài viết, tên nguồn đã dùng)."""
    bunch = fetch_20newsgroups(
        data_home=config.RAW_DIR,
        subset="all",  # gộp train và test gốc, chia lại ở src/eda.py
        categories=config.CATEGORIES,
        remove=("headers", "footers", "quotes"),
        shuffle=False,
    )
    frame = pd.DataFrame({
        "source_file": [source_name(path) for path in bunch.filenames],
        "category": [bunch.target_names[i] for i in bunch.target],
        "text": bunch.data,
    })
    # Sắp xếp cố định để kết quả giống nhau trên mọi máy
    return frame.sort_values("source_file").reset_index(drop=True), "sklearn"


if __name__ == "__main__":
    frame, source = load_raw()
    print(f"Nguồn: {source}. Đã đọc {len(frame)} bài.")
    print(frame["category"].value_counts().to_string())
