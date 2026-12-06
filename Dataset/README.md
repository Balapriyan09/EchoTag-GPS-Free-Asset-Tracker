# Dataset

## Committed file

- `master_dataset.csv.xz` — compressed copy of the supplied master CSV from the ZIP. It is retained in its original form, including 198 fully blank trailing rows.
- `prepare_dataset.py` — extracts the CSV, skips only fully blank records, and writes the cleaned data to `Machine_Learning/master_dataset.csv`.

The source CSV has 2,466 data rows including 198 fully blank trailing rows. After skipping those blank rows, the working dataset has 2,268 records and 23 columns. The helper uses Python's built-in `lzma` and `csv` modules; no additional package is required.

## Dataset label discrepancy

The source ZIP also contained an Excel workbook with the same 2,268 records but 250 different `zone_label` values. For rows at 5 m with condition `OBSTRUCTED_MID`, the CSV says `MID`, while the workbook says `NEAR`.

The training scripts use the CSV version. This does not prove that its labels are physically correct. Confirm the intended labeling rule with the project team before treating the data as approved ground truth. The Excel workbook is not required by the included training scripts and has not been committed.

The available dataset contains only `ANCHOR_A` observations. The live gateway can pool A/B/C measurements, so this data alone does not validate multi-anchor inference.

## Prepare the ML input

Run from the repository root:

```bash
python Dataset/prepare_dataset.py
```

This creates `Machine_Learning/master_dataset.csv` with 2,268 populated records. It removes fully blank rows only; it does not alter target labels or feature values.
