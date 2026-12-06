# GitHub publication status

## Committed in this repository

- Anchor A master firmware (Wi-Fi credentials and Raspberry Pi address replaced by placeholders)
- Shared Anchor B/C relay firmware (B default delay set to 700 ms; set C to 1,200 ms)
- Earlier BLE captive-portal prototype, clearly separated from the missing final LoRa tag firmware
- Raspberry Pi UDP/MQTT gateway and UDP test sender
- Zone classifier, obstacle classifier, distance regressors, prediction helpers, and result plotting source scripts
- README, architecture notes, dataset audit, results audit, requirements, and preparation helper

## Reviewed, but not committed yet

The following binary/data artifacts are in the local archive and have been reviewed. They still need to be added to the repository:

- `master_dataset.csv` and `master_Dataset1.xlsx` (plus a workbook-to-CSV export for diffing)
- `distance_plot_prediction_results.csv`
- `zone_confusion_matrix.png`
- `obstacle_confusion_matrix.png`
- `actual_vs_predicted_distance.png`
- `regression_error_vs_actual_distance.png`
- `Architecture.jpeg` (reference only; it labels Anchor C as master, conflicting with source code)

The local upload bundle preserves these files under `Dataset/`, `Results/`, and `Hardware/`. Copy those folders into the repository root and commit them. The original CSV includes 198 entirely blank trailing rows; its cleaned copy removes only those blank rows. The Excel workbook and CSV disagree on 250 zone labels. Keep both dataset versions until the project team confirms the intended labels.

## Intentionally withheld

- Seven Joblib/Pickle model binaries. Recreate them from the scripts after resolving the dataset-label discrepancy and record Python, scikit-learn, and Joblib versions. Do not load untrusted pickle files.
- Original poster and presentation. They contain contributor names and student IDs. Obtain team consent and create redacted publication copies before adding them.

## Remaining implementation gaps

The archive does not include the final ESP32-S3 LoRa tag firmware, Android application source, or editable schematic/PCB design files. The included `ECHO_TAG_FINAL.ino` is an earlier BLE scanner and Wi-Fi captive-portal prototype, not the final LoRa tag implementation.

The current dataset contains only Anchor A rows while the live gateway pools measurements across A, B, and C. This train/inference feature-distribution mismatch still needs end-to-end validation.
