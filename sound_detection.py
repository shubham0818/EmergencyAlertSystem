import speech_recognition as sr

def detect_help():
    """
    Continuously listens to the microphone and checks if the word 'help' is detected.
    Returns True if detected, otherwise False.
    """
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    with mic as source:
        recognizer.adjust_for_ambient_noise(source)  # Reduce background noise
        print("[INFO] Listening for 'help'...")

        try:
            audio = recognizer.listen(source, timeout=3, phrase_time_limit=3)  # Capture speech
            text = recognizer.recognize_google(audio).lower()  # Convert to text
            print(f"[DEBUG] Heard: {text}")

            if "help" in text:
                return True
        except sr.WaitTimeoutError:
            pass  # No speech detected within timeout
        except sr.UnknownValueError:
            pass  # Could not understand
        except sr.RequestError:
            print("[ERROR] Speech Recognition service unavailable")

    return False

