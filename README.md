# Công cụ tìm kiếm bài viết theo nội dung (Project 02)

TF-IDF + Cosine Similarity trên 20 Newsgroups (8 chủ đề), web Flask.

| Trên 32 truy vấn test | P@5 | P@10 | MRR |
|---|---|---|---|
| Keyword Overlap (baseline) | 0,750 | 0,709 | 0,857 |
| TF-IDF | 0,863 | 0,781 | 0,922 |

## Cài đặt và chạy (Python 3.12 trở lên)

Windows (PowerShell), mở trong thư mục dự án:
```
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app.app
```
macOS/Linux: thay hai dòng đầu bằng `python3 -m venv .venv` và `source .venv/bin/activate`.

Mở http://127.0.0.1:5000. Mô hình và kết quả đã có sẵn trong `models/`, `reports/` nên chạy web được ngay.

Nếu PowerShell chặn lệnh kích hoạt: chạy `Set-ExecutionPolicy -Scope Process RemoteSigned` rồi thử lại.

## Huấn luyện lại từ đầu
```
python run_pipeline.py --force
```
Tải dữ liệu, EDA, thử 160 cấu hình (khoảng 6 phút trên máy 2 nhân), đánh giá test.
`--force` cần vì đã có kết quả test; chỉ dùng để tái lập, không dùng để chỉnh mô hình.

Từng bước: `python -m src.data` → `python -m src.eda` → `python -m src.train` → `python -m src.evaluate --force`.
Chỉ vẽ lại biểu đồ: `python -m src.train --plots`, `python -m src.evaluate --plots`.
Notebook EDA (tùy chọn): `pip install jupyter` rồi mở `notebooks/01_eda.ipynb`.
Kiểm thử (không cần dữ liệu): `python -m pytest -q`.

### Dữ liệu
Dùng `fetch_20newsgroups` của scikit-learn, đọc tệp `data/raw/20news-bydate_py3.pkz`
(bộ nhớ đệm do scikit-learn tạo ra, thường nằm ở `~/scikit_learn_data/`).
Thư mục `data/raw/` không đưa lên Git. Trên máy khác, chép tệp `.pkz` vào đó; nếu không có,
scikit-learn tự tải (cần mạng). Nếu Windows báo `FileNotFoundError` khi tải và giải nén, chép tệp
`.pkz` từ một máy đã tải được. Chỉ dùng tệp `.pkz` do chính mình tạo ra: định dạng này có thể
chạy mã khi nạp. Chi tiết: `data/README.md`.

## API
`GET /api/search?q=space+shuttle+launch&k=1&category=sci.space`

| Tham số | Bắt buộc | Giá trị |
|---|---|---|
| q | có | 1–2000 ký tự, tiếng Anh |
| k | không | số nguyên 1–50, mặc định 10 |
| category | không | một trong 8 chủ đề |

Phản hồi 200 (chạy thật, rút gọn `keywords` và `snippet`):
```json
{"query": "space shuttle launch", "k": 1, "category": "sci.space", "count": 1,
 "took_ms": 17.33, "message": null, "ignored_words": [],
 "results": [{"rank": 1, "doc_id": 3190, "score": 0.5288, "category": "sci.space",
              "snippet": "… makes seeing a Space Shuttle launch a little difficult …",
              "keywords": [{"term": "shuttle launch", "contribution": 0.1777},
                           {"term": "space shuttle", "contribution": 0.1205}]}]}
```
Lỗi trả về dạng `{"error": "..."}`: 400 (đầu vào sai), 404, 405, 503 (chưa có mô hình), 500.

## Cấu trúc và chức năng từng tệp
```
src/config.py          đường dẫn, chủ đề, seed, lưới tham số
src/data.py            đọc 20 Newsgroups bằng scikit-learn, bỏ headers/footers/quotes
src/preprocess.py      làm sạch chữ; che email, số điện thoại khi hiển thị
src/eda.py             báo cáo chất lượng, loại trùng, chia 70/15/15, biểu đồ
src/features.py        baseline, TF-IDF, xếp hạng, từ khóa đóng góp
src/metrics.py         Precision@K, MRR, thời gian
src/train.py           thí nghiệm 1–3 trên validation, chọn và lưu mô hình
src/evaluate.py        đánh giá test (thí nghiệm 4), số liệu phân tích lỗi
src/plots.py           biểu đồ matplotlib
app/app.py             3 màn hình và API, kiểm tra đầu vào
app/search_service.py  nạp mô hình đã lưu, tìm kiếm, đoạn trích
app/templates, static  HTML, CSS, JavaScript
tests/                 kiểm thử API, đầu vào sai, pipeline
data/queries.csv       64 truy vấn đánh giá
models/                mô hình và config.json
reports/               kết quả, bảng, biểu đồ
docs/                  data dictionary, model card, phân tích lỗi, nhật ký
```

## Đoạn code cần nắm khi vấn đáp
**Không rò rỉ** (`src/train.py`, hàm `run`): học từ vựng và IDF chỉ từ train.
```python
vectorizer.fit(train_docs["text"])
matrix = vectorizer.transform(eval_docs["text"])
```
**Cosine** (`src/features.py`): vector đã chuẩn hoá L2 nên tích vô hướng chính là cosine.
```python
return (matrix @ query_vector.T).toarray().ravel()
```
**Từ khóa đóng góp** (`top_terms`): nhân từng phần tử hai vector; tổng các tích bằng đúng điểm cosine.
```python
product = matrix[doc_index].multiply(vectorizer.transform([query])).tocsr()
```
**Phá hoà điểm** (`src/eda.py`): xáo trộn bài (seed cố định) trước khi đánh số, để baseline (điểm nguyên,
hay bằng nhau) không ưu tiên chủ đề đứng đầu bảng chữ cái.

**Câu hỏi hay gặp**
- *TF-IDF đổi trọng số từ phổ biến thế nào?* `idf = ln((1+N)/(1+df)) + 1`; df càng lớn, idf càng gần 1.
- *Vì sao bỏ headers, footers, quotes?* Tránh mô hình nhận ra chủ đề nhờ địa chỉ, tên nhóm, đoạn trích lặp.
- *Ground truth tạo thế nào?* Mỗi truy vấn gắn một chủ đề; bài cùng chủ đề được coi là liên quan.

## Lưu ý
- `models/` phụ thuộc phiên bản scikit-learn trong `requirements.txt`; đổi phiên bản thì huấn luyện lại.
- Chỉ mở tệp `.joblib` do chính dự án tạo ra (định dạng này có thể chạy mã khi nạp).
- Công cụ AI (Claude) đã hỗ trợ viết mã, soạn bản nháp truy vấn và tài liệu; cần ghi rõ trong báo cáo.
