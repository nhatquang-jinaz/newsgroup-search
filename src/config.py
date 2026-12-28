"""Cấu hình chung: đường dẫn, chủ đề, seed và các giá trị tham số cần khảo sát."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_FILE = ROOT / "data" / "processed" / "documents.csv"
QUERIES_FILE = ROOT / "data" / "queries.csv"
MODEL_DIR = ROOT / "models"
MODEL_FILE = MODEL_DIR / "search_model.joblib"
CONFIG_FILE = MODEL_DIR / "config.json"
REPORT_DIR = ROOT / "reports"
FIGURE_DIR = REPORT_DIR / "figures"

CATEGORIES = [
    "comp.graphics",
    "comp.sys.mac.hardware",
    "rec.autos",
    "rec.sport.baseball",
    "sci.med",
    "sci.space",
    "soc.religion.christian",
    "talk.politics.mideast",
]

SEED = 42
VAL_SIZE = 0.15
TEST_SIZE = 0.15
MIN_TOKENS = 5          # bài ngắn hơn ngưỡng này bị loại

# Cấu hình tham chiếu cho thí nghiệm 2 và 3 (mỗi lần chỉ thay đổi một yếu tố)
REFERENCE = {"ngram_range": (1, 1), "min_df": 2, "max_df": 0.8, "max_features": None}
MIN_DF_VALUES = [1, 2, 5, 10]
MAX_DF_VALUES = [0.3, 0.5, 0.8, 1.0]
MAX_FEATURES_VALUES = [2000, 5000, 10000, 20000, None]
NGRAM_VALUES = [(1, 1), (1, 2)]
SELECT_METRIC = "p@10"  # tiêu chí chọn cấu hình trên validation (hoà thì xét MRR)
