"""Extract the compressed working dataset to the path used by ML scripts."""
from pathlib import Path
import lzma
import shutil

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(__file__).resolve().parent / "master_dataset.csv.xz"
DEST = ROOT / "Machine_Learning" / "master_dataset.csv"


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Dataset file not found: {SOURCE}")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with lzma.open(SOURCE, "rb") as src, DEST.open("wb") as dst:
        shutil.copyfileobj(src, dst)
    print(f"Dataset ready: {DEST} ({DEST.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
