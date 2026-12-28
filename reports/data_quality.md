# Báo cáo chất lượng dữ liệu (tự sinh bởi src/eda.py)

- Nguồn: gensim (20-newsgroups.gz), md5:c92fd4f6640a86d5ba89eaad818a9891
- Ngày tải: 2026-12-25
- Số bài thuộc 8 chủ đề: 7834
- Giá trị thiếu ở cột nội dung: 0
- Bị loại, quá ngắn hoặc rỗng: 334 bài
- Bị loại, trùng nội dung: 20 bài
- Còn lại: 7480 bài (danh sách dòng bị loại: removed_rows.csv)
- Độ dài (số từ, train): nhỏ nhất 5, trung vị 90, trung bình 203, lớn nhất 9435
- Ngoại lệ độ dài (> Q3 + 1,5 IQR, train): 523 bài, được giữ lại

## Phân bố chủ đề theo tập

| Chủ đề | train | val | test |
|---|---|---|---|
| comp.graphics | 660 | 142 | 141 |
| comp.sys.mac.hardware | 642 | 138 | 138 |
| rec.autos | 644 | 138 | 138 |
| rec.sport.baseball | 654 | 140 | 140 |
| sci.med | 665 | 142 | 143 |
| sci.space | 661 | 141 | 141 |
| soc.religion.christian | 679 | 146 | 146 |
| talk.politics.mideast | 631 | 135 | 135 |

## Quyết định rút ra từ EDA

- Các chủ đề khá cân bằng: chia phân tầng, không cần lấy mẫu lại.
- Độ dài lệch phải mạnh: dùng sublinear_tf và chuẩn hoá L2 để bài dài không lấn át.
- Sau khi bỏ header/quote nhiều bài gần như rỗng: loại bài dưới 5 từ.
- Có bài trùng nội dung: loại trước khi chia tập để tránh một bài nằm ở hai tập.
