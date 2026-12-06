# Dataset

master_dataset.csv.gz is a compressed copy of the archive CSV after removing its 198 fully empty trailing rows. It contains 2,268 non-empty rows and 23 columns.

Run from the repository root:

    python Dataset/prepare_dataset.py

The helper writes Machine_Learning/master_dataset.csv, matching the relative path expected by the original ML scripts.

Only ANCHOR_A appears in the training data. The accompanying workbook from the source archive differs on 250 zone labels for 5 m OBSTRUCTED_MID rows; see Documentation/PROJECT_AUDIT.md before treating the CSV as final ground truth.