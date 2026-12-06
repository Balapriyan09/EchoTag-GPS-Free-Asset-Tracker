# Dataset

The compressed working dataset and preparation helper are committed here.

## File

- `master_dataset.csv.xz` — cleaned copy of the supplied CSV, compressed with XZ. It contains 2,268 populated records and 23 columns; only the 198 fully empty trailing rows were removed.
- `prepare_dataset.py` — extracts the compressed CSV to `Machine_Learning/master_dataset.csv`, the input path used by the training scripts.

## Dataset label discrepancy

The source ZIP also contained an Excel workbook with the same 2,268 records, but 250 `zone_label` values differ. For rows at 5 m with condition `OBSTRUCTED_MID`, the CSV says `MID`, while the workbook says `NEAR`.

The checked-in compressed CSV preserves the CSV labels used by the supplied training scripts. This does not establish that those labels are physically correct. Confirm the intended labeling rule with the project team before treating the data as approved ground truth.

The available dataset contains only `ANCHOR_A` observations. The live gateway can pool A/B/C measurements, so this data alone does not validate multi-anchor inference.

## Prepare the ML input

Run this from the repository root:

```bash
python Dataset/prepare_dataset.py
```

Python's standard-library `lzma` module decompresses the data; no extra package is needed for this step.
