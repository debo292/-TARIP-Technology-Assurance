from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
APP_NAME = "TARIP"
VERSION = "1.0.0"
DB_PATH = ROOT / "data" / "tarip.db"
CONTROL_PATH = ROOT / "data" / "control_library.csv"
FRAMEWORK_PATH = ROOT / "data" / "framework_mappings.csv"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_TEXT_CHARS = 100_000
