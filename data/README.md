# Hồ sơ dữ liệu

## Nguồn
| | Nguồn chính | Nguồn dự phòng (đã dùng cho kết quả kèm theo) |
|---|---|---|
| Nơi phát hành | scikit-learn `fetch_20newsgroups` (máy chủ figshare) | dự án gensim-data (GitHub) |
| URL | https://ndownloader.figshare.com/files/5975967 | https://github.com/RaRe-Technologies/gensim-data/releases/download/20-newsgroups/20-newsgroups.gz |
| Tệp | `raw/20news-bydate.tar.gz` | `raw/20-newsgroups.gz` |
| Checksum | SHA256 `8f1b2514ca22a5ade8fbb9cfa5727df95fa587f4c87b786e15c759fa66d95610` | MD5 `c92fd4f6640a86d5ba89eaad818a9891` |

Ngày tải bản đã dùng: **2026-12-25**.

**Vì sao dùng nguồn dự phòng:** mạng của môi trường chạy chặn figshare. Bản gensim có đủ 18.846 bài
(11.314 train và 7.532 test theo cách chia gốc), khớp số lượng của bản scikit-learn. Hai bản
**chưa được so từng byte**. Cả hai đều được cắt bằng chính các hàm bỏ headers, footers, quotes
của scikit-learn (`src/data.py`).

Muốn chạy lại đúng số liệu kèm theo: `python -m src.data gensim` rồi `python run_pipeline.py --force`.
Nếu trong `raw/` có tệp của scikit-learn thì chương trình ưu tiên tệp đó, và số liệu có thể lệch nhẹ.

## Điều khoản và trích dẫn
- Bộ dữ liệu công khai cho nghiên cứu và học tập; trang nguồn không nêu giấy phép chuẩn.
- Bài đăng là nội dung của người dùng Usenet. Ứng dụng bỏ headers và che email, số điện thoại khi hiển thị,
  nhưng tên riêng trong nội dung bài vẫn có thể còn.
- Trích dẫn: Ken Lang (1995), *NewsWeeder: Learning to Filter Netnews*, ICML.
- Tài liệu: https://scikit-learn.org/stable/modules/generated/sklearn.datasets.fetch_20newsgroups.html

## Phạm vi và xử lý
- 8 chủ đề (xem `src/config.py`), gộp hai phần train/test gốc rồi chia lại 70/15/15 phân tầng, seed 42.
  Cách chia này **không** theo mốc thời gian như cách chia gốc của bộ `bydate`.
- Bỏ headers, footers, quotes; loại bài dưới 5 từ và bài trùng nội dung trước khi chia.
- Báo cáo chất lượng: `reports/data_quality.md`; từng dòng bị loại: `reports/removed_rows.csv`.
- `raw/` và `processed/` không đưa vào Git; tạo lại bằng `python run_pipeline.py`.

## Bộ truy vấn `queries.csv`
64 truy vấn tự xây dựng (32 validation, 32 test), mỗi chủ đề 4 + 4. Một bài được coi là **liên quan**
nếu cùng chủ đề với truy vấn. Truy vấn được viết trước khi chạy đánh giá và không sửa sau đó.
Bản nháp do công cụ AI hỗ trợ soạn: cần đọc lại từng câu trước khi nộp.
