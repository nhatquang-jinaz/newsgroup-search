# Hồ sơ dữ liệu

## Nguồn
| | |
|---|---|
| Nơi phát hành | scikit-learn `fetch_20newsgroups` |
| URL bộ gốc | https://ndownloader.figshare.com/files/5975967 |
| Tệp đã dùng | `raw/20news-bydate_py3.pkz` (bộ nhớ đệm scikit-learn tạo từ bộ gốc) |
| SHA256 của tệp đã dùng | `2de2e13945c4a5869014b1b829e0846f06ce32666df1bdf32eda3a4902d89c57` |
| Số bài | 18.846 (11.314 train, 7.532 test theo cách chia gốc) |

Tệp `.pkz` được tạo trên từng máy nên mã SHA256 ở máy khác có thể không giống, dù nội dung bài như nhau.
Tạo lại kết quả: `python run_pipeline.py --force`.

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
