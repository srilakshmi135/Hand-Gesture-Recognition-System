
import os
import joblib
import pandas as pd
import numpy as np

# =====================================
# LOAD TRAINED ML MODEL
# =====================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "gesture_model.joblib"
)

model = joblib.load(MODEL_PATH)

print("Random Forest Model Loaded Successfully!")


# =====================================
# GESTURE MESSAGES
# =====================================

GESTURE_MESSAGES = {
    "OPEN_PALM": ("OPEN PALM", "Hello"),
    "VICTORY_SIGN": ("VICTORY SIGN", "Thank you"),
    "ONE_FINGER": ("ONE FINGER", "Yes"),
    "THREE_FINGERS": ("THREE FINGERS", "Three"),
    "FOUR_FINGERS": ("FOUR FINGERS", "Four fingers"),
    "CLOSED_FIST": ("CLOSED FIST", "Help me")
}


# =====================================
# FEATURE EXTRACTION
# =====================================

def extract_features(hand_landmarks):

    landmarks = hand_landmarks.landmark

    wrist = landmarks[0]

    coordinates = []

    for landmark in landmarks:

        coordinates.extend([
            landmark.x - wrist.x,
            landmark.y - wrist.y,
            landmark.z - wrist.z
        ])

    # Normalize exactly as in dataset collection
    scale = max(abs(value) for value in coordinates)

    if scale > 0:

        coordinates = [
            value / scale for value in coordinates
        ]

    if len(coordinates) != 63:
        raise ValueError("Expected 63 hand landmark features.")

    if not np.isfinite(coordinates).all():
        raise ValueError("Invalid landmark values detected.")

    feature_names = [
        f"{axis}{i}"
        for i in range(21)
        for axis in ("x", "y", "z")
    ]

    features = pd.DataFrame(
        [coordinates],
        columns=feature_names
    )

    return features


# =====================================
# GESTURE PREDICTION
# =====================================

def recognize_gesture(hand_landmarks):

    try:

        features = extract_features(hand_landmarks)

        prediction = model.predict(features)[0]

        probabilities = model.predict_proba(features)[0]

        confidence = float(np.max(probabilities))

        print(
            "Prediction:",
            prediction,
            "| Confidence:",
            round(confidence * 100, 2), "%"
        )

        if confidence < 0.30:
            return "GESTURE NOT RECOGNIZED", ""

        return GESTURE_MESSAGES.get(
            prediction,
            ("GESTURE NOT RECOGNIZED", "")
        )

    except Exception as error:

        print("Gesture Recognition Error:", error)

        return "GESTURE NOT RECOGNIZED", ""
