"""Chạy toàn bộ: tải dữ liệu -> EDA -> huấn luyện -> đánh giá test."""
import sys

from src import eda, evaluate, train

if __name__ == "__main__":
    force = "--force" in sys.argv
    if evaluate.RESULT_FILE.exists() and not force:
        raise SystemExit("Đã có kết quả test. Thêm --force nếu muốn tái lập từ đầu.")
    eda.main()
    train.main()
    evaluate.main(force=force)
