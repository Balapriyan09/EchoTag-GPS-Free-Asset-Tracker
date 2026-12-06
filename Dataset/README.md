# Dataset

The source archive's CSV and Excel dataset were inspected, but neither data file has been committed yet. The CSV contains 2,268 populated records plus 198 entirely blank trailing rows. The Excel workbook contains 2,268 rows. Both have 23 columns and only ANCHOR_A observations.

The CSV and workbook differ on 250 zone_label values for 5 m OBSTRUCTED_MID records. The two versions must remain separate until the project team confirms the intended label rule. The actual datasets are pending upload; therefore Dataset/prepare_dataset.py cannot be run until the compressed CSV is added as Dataset/master_dataset.csv.gz.

Once the compressed CSV is added, run from the repository root:

    python Dataset/prepare_dataset.py

The helper writes Machine_Learning/master_dataset.csv. See Documentation/PROJECT_AUDIT.md before training.