# sound_alert.py
import speech_recognition as sr

def detect_emergency_word():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)  # Noise reduction
        print("[INFO] Listening for emergency words...")

        try:
            audio = recognizer.listen(source, timeout=3, phrase_time_limit=3)
            text = recognizer.recognize_google(audio).lower()
            print(f"[DEBUG] Heard: {text}")

            if "help" in text or "fire" in text:
                return True
            else:
                return False

        except sr.WaitTimeoutError:
            return False
        except sr.UnknownValueError:
            return False
        except sr.RequestError:
            print("[ERROR] Speech recognition service not available.")
            return False
