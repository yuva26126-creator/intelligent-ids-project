
import os
import numpy as np
import pandas as pd
import joblib
import tensorflow as tf

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, classification_report

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv1D, MaxPooling1D, LSTM, Dense, Dropout
from tensorflow.keras.utils import to_categorical

print("CNN-LSTM Model Training Started")

# 1. Load processed dataset
data = pd.read_csv("processed_ids.csv", low_memory=False)

print("Dataset Shape:", data.shape)

# 2. Find target column
label_column = next(
    (col for col in data.columns if col.strip().lower() == "label"),
    None
)

if label_column is None:
    raise ValueError("Label column not found in dataset!")

# 3. Separate features and labels
y = data[label_column]

valid_rows = y.notna()

X = data.drop(columns=[label_column])
X = X.loc[valid_rows]

y = y.loc[valid_rows].astype(str).str.strip()

# Convert features into numeric values
X = X.apply(pd.to_numeric, errors="coerce")

# Replace infinite values and remove empty columns
X = X.replace([np.inf, -np.inf], np.nan)
X = X.dropna(axis=1, how="all")

# Remove rows with missing labels
valid_rows = y.notna()
X = X.loc[valid_rows]
y = y.loc[valid_rows]

# Fill missing feature values
X = X.fillna(X.median()).astype("float32")

print("Features:", X.shape[1])
print("Classes:", y.nunique())

# 4. Encode attack labels
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)

if len(encoder.classes_) < 2:
    raise ValueError("At least two classes are required for training.")

y_categorical = to_categorical(y_encoded)

# 5. Split dataset
counts = np.bincount(y_encoded)
stratify_values = y_encoded if counts.min() >= 2 else None

X_train, X_test, y_train, y_test = train_test_split(
    X, y_categorical,
    test_size=0.2,
    random_state=42,
    stratify=stratify_values
)

# 6. Feature scaling
scaler = StandardScaler()

X_train = scaler.fit_transform(X_train).astype("float32")
X_test = scaler.transform(X_test).astype("float32")

# 7. Reshape for CNN-LSTM
X_train = X_train.reshape(X_train.shape[0], X_train.shape[1], 1)
X_test = X_test.reshape(X_test.shape[0], X_test.shape[1], 1)

# 8. Build CNN-LSTM model
model = Sequential([
    tf.keras.Input(shape=(X_train.shape[1], 1)),

    Conv1D(64, kernel_size=3, activation="relu", padding="same"),
    MaxPooling1D(pool_size=2),

    LSTM(32),

    Dropout(0.3),

    Dense(64, activation="relu"),
    Dense(y_categorical.shape[1], activation="softmax")
])

model.compile(
    optimizer="adam",
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

model.summary()

# 9. Train model
history = model.fit(
    X_train,
    y_train,
    epochs=5,
    batch_size=256,
    validation_split=0.2,
    verbose=1
)

# 10. Evaluate model
predictions = model.predict(X_test, batch_size=256)
y_pred = np.argmax(predictions, axis=1)
y_true = np.argmax(y_test, axis=1)

accuracy = accuracy_score(y_true, y_pred)

print("\nModel Accuracy:", accuracy * 100, "%")

print("\nClassification Report:")
print(classification_report(
    y_true,
    y_pred,
    labels=np.arange(len(encoder.classes_)),
    target_names=encoder.classes_,
    zero_division=0
))

# 11. Save trained model and supporting files
os.makedirs("models", exist_ok=True)

model.save("models/cnn_lstm_model.keras")
joblib.dump(scaler, "models/scaler.pkl")
joblib.dump(encoder, "models/label_encoder.pkl")
joblib.dump(list(X.columns), "models/feature_columns.pkl")

print("\nCNN-LSTM Model Training Completed!")
print("Model Saved Successfully!")
