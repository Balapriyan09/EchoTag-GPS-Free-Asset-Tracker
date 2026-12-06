"""Extract and clean the compressed source CSV for the ML scripts."""
from pathlib import Path
import csv
import lzma

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(__file__).resolve().parent / "master_dataset.csv.xz"
DEST = ROOT / "Machine_Learning" / "master_dataset.csv"


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Dataset file not found: {SOURCE}")

    DEST.parent.mkdir(parents=True, exist_ok=True)
    with lzma.open(SOURCE, "rt", encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src)
        try:
            header = next(reader)
        except StopIteration as exc:
            raise ValueError("The compressed dataset is empty.") from exc

        if len(header) != 23:
            raise ValueError(f"Expected 23 dataset columns, found {len(header)}.")

        written = 0
        skipped_blank = 0
        with DEST.open("w", encoding="utf-8", newline="") as dst:
            writer = csv.writer(dst, lineterminator="\n")
            writer.writerow(header)
            for row in reader:
                if not any(cell.strip() for cell in row):
                    skipped_blank += 1
                    continue
                if len(row) != len(header):
                    raise ValueError(
                        f"Dataset row {written + skipped_blank + 2} has "
                        f"{len(row)} columns; expected {len(header)}."
                    )
                writer.writerow(row)
                written += 1

    print(
        f"Dataset ready: {DEST} | records={written:,} | "
        f"blank rows skipped={skipped_blank:,} | columns={len(header)}"
    )


if __name__ == "__main__":
    main()
