
import cv2
import mediapipe as mp
import win32com.client
import pythoncom
import threading
import queue

# Voice message queue
voice_queue = queue.Queue()


# Windows voice function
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

                print("VOICE OUTPUT:", message)
                speaker.Speak(message)

            except Exception as error:
                print("Voice error:", error)

            finally:
                voice_queue.task_done()

    except Exception as error:
        print("Voice engine error:", error)

    finally:
        pythoncom.CoUninitialize()


# Start voice thread
voice_thread = threading.Thread(
    target=voice_worker,
    daemon=True
)
voice_thread.start()


# MediaPipe initialization
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)


# Webcam initialization
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Camera not detected!")
    voice_queue.put(None)
    raise SystemExit


print("HAND GESTURE RECOGNITION STARTED")
print("WINDOWS VOICE OUTPUT READY")
print("Press Q or ESC to exit")


# Gesture tracking
candidate_gesture = ""
candidate_count = 0
last_gesture = ""

REQUIRED_FRAMES = 8


# Gesture recognition function
def recognize_gesture(lm):

    thumb = lm[4].x < lm[3].x

    index = lm[8].y < lm[6].y
    middle = lm[12].y < lm[10].y
    ring = lm[16].y < lm[14].y
    pinky = lm[20].y < lm[18].y

    fingers = [index, middle, ring, pinky]
    count = sum(fingers)

    if count == 4:
        return "OPEN PALM", "Hello"

    if count == 0:
        if thumb:
            return "THUMB UP", "Good job"
        return "CLOSED FIST", "Help me"

    if index and middle and not ring and not pinky:
        return "VICTORY SIGN", "Thank you"

    if index and not middle and not ring and not pinky:
        return "ONE FINGER", "Yes"

    if index and middle and ring and not pinky:
        return "THREE FINGERS", "Three"

    if middle and not index and not ring and not pinky:
        return "MIDDLE FINGER", "Middle finger"

    if pinky and not index and not middle and not ring:
        return "PINKY FINGER", "Pinky"

    if index and pinky and not middle and not ring:
        return "ROCK SIGN", "Rock and roll"

    return "GESTURE NOT RECOGNIZED", ""


# Main webcam loop
try:

    while True:

        success, frame = camera.read()

        if not success:
            print("Camera reading failed!")
            break

        frame = cv2.flip(frame, 1)

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        results = hands.process(rgb_frame)

        current_gesture = "NO HAND DETECTED"
        speech = ""

        if results.multi_hand_landmarks:

            hand_landmarks = results.multi_hand_landmarks[0]

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            current_gesture, speech = recognize_gesture(
                hand_landmarks.landmark
            )

        # Display gesture
        cv2.putText(
            frame,
            current_gesture,
            (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        # Detect a new gesture
        if speech:

            if current_gesture == candidate_gesture:
                candidate_count += 1

            else:
                candidate_gesture = current_gesture
                candidate_count = 1

            if candidate_count >= REQUIRED_FRAMES:

                if current_gesture != last_gesture:

                    print("NEW GESTURE:", current_gesture)
                    print("SPEAKING:", speech)

                    voice_queue.put(speech)

                    last_gesture = current_gesture

        else:

            candidate_gesture = ""
            candidate_count = 0
            last_gesture = ""

        # Display webcam
        cv2.imshow(
            "Hand Gesture Recognition with Voice",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q") or key == 27:
            break


finally:

    camera.release()
    cv2.destroyAllWindows()
    hands.close()

    voice_queue.put(None)

    print("HAND GESTURE RECOGNITION STOPPED")
