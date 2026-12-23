
import win32com.client
import pythoncom
import time

print("Starting Windows voice test...")

pythoncom.CoInitialize()

try:
    speaker = win32com.client.Dispatch("SAPI.SpVoice")

    speaker.Rate = 0
    speaker.Volume = 100

    messages = [
        "Hello",
        "Thank you",
        "Good job",
        "Help me",
        "Welcome",
        "Nice to meet you",
        "Have a great day"
    ]

    for message in messages:
        print("Speaking:", message)

        speaker.Speak(message)

        time.sleep(0.5)

    print("All voice messages completed!")

except Exception as error:
    print("VOICE ERROR:", error)

finally:
    pythoncom.CoUninitialize()
