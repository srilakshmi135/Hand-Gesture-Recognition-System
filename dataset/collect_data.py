
import cv2
import mediapipe as mp
import csv
import os
import math

# Dataset location
DATASET_DIR = "dataset/raw"
CSV_FILE = os.path.join(DATASET_DIR, "gesture_data.csv")

os.makedirs(DATASET_DIR, exist_ok=True)

# Gesture labels
GESTURES = {
    "1": "OPEN_PALM",
    "2": "VICTORY_SIGN",
    "3": "ONE_FINGER",
    "4": "THREE_FINGERS",
    "5": "FOUR_FINGERS",
    "6": "CLOSED_FIST"
}

# MediaPipe setup
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Webcam not found!")
    hands.close()
    raise SystemExit

# Create CSV file with column names
if not os.path.exists(CSV_FILE):
    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.writer(file)

        columns = ["label"]

        for i in range(21):
            columns.extend([
                f"x{i}",
                f"y{i}",
                f"z{i}"
            ])

        writer.writerow(columns)

selected_gesture = None
saved_count = 0

print("\nGESTURE DATASET COLLECTION")
print("--------------------------")
print("1 - Open Palm")
print("2 - Victory Sign")
print("3 - One Finger")
print("4 - Three Fingers")
print("5 - Four Fingers")
print("6 - Closed Fist")
print("SPACE - Save current hand sample")
print("Q - Quit")

try:
    while True:

        success, frame = camera.read()

        if not success:
            print("Camera reading failed!")
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = hands.process(rgb)

        current_landmarks = None

        if results.multi_hand_landmarks:

            hand_landmarks = results.multi_hand_landmarks[0]

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            current_landmarks = hand_landmarks.landmark

        # Display selected gesture
        label_text = selected_gesture or "Select a gesture (1-6)"

        cv2.putText(
            frame,
            "Gesture: " + label_text,
            (10, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "SPACE: Save | Q: Quit",
            (10, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

        cv2.imshow("Gesture Dataset Collection", frame)

        key = cv2.waitKey(1) & 0xFF

        # Select gesture
        if key in [ord(str(i)) for i in range(1, 7)]:
            selected_gesture = GESTURES[chr(key)]
            print("Selected:", selected_gesture)

        # Save hand landmarks
        elif key == 32:

            if selected_gesture is None:
                print("Please select a gesture first!")

            elif current_landmarks is None:
                print("No hand detected!")

            else:
                # Normalize landmarks relative to wrist
                wrist = current_landmarks[0]

                coordinates = []

                for landmark in current_landmarks:
                    coordinates.extend([
                        landmark.x - wrist.x,
                        landmark.y - wrist.y,
                        landmark.z - wrist.z
                    ])

                scale = max(abs(value) for value in coordinates)

                if scale > 0:
                    coordinates = [
                        value / scale for value in coordinates
                    ]

                with open(CSV_FILE, "a", newline="") as file:
                    writer = csv.writer(file)
                    writer.writerow([selected_gesture] + coordinates)

                saved_count += 1

                print(
                    f"Saved {selected_gesture} sample. "
                    f"Total this session: {saved_count}"
                )

        elif key == ord("q"):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
    hands.close()

print("Dataset collection stopped.")
print("Samples saved this session:", saved_count)
print("Dataset file:", CSV_FILE)
