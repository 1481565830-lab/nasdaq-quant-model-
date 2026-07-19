from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
DATABASE_PATH = DATA_DIR / "nasdaq_quant_model.sqlite"
DEFAULT_TICKER = "QQQ"
DEFAULT_START_DATE = "1999-03-10"
DEFAULT_INITIAL_CAPITAL = 100_000.0
