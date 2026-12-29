# Model Card

## Mục tiêu
Xếp hạng bài đăng 20 Newsgroups theo độ giống nội dung với truy vấn tiếng Anh, phục vụ học tập.
Không dùng để kiểm chứng thông tin, tư vấn y tế, kết luận chính trị hay đánh giá người viết.

## Cách hoạt động
- Làm sạch: chữ thường, bỏ email, URL, chuỗi dài bất thường, chỉ giữ chữ cái.
- TF-IDF: n-gram (1,2), min_df=5, max_df=0,3, max_features=10.000, sublinear tf, stop word tiếng Anh, L2.
- Điểm = cosine similarity (0 đến 1, không phải xác suất).
- Baseline: số từ khóa khác nhau trùng khớp.
- Cấu hình chọn theo P@10 trên validation (hoà thì xét MRR, rồi từ vựng nhỏ hơn), trong 160 cấu hình.

## Dữ liệu
8 chủ đề, 7.480 bài sau làm sạch: train 5.236, validation 1.122, test 1.122. Vectorizer chỉ fit trên train.
Chỉ mục web gồm cả 7.480 bài. Nhãn chủ đề không phải đặc trưng tìm kiếm.

## Kết quả (32 truy vấn test trên 1.122 bài)
| Phương pháp | P@5 | P@10 (KTC 95%) | MRR |
|---|---|---|---|
| Keyword Overlap | 0,750 | 0,709 (0,619 – 0,794) | 0,857 |
| TF-IDF | 0,863 | 0,781 (0,709 – 0,847) | 0,922 |

Thời gian một lần tìm đầy đủ trên 7.480 bài: trung bình khoảng 21 ms trên máy đã chạy (phụ thuộc phần cứng).

## Giới hạn
- Chỉ so khớp từ vựng: không hiểu từ đồng nghĩa, phủ định, ngữ cảnh, từ đa nghĩa.
- Từ hiếm bị loại khỏi từ vựng do min_df và max_features (ví dụ `hezbollah`, `horsepower`).
- Bài rất ngắn chỉ trùng một từ có thể đứng trên bài dài trùng nhiều từ.
- Chỉ tiếng Anh. Chữ có dấu bị bỏ qua kèm thông báo; tiếng Việt không dấu thì không phát hiện được.
- "Liên quan" tính theo chủ đề, là thước đo thô. Bộ truy vấn nhỏ nên khoảng tin cậy rộng.
- Chỉ số đo trên kho test 1.122 bài, không đo trực tiếp chất lượng trên chỉ mục web.
- Dữ liệu thập niên 1990, có thể chứa quan điểm thiên lệch hoặc gây khó chịu.
