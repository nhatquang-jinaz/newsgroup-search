# Data Dictionary

## data/processed/documents.csv
| Biến | Kiểu | Vai trò | Có từ lúc | Ý nghĩa |
|---|---|---|---|---|
| doc_id | int | ID | sau làm sạch | mã bài |
| source_file | str | ID | tải dữ liệu | đường dẫn theo bộ gốc: phần/chủ_đề/mã_bài |
| category | str | nhãn (chỉ đánh giá, lọc hiển thị) | tải dữ liệu | chủ đề |
| text | str | dữ liệu gốc đã bỏ header/footer/quote | tải dữ liệu | nội dung |
| clean | str | feature (đầu vào TF-IDF) | làm sạch | chữ thường, chỉ chữ cái |
| n_tokens | int (từ) | thống kê chất lượng | làm sạch | số từ |
| split | train/val/test | điều khiển đánh giá | chia tập | phần dữ liệu |

`clean` được tính lại từ `text` bên trong vectorizer, nên huấn luyện và phục vụ dùng cùng một hàm.

## data/queries.csv
| Biến | Kiểu | Vai trò | Ý nghĩa |
|---|---|---|---|
| query_id | str | ID | mã truy vấn |
| split | val/test | điều khiển | dùng để chọn cấu hình hay báo cáo cuối |
| category | str | đáp án | chủ đề được coi là liên quan |
| query | str | đầu vào | câu truy vấn |

## Tệp mô hình models/search_model.joblib
| Khóa | Kiểu | Ý nghĩa |
|---|---|---|
| vectorizer | TfidfVectorizer | từ vựng và IDF học từ train |
| matrix | ma trận thưa (7480 x 10000) | vector TF-IDF của mọi bài trong chỉ mục |
| docs | DataFrame | doc_id, category, split, text (đã che email, số điện thoại) |

## Đầu ra mô hình
| Biến | Kiểu | Miền | Ý nghĩa |
|---|---|---|---|
| score | float | 0–1 | cosine similarity (không phải xác suất) |
| contribution | float | 0–score | phần đóng góp của một từ vào cosine |
| took_ms | float | ≥0 (mili giây) | thời gian xử lý ở máy chủ |
| message | str hoặc null | | cảnh báo ngoài miền, từ bị bỏ qua, không có kết quả |
| ignored_words | list[str] | | từ có chữ ngoài a-z đã bị bỏ khỏi truy vấn |
