# Kết quả trên test (tự sinh bởi src/evaluate.py)

32 truy vấn, 1122 bài.

| Phương pháp | P@5 | P@10 | KTC 95% của P@10 | MRR | Xếp hạng TB (ms) |
|---|---|---|---|---|---|
| Keyword Overlap | 0.750 | 0.709 | 0.619 – 0.794 | 0.857 | 1.00 |
| TF-IDF | 0.863 | 0.781 | 0.709 – 0.847 | 0.922 | 2.04 |

TF-IDF trừ baseline (P@10, theo cặp truy vấn): +0.072, KTC 95% +0.009 đến +0.138; tốt hơn 19, bằng 5, kém hơn 8 truy vấn.

Một lần tìm đầy đủ trên chỉ mục web (k=10): trung bình 21.2 ms, p95 24.0 ms.

## Truy vấn TF-IDF kém nhất

| Truy vấn | Chủ đề | P@10 | Số bài có điểm > 0 | Từ ngoài từ vựng |
|---|---|---|---|---|
| convertible top leaks in the rain | rec.autos | 0.3 | 3 | leaks |
| insurance cost for young drivers | rec.autos | 0.4 | 71 | - |
| probe sent to mars | sci.space | 0.5 | 31 | - |
| rocket fuel and engine design for orbit | sci.space | 0.5 | 66 | - |
| history of zionism and jewish settlement | talk.politics.mideast | 0.5 | 79 | - |
| looking for animation and modeling package | comp.graphics | 0.5 | 82 | - |
| yankees trade rumors | rec.sport.baseball | 0.6 | 17 | - |
| free library for plotting three dimensional surfaces | comp.graphics | 0.7 | 68 | - |
