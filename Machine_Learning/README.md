# Machine learning

## Scripts

- example.py: trains a Random Forest zone classifier and saves a model plus label encoder.
- train_obstacle_classifier.py: trains the obstacle classifier and label encoder.
- distance_model.py: trains a direct-distance regressor.
- log_distance_model.py: trains a log10(distance) Random Forest regressor; the imported copy saves the filename expected by the gateway.
- echo_tag_predictor.py: combined zone, obstacle and log-distance inference for one RF sample.
- distance_test.py and test_single_prediction.py: example single-sample predictions.
- Model_plot_results.py: evaluates saved estimators and produces plots.

## Prepare the dataset

From the repository root, run:

    python Dataset/prepare_dataset.py

This creates Machine_Learning/master_dataset.csv. Then change into this directory and run the training scripts:

    cd Machine_Learning
    python example.py
    python train_obstacle_classifier.py
    python log_distance_model.py

The trained files expected by the gateway are zone_classifier_model.pkl, zone_label_encoder.pkl, obstacle_classifier_model.pkl, obstacle_label_encoder.pkl, and log_distance_regressor_model.pkl.

The original model artifacts are not included. Recreate them from the included dataset instead. Pickle/joblib files can execute code when deserialized, so only load models you have trained or otherwise trust. The archive did not record package versions; exact historical model reproduction is therefore not guaranteed.

The scripts use row-level random train/test splits. Do not treat those scores as evidence of generalization to new rooms, collection sessions, tags or anchors. Use grouped holdouts for a stronger evaluation.