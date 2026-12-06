
import numpy as np
import pandas as pd
import joblib
import tensorflow as tf
import os

from ncm import NextConceptModel

print("CNN-LSTM + NCM Attack Prediction Started")

# 1. Load trained CNN-LSTM model
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

model_path = os.path.join(
    BASE_DIR, "models", "cnn_lstm_model.keras"
)

model = tf.keras.models.load_model(model_path)

# 2. Load preprocessing files
scaler = joblib.load("models/scaler.pkl")
encoder = joblib.load("models/label_encoder.pkl")
feature_columns = joblib.load("models/feature_columns.pkl")

# 3. Initialize NCM
ncm = NextConceptModel(threshold=0.70)


# 4. Prediction function
def predict_attack(input_data):

    if isinstance(input_data, dict):
        input_data = pd.DataFrame([input_data])
    else:
        input_data = pd.DataFrame(input_data)

    # Match training features
    input_data = input_data.reindex(
        columns=feature_columns
    )

    # Convert to numeric
    input_data = input_data.apply(
        pd.to_numeric, errors="coerce"
    )

    # Handle missing values
    input_data = input_data.replace(
        [np.inf, -np.inf], np.nan
    )

    input_data = input_data.fillna(
        input_data.median()
    ).astype("float32")

    # Scale features
    scaled_data = scaler.transform(
        input_data
    ).astype("float32")

    # Reshape for CNN-LSTM
    scaled_data = scaled_data.reshape(
        scaled_data.shape[0],
        scaled_data.shape[1],
        1
    )

    # 5. NCM-based pattern checking
    ncm_results = ncm.detect_new_pattern(
        model, scaled_data
    )

    results = []

    for item in ncm_results:

        class_id = item["prediction"]

        attack_name = encoder.inverse_transform(
            [class_id]
        )[0]

        confidence = item["confidence"] * 100

        if item["status"] == "Unknown Pattern":

            status = "Unknown / Suspicious"
            action = "Alert - Further Investigation Required"

        elif attack_name.upper() == "BENIGN":

            status = "Normal Traffic"
            action = "No Action Required"

        else:

            status = "Known Attack Detected"
            action = "Security Alert"

        results.append({
            "prediction": attack_name,
            "confidence": round(confidence, 2),
            "status": status,
            "action": action
        })

    return results


# 6. Test using processed dataset
if __name__ == "__main__":

    if not os.path.exists("processed_ids.csv"):
        raise FileNotFoundError(
            "processed_ids.csv not found!"
        )

    data = pd.read_csv(
        "processed_ids.csv",
        low_memory=False
    )

    label_column = next(
        (c for c in data.columns
         if c.strip().lower() == "label"),
        None
    )

    if label_column is None:
        raise ValueError("Label column not found!")

    sample = data.drop(
        columns=[label_column]
    ).iloc[[0]]

    result = predict_attack(sample)

    print("\nNCM Prediction Results:")

    for item in result:

        print("Attack Type:", item["prediction"])
        print("Confidence:", item["confidence"], "%")
        print("Detection Status:", item["status"])
        print("Response:", item["action"])

    print("\nCNN-LSTM + NCM Testing Completed!")
