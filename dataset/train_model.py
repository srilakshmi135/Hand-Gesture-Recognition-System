
import os
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix

# File paths
DATASET_PATH = "dataset/raw/gesture_data.csv"
MODEL_PATH = "models/gesture_model.joblib"

print("Loading gesture dataset...")

# Load dataset
data = pd.read_csv(DATASET_PATH)

# Separate input features and output labels
X = data.drop("label", axis=1)
y = data["label"]

# Convert all feature columns to numeric
X = X.apply(pd.to_numeric, errors="coerce")

# Check for missing or invalid values
if X.isnull().any().any():
    raise ValueError("Dataset contains missing or invalid feature values.")

if y.isnull().any():
    raise ValueError("Dataset contains missing labels.")

print("Total samples:", len(data))
print("Number of features:", X.shape[1])
print("Gesture classes:", sorted(y.unique()))

# Split dataset into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining Random Forest model...")

# Create classifier
model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)

# Train model
model.fit(X_train, y_train)

# Predict test data
predictions = model.predict(X_test)

# Evaluate model
accuracy = accuracy_score(y_test, predictions)

print("\n========== MODEL RESULTS ==========")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))
print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

# Save trained model
os.makedirs("models", exist_ok=True)

joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully!")
print("Model location:", MODEL_PATH)
