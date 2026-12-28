"""Tải 20 Newsgroups và bỏ headers, footers, quotes.

Có hai nguồn cho cùng bộ dữ liệu (bản "bydate", 18.846 bài):
  1. sklearn: tệp nén mà scikit-learn dùng (nguồn chính, máy chủ figshare).
  2. gensim:  bản do dự án gensim-data phát hành trên GitHub (dự phòng khi mạng chặn figshare).
Cả hai đều được kiểm tra checksum, rồi cắt bằng CHÍNH các hàm của scikit-learn.
Tệp nén được đọc thẳng trong bộ nhớ, không giải nén ra đĩa (tránh lỗi FileNotFoundError
khi fetch_20newsgroups giải nén trên Windows).

Dùng:  python -m src.data [sklearn|gensim]
"""
import gzip
import hashlib
import json
import sys
import tarfile
import urllib.request

import pandas as pd
from sklearn.datasets import _twenty_newsgroups as skl

from src import config

SOURCES = {
    "sklearn": {"url": skl.ARCHIVE.url, "file": skl.ARCHIVE.filename,
                "algorithm": "sha256", "checksum": skl.ARCHIVE.checksum},
    "gensim": {"url": "https://github.com/RaRe-Technologies/gensim-data/releases/download/"
                      "20-newsgroups/20-newsgroups.gz",
               "file": "20-newsgroups.gz",
               "algorithm": "md5", "checksum": "c92fd4f6640a86d5ba89eaad818a9891"},
}


def path_of(source):
    return config.RAW_DIR / SOURCES[source]["file"]


def checksum_of(path, algorithm):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, algorithm).hexdigest()


def download(source):
    """Tải tệp (khoảng 14 MB) nếu chưa có, rồi kiểm tra checksum."""
    info, path = SOURCES[source], path_of(source)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"Đang tải {info['url']} ...")
        part = path.with_suffix(".part")
        urllib.request.urlretrieve(info["url"], part)
        part.replace(path)
    if checksum_of(path, info["algorithm"]) != info["checksum"]:
        raise SystemExit(f"Sai checksum: {path}. Hãy xoá tệp này và tải lại.")
    return path


def get_archive():
    """Ưu tiên tệp đã có trên máy; chưa có thì thử tải lần lượt từng nguồn."""
    for source in SOURCES:
        if path_of(source).exists():
            return source, download(source)
    for source in SOURCES:
        try:
            return source, download(source)
        except OSError as error:
            print(f"Không tải được từ nguồn {source}: {error}")
    raise SystemExit(
        "Không tải được dữ liệu. Hãy tải tay một trong hai tệp sau, lưu vào data/raw/:\n"
        + "\n".join(f"  {s['url']}  ->  {s['file']}" for s in SOURCES.values()))


def make_row(source_file, category, text):
    text = skl.strip_newsgroup_header(text)
    text = skl.strip_newsgroup_footer(text)
    text = skl.strip_newsgroup_quoting(text)
    return {"source_file": source_file, "category": category, "text": text}


def to_frame(rows):
    # Sắp xếp cố định để kết quả giống nhau trên mọi máy
    return pd.DataFrame(rows).sort_values("source_file").reset_index(drop=True)


def read_tar(path, categories):
    """Nguồn sklearn: mỗi bài là một tệp 'thư_mục/chủ_đề/mã_bài' trong tệp nén."""
    rows = []
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            parts = member.name.split("/")
            if member.isfile() and len(parts) == 3 and parts[1] in categories:
                text = archive.extractfile(member).read().decode("latin1")
                rows.append(make_row(member.name, parts[1], text))
    return to_frame(rows)


def read_jsonl(path, categories):
    """Nguồn gensim: mỗi dòng là một JSON {topic, set, data, id}."""
    rows = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            if item["topic"] in categories:
                name = f"20news-bydate-{item['set']}/{item['topic']}/{item['id']}"
                rows.append(make_row(name, item["topic"], item["data"]))
    return to_frame(rows)


def load_raw():
    """Trả về (bảng bài viết, tên nguồn đã dùng)."""
    source, path = get_archive()
    reader = read_tar if source == "sklearn" else read_jsonl
    return reader(path, config.CATEGORIES), source


if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] not in SOURCES:
            raise SystemExit("Nguồn phải là: " + " hoặc ".join(SOURCES))
        download(sys.argv[1])
    frame, source = load_raw()
    print(f"Nguồn: {source}. Đã đọc {len(frame)} bài.")
    print(frame["category"].value_counts().to_string())
