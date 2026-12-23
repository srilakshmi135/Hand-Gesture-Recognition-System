
import cv2
import mediapipe as mp
import win32com.client
import pythoncom
import threading
import queue
import math

voice_queue = queue.Queue()


def voice_worker():
    pythoncom.CoInitialize()
    try:
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        speaker.Rate = 0
        speaker.Volume = 100

        while True:
            message = voice_queue.get()
            try:
                if message is None:
                    break
                speaker.Speak(message)
            except Exception as error:
                print("Voice Error:", error)
            finally:
                voice_queue.task_done()
    finally:
        pythoncom.CoUninitialize()


voice_thread = threading.Thread(target=voice_worker, daemon=True)
voice_thread.start()

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)


def distance(lm, a, b):
    return math.hypot(
        lm[a].x - lm[b].x,
        lm[a].y - lm[b].y
    )


def recognize_gesture(hand_landmarks):
    lm = hand_landmarks.landmark

    index = lm[8].y < lm[6].y
    middle = lm[12].y < lm[10].y
    ring = lm[16].y < lm[14].y
    pinky = lm[20].y < lm[18].y

    count = sum([index, middle, ring, pinky])

    # Thumb extended: tip is farther from index MCP
    # than the thumb IP joint is.
    thumb = distance(lm, 4, 5) > distance(lm, 3, 5) * 1.10

    # OPEN PALM: all five fingers extended
    if count == 4 and thumb:
        return "OPEN PALM", "Hello"

    # FOUR FINGERS: thumb folded
    if count == 4 and not thumb:
        return "FOUR FINGERS", "Four fingers"

    # VICTORY SIGN
    if index and middle and not ring and not pinky:
        return "VICTORY SIGN", "Thank you"

    # THREE FINGERS
    if index and middle and ring and not pinky:
        return "THREE FINGERS", "Three"

    # ONE FINGER
    if index and not middle and not ring and not pinky:
        return "ONE FINGER", "Yes"

    # MIDDLE FINGER
    if middle and not index and not ring and not pinky:
        return "MIDDLE FINGER", "Stop"

    # PINKY
    if pinky and not index and not middle and not ring:
        return "PINKY FINGER", "Pinky"

    # ROCK SIGN
    if index and pinky and not middle and not ring:
        return "ROCK SIGN", "Rock and roll"

    # THUMBS UP
    if count == 0 and lm[4].y < lm[3].y:
        return "THUMBS UP", "Good job"

    # CLOSED FIST
    if count == 0:
        return "CLOSED FIST", "Help me"

    return "GESTURE NOT RECOGNIZED", ""


camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Webcam not found!")
    voice_queue.put(None)
    voice_thread.join()
    hands.close()
    raise SystemExit

candidate_gesture = ""
candidate_count = 0
last_gesture = ""
REQUIRED_FRAMES = 8

print("Hand Gesture Recognition Started!")
print("Press Q to stop.")

try:
    while True:
        success, frame = camera.read()

        if not success:
            print("Camera reading failed!")
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb_frame)

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            current_gesture, speech = recognize_gesture(hand_landmarks)

            cv2.putText(
                frame,
                current_gesture,
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 0),
                2
            )

            if speech:
                if current_gesture == candidate_gesture:
                    candidate_count += 1
                else:
                    candidate_gesture = current_gesture
                    candidate_count = 1

                if candidate_count >= REQUIRED_FRAMES:
                    if current_gesture != last_gesture:
                        print("NEW GESTURE:", current_gesture)
                        print("VOICE SPEAKING:", speech)
                        voice_queue.put(speech)
                        last_gesture = current_gesture
            else:
                candidate_gesture = ""
                candidate_count = 0
                last_gesture = ""

        else:
            candidate_gesture = ""
            candidate_count = 0
            last_gesture = ""

        cv2.imshow("Hand Gesture Recognition with Voice", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    camera.release()
    cv2.destroyAllWindows()
    hands.close()
    voice_queue.put(None)
    voice_thread.join()
    print("Hand Gesture Recognition Stopped!")
