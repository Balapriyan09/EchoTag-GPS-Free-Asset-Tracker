# GitHub publication status

## Committed in this update

- `Dataset/master_dataset.csv.xz`: cleaned working copy of the supplied master CSV (2,268 populated rows, 23 columns)
- `Dataset/prepare_dataset.py`: standard-library XZ extraction helper that writes to the ML scripts' expected input path
- `Hardware/Architecture_flow_reference.svg`: vector redraw of the architecture diagram supplied in the ZIP, with a clear warning about the master-anchor discrepancy
- Updated dataset, hardware, ML and root documentation

## Dataset note

The source ZIP's CSV had 198 completely blank trailing rows; those alone were removed from the committed working copy. The CSV has 2,268 records and 23 columns. The accompanying Excel workbook has 2,268 records but differs on 250 `zone_label` entries: at 5 m with condition `OBSTRUCTED_MID`, CSV labels are `MID` and workbook labels are `NEAR`. The checked-in training copy uses the CSV labels. Confirm the intended label rule with the team before treating it as approved ground truth.

The available dataset contains only Anchor A observations. The live gateway can pool A/B/C measurements; this mismatch still needs validation.

## Intentionally not included

- Seven Joblib/Pickle model binaries. Recreate them from the checked-in scripts; load only model files that you trust.
- Original presentation and poster. They contain contributor names and student IDs; obtain team consent and make redacted public copies first.
- Final ESP32-S3 LoRa tag firmware, Android app source, editable schematics, PCB design, BOM and Gerbers. These were not present in the supplied ZIP.

The vector diagram is a redraw of the supplied high-level architecture illustration, not an electrical schematic. It retains the diagram's Anchor C master label as historical source content, while prominently documenting that the checked-in firmware identifies Anchor A as master.
