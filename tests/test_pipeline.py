import gzip
import io
import json
import tarfile

import pytest

from src.data import read_jsonl, read_tar
from src.eda import clean_frame, split_frame
from src.features import make_keyword_vectorizer, make_tfidf_vectorizer, rank, score, top_terms
from src.metrics import precision_at_k, reciprocal_rank
from src.preprocess import clean_text


def test_clean_text():
    assert clean_text("Mail me: A.B@x.com, see http://x.org NOW!! 123") == "mail me see now"


def test_metrics():
    assert precision_at_k([True, False, True], 5) == 0.4
    assert reciprocal_rank([False, True]) == 0.5
    assert reciprocal_rank([]) == 0


def test_read_tar_strips_header_and_quote(tmp_path):
    message = b"From: a@b.com\nSubject: hi\n\n> quoted line\nreal body text here\n"
    path = tmp_path / "toy.tar.gz"
    with tarfile.open(path, "w:gz") as archive:
        for name in ("x-train/sci.space/1", "x-train/other/2"):
            info = tarfile.TarInfo(name)
            info.size = len(message)
            archive.addfile(info, io.BytesIO(message))
    frame = read_tar(path, ["sci.space"])
    assert len(frame) == 1
    text = frame.loc[0, "text"]
    assert "real body" in text and "Subject" not in text and "quoted" not in text


def test_duplicates_removed_and_splits_disjoint():
    import pandas as pd
    words = "alpha beta gamma delta epsilon"
    rows = [{"source_file": str(i), "category": "a" if i % 2 else "b",
             "text": f"{words} {chr(97 + i % 26)}{chr(97 + i // 26)}x"} for i in range(100)]
    rows += [dict(rows[0], source_file="dup"), {"source_file": "s", "category": "a", "text": "hi"}]
    kept, removed = clean_frame(pd.DataFrame(rows))
    assert len(kept) == 100 and len(removed) == 2
    frame = split_frame(kept)
    sizes = frame["split"].value_counts()
    assert sizes.sum() == 100 and sizes["test"] == 15 and abs(sizes["train"] - 70) <= 1


def test_vectorizer_vocabulary_comes_from_train_only():
    vectorizer = make_tfidf_vectorizer().fit(["space shuttle"])
    vectorizer.transform(["unseenword"])
    assert "unseenword" not in vectorizer.vocabulary_


def test_read_jsonl_matches_tar_format(tmp_path):
    item = {"topic": "sci.space", "set": "train", "id": "1",
            "data": "From: a@b.com\nSubject: hi\n\n> quoted line\nreal body text here\n"}
    path = tmp_path / "toy.gz"
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write(json.dumps(item) + "\n" + json.dumps(dict(item, topic="other")) + "\n")
    frame = read_jsonl(path, ["sci.space"])
    assert list(frame["source_file"]) == ["20news-bydate-train/sci.space/1"]
    assert "Subject" not in frame.loc[0, "text"] and "quoted" not in frame.loc[0, "text"]


def test_keyword_overlap_counts_distinct_words():
    texts = ["space space space", "space shuttle launch", "car engine"]
    vectorizer = make_keyword_vectorizer().fit(texts)
    scores = score(vectorizer, vectorizer.transform(texts), "space shuttle")
    assert list(scores) == [1, 2, 0] and list(rank(scores)) == [1, 0]


def test_keyword_contributions_add_up_to_cosine():
    texts = ["space shuttle launch", "shuttle bus to the airport", "car engine"]
    vectorizer = make_tfidf_vectorizer().fit(texts)
    matrix = vectorizer.transform(texts)
    query = "space shuttle"
    terms = top_terms(vectorizer, vectorizer.get_feature_names_out(), matrix, query, 0)
    total = sum(t["contribution"] for t in terms)
    assert total == pytest.approx(score(vectorizer, matrix, query)[0], abs=1e-3)
