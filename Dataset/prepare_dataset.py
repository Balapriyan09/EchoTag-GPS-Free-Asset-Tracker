from pathlib import Path
import gzip
import shutil

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(__file__).resolve().parent / "master_dataset.csv.gz"
DEST = ROOT / "Machine_Learning" / "master_dataset.csv"

DEST.parent.mkdir(parents=True, exist_ok=True)
with gzip.open(SOURCE, "rb") as src, DEST.open("wb") as dst:
    shutil.copyfileobj(src, dst)
print(f"Dataset ready: {DEST} ({DEST.stat().st_size:,} bytes)")