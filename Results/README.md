# Saved result data

The original archive supplied the distance-prediction CSV and four result PNG files. They were inspected locally, but neither the CSV nor images have been committed to this repository yet.

Derived from the supplied confusion-matrix images: zone classification 452/454 (99.56%) and obstacle classification 378/454 (83.26%). The PowerPoint separately reports 88.2% zone accuracy for a 97/110 test set. Do not merge those values; see Documentation/PROJECT_AUDIT.md.

The saved distance prediction CSV yields MAE 3.6186 m, RMSE 17.0724 m and R² 0.97696, with a maximum absolute error of 204.7132 m at an actual distance of 350 m. These values are calculated from saved predictions, not a fresh evaluation.