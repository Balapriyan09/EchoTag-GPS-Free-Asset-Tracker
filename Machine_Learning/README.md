# Machine learning

The included scripts train or run the zone classifier, obstacle classifier and distance regressors. The original trained pickle/joblib model files are not included; regenerate them from the checked-in scripts.

## Prepare the dataset

From the repository root:

```bash
python Dataset/prepare_dataset.py
```

This extracts `Dataset/master_dataset.csv.xz`, skips its 198 fully blank trailing rows, and writes the 2,268-record working file to `Machine_Learning/master_dataset.csv`.

## Train models

Run these scripts from this directory:

```bash
python example.py
python train_obstacle_classifier.py
python log_distance_model.py
```

The scripts create the classifier, label-encoder and log-distance-regressor files expected by the gateway. See each script for its inputs and outputs.

## Important limitations

The source CSV and Excel workbook differ on 250 zone labels for 5 m `OBSTRUCTED_MID` records; the training scripts use the CSV labels. Confirm the label rule with the project team before treating them as approved ground truth. The dataset contains only Anchor A records, while the live gateway may combine measurements across A/B/C.

The supplied scripts use row-level random train/test splitting. This is not a substitute for grouped evaluation across separate sessions, locations, tags and anchors. Original model binaries are omitted because the ZIP did not identify package versions and untrusted pickle/joblib files can execute code when loaded.
