# Phân tích kết quả và lỗi

Số liệu lấy từ `reports/`. Phân tích được viết **sau** khi chạy test và không dẫn tới thay đổi mô hình.

## Bốn thí nghiệm
1. **Keyword Overlap và TF-IDF.** Validation: P@10 0,731 và 0,884. Test: 0,709 và 0,781.
   Trên test, TF-IDF tốt hơn ở 19 truy vấn, bằng ở 5, kém hơn ở 8. Chênh lệch trung bình +0,072,
   KTC 95% từ +0,009 đến +0,138: có lợi thế, nhưng cận dưới sát 0 nên bằng chứng ở mức vừa phải.
2. **Unigram và (1,2)-gram.** P@10 0,862 và 0,881 trên validation, MRR bằng nhau (0,969), trong khi số chiều
   tăng từ 22.157 lên 74.767. Lợi ích của bigram nhỏ (chênh khoảng 6 bài trong 320 vị trí).
3. **min_df, max_df, số chiều.** `max_df` từ 0,3 đến 1,0 không đổi kết quả vì sau khi bỏ stop word,
   từ phổ biến nhất (`like`) chỉ có trong 24% số bài. Giới hạn 2.000 chiều làm P@10 giảm rõ (0,819);
   từ 5.000 chiều trở lên chênh lệch rất nhỏ.
4. **64 truy vấn tự xây dựng.** Xem `data/queries.csv`, `reports/test_per_query.csv`.

P@10 qua 5 cách chia train/validation dao động 0,819 – 0,878, cỡ bằng khoảng chênh giữa các cấu hình
(0,816 – 0,884). Không nên khẳng định cấu hình được chọn vượt trội.

## Vì sao test (0,781) thấp hơn validation (0,884)
Hai tập dùng truy vấn khác nhau và kho bài khác nhau. Cấu hình được chọn vì cao nhất trên validation,
nên số validation lạc quan hơn thực tế. Kết luận cuối phải dựa vào test.

## Các kiểu lỗi (test)
| Kiểu lỗi | Ví dụ | Bằng chứng |
|---|---|---|
| Khớp nhờ một từ chung chung | "rocket fuel and engine design for orbit" (0,5) | 5 bài trong Top-10 thuộc rec.autos, khớp `fuel`, `engine`, `design` |
| Từ không mang chủ đề | "probe sent to mars" (0,5) | bài rec.sport.baseball được điểm cao chỉ nhờ `sent` |
| Từ đa nghĩa | "insurance cost for young drivers" (0,4) | `drivers` khớp trình điều khiển thiết bị ở nhóm phần cứng Mac |
| Ngữ cảnh | "history of zionism and jewish settlement" (0,5) | 4 bài rec.sport.baseball bàn về cầu thủ gốc Do Thái, khớp chỉ nhờ `jewish` |
| Từ vựng bị cắt | "convertible top leaks in the rain" (0,3) | `leaks` ngoài từ vựng; chỉ 3 bài có điểm > 0 |

## Chủ đề Trung Đông: baseline thắng (0,925 so với 0,750)
- "lebanon hezbollah attacks": `hezbollah` không có trong từ vựng TF-IDF, baseline thì có.
- "history of zionism...": baseline ưu tiên bài trùng **nhiều từ khác nhau**; cosine có thể xếp một bài
  ngắn trùng một từ nặng ký lên trên.
- Mỗi chủ đề chỉ có 4 truy vấn, nên không suy rộng kết luận cho cả chủ đề.

## Hướng cải thiện (chưa làm)
- Bỏ hoặc nới max_features, min_df để giữ từ hiếm.
- Thử character n-gram (đề tài cho phép như biến thể).
- Thử BM25 để xử lý độ dài bài khác với cosine.

Mọi thay đổi phải chọn trên validation và báo cáo trên **bộ truy vấn test mới**, vì test hiện tại đã dùng.
