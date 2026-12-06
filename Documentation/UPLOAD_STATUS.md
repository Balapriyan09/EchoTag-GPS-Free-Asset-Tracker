# GitHub publication status

## Committed

- Compressed source master CSV: `Dataset/master_dataset.csv.xz`
- Preparation helper: `Dataset/prepare_dataset.py`, which removes only fully blank rows and writes the working CSV to the ML folder
- Vector redraw of the supplied architecture illustration: `Hardware/Architecture_flow_reference.svg`
- Anchor firmware snapshots, Raspberry Pi UDP/MQTT gateway, UDP test sender and ML source scripts
- Dataset, hardware, ML, project audit and publication documentation

## Dataset details

The original CSV from the ZIP has 2,466 data rows including 198 entirely blank trailing rows and 23 columns. The helper skips those fully blank records and produces a working file with 2,268 populated rows and 23 columns. No feature or target labels are changed by the helper.

The Excel workbook in the archive has the same 2,268 records but differs on 250 `zone_label` entries: for 5 m `OBSTRUCTED_MID` rows, CSV labels are `MID` and workbook labels are `NEAR`. The included training scripts use the CSV. The workbook is not required for the current training pipeline and is not committed.

The dataset contains only Anchor A observations. The live gateway can pool A/B/C measurements, so this mismatch still needs validation.

## Intentionally not included

- Seven Joblib/Pickle model binaries. Recreate them from the checked-in scripts; load only model files that you trust.
- Original poster and PowerPoint. They contain contributor names and student IDs; obtain team consent and make redacted public copies first.
- Final ESP32-S3 LoRa tag firmware, Android app source, editable schematics, PCB design, BOM and Gerbers. These were not present in the supplied ZIP.

## Architecture note

The supplied diagram labels Anchor C as the master node, while the checked-in Anchor A firmware and main presentation identify Anchor A as master/aggregator. The committed SVG is a vector redraw of the supplied diagram, marked as a reference rather than the verified current topology. Correct the master identity before presenting it as the final architecture.
