
import cv2
import mediapipe as mp
import threading
import queue
import win32com.client
import pythoncom

from recognition.gesture_recognition import recognize_gesture


class RecognitionService:

    def __init__(self):
        self.running = False
        self.thread = None

        self.latest_gesture = "Waiting for gesture..."
        self.latest_speech = ""

        self.lock = threading.Lock()
        self.voice_queue = queue.Queue()

        self.candidate_gesture = ""
        self.candidate_count = 0
        self.last_gesture = ""

        self.required_frames = 8

    def voice_worker(self):
        pythoncom.CoInitialize()

        try:
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            speaker.Rate = 0
            speaker.Volume = 100

            while True:
                message = self.voice_queue.get()

                try:
                    if message is None:
                        break

                    speaker.Speak(message)

                except Exception as error:
                    print("Voice Error:", error)

                finally:
                    self.voice_queue.task_done()

        finally:
            pythoncom.CoUninitialize()

    def start(self):

        if self.running:
            return False

        self.running = True

        self.thread = threading.Thread(
            target=self.run_camera,
            daemon=True
        )

        self.thread.start()

        return True

    def run_camera(self):

        mp_hands = mp.solutions.hands
        mp_draw = mp.solutions.drawing_utils

        hands = mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

        camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not camera.isOpened():
            with self.lock:
                self.latest_gesture = "Webcam not found"

            self.running = False
            hands.close()
            return

        voice_thread = threading.Thread(
            target=self.voice_worker,
            daemon=True
        )

        voice_thread.start()

        try:
            while self.running:

                success, frame = camera.read()

                if not success:
                    break

                frame = cv2.flip(frame, 1)

                rgb_frame = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                results = hands.process(rgb_frame)

                if results.multi_hand_landmarks:

                    hand_landmarks = results.multi_hand_landmarks[0]

                    mp_draw.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS
                    )

                    current_gesture, speech = recognize_gesture(
                        hand_landmarks
                    )

                    if speech:

                        if current_gesture == self.candidate_gesture:
                            self.candidate_count += 1

                        else:
                            self.candidate_gesture = current_gesture
                            self.candidate_count = 1

                        if self.candidate_count >= self.required_frames:

                            if current_gesture != self.last_gesture:

                                self.voice_queue.put(speech)

                                self.last_gesture = current_gesture

                                with self.lock:
                                    self.latest_gesture = current_gesture
                                    self.latest_speech = speech

                    else:
                        self.candidate_gesture = ""
                        self.candidate_count = 0
                        self.last_gesture = ""

                else:
                    self.candidate_gesture = ""
                    self.candidate_count = 0
                    self.last_gesture = ""

                cv2.imshow(
                    "GestureVoice Recognition",
                    frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

        finally:

            self.running = False

            camera.release()
            cv2.destroyAllWindows()
            hands.close()

            self.voice_queue.put(None)
            voice_thread.join()

    def stop(self):

        self.running = False

        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=5)

        return True

    def get_status(self):

        with self.lock:
            return {
                "running": self.running,
                "gesture": self.latest_gesture,
                "speech": self.latest_speech
            }


recognition_service = RecognitionService()
