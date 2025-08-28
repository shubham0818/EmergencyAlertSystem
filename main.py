import cv2
import datetime
import time
import platform
import threading
import speech_recognition as sr
from fire_detection import detect_fire_color
from telegram_alert import send_telegram_alert
import warnings

# Ignore YOLO warnings
warnings.filterwarnings("ignore", category=FutureWarning)

# 🔊 Sound alert
if platform.system() == 'Windows':
    import winsound
    def play_beep():
        winsound.Beep(1000, 500)
else:
    def play_beep():
        print("\a")

# File Operations
def write_status(message):
    with open("status.txt", "w") as f:
        f.write(message)

def log_alert(message):
    with open("alerts.txt", "a") as f:
        f.write(message + "\n")

# Global variables
sound_status_expire_time = 0
last_sound_status = "Safe"
last_frame = None    # 🔹 Store processed frame for Flask
running = False      # 🔹 Controlled by Flask (start/stop)

# 🎤 Sound Detection Thread
def sound_detection():
    global sound_status_expire_time, last_sound_status, running
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    print("[INFO] Microphone activated for sound detection...")

    keywords = ["help", "emergency", "danger", "fire", "accident"]

    while running:
        try:
            with mic as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
                print("[INFO] Listening for keywords...")
                audio = recognizer.listen(source, phrase_time_limit=4)

            try:
                text = recognizer.recognize_google(audio).lower()
                print(f"[DEBUG] Heard: {text}")

                for word in keywords:
                    if word in text:
                        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        print(f"[{timestamp}] 🔊 ALERT: Emergency sound detected ({word})!")

                        # ✅ Save keyword in status
                        last_sound_status = f"Emergency Sound Detected - {word}"
                        write_status(last_sound_status)
                        sound_status_expire_time = time.time() + 15

                        send_telegram_alert(f"🔊 Emergency sound detected at {timestamp} (Keyword: {word})")
                        play_beep()
                        log_alert(f"{timestamp} - EMERGENCY SOUND DETECTED - {word}")
                        break

            except sr.UnknownValueError:
                print("[DEBUG] Could not understand audio")
                continue

        except sr.RequestError as e:
            print(f"[ERROR] Speech Recognition service failed: {e}")
            break

# 🎥 Fire Detection + Video Loop
def run_detection():
    global last_frame, running, sound_status_expire_time, last_sound_status

    print("[INFO] Attempting to open webcam...")
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("[ERROR] Could not access webcam.")
        return

    print("[INFO] Webcam connected successfully.")
    print("[INFO] Starting Fire + Sound Detection System...")

    # Start sound detection in background
    sound_thread = threading.Thread(target=sound_detection, daemon=True)
    sound_thread.start()

    last_alert_time = 0
    cooldown_seconds = 10
    status_expire_time = 0

    while running:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to read frame from webcam.")
            break

        fire_detected, fire_frame = detect_fire_color(frame)

        if fire_detected:
            cv2.putText(fire_frame, "🔥 FIRE DETECTED!", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 3)

            write_status("Fire Detected")
            status_expire_time = time.time() + 5

            current_time = time.time()
            if current_time - last_alert_time >= cooldown_seconds:
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] 🔥 ALERT: Fire detected!")

                image_name = f"fire_snapshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                cv2.imwrite(image_name, frame)
                print(f"[INFO] Snapshot saved: {image_name}")

                send_telegram_alert(f"🔥 Fire detected at {timestamp}! Snapshot: {image_name}")
                play_beep()
                last_alert_time = current_time

                log_alert(f"{timestamp} - FIRE DETECTED - {image_name}")
        else:
            if time.time() < sound_status_expire_time:
                write_status(last_sound_status)
            elif time.time() > status_expire_time:
                write_status("Safe")

        # 🔹 Save frame for Flask dashboard stream
        last_frame = fire_frame.copy()

    cap.release()
    print("[INFO] Detection stopped cleanly.")


# Prevent auto-run on import
if __name__ == "__main__":
    running = True
    run_detection()
