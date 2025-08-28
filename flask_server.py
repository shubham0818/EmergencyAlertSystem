from flask import Flask, render_template, redirect, url_for, Response
import os
import cv2
import threading
import importlib

app = Flask(__name__)

# Global detection thread
detection_thread = None
running = False

# Import main.py as a module (not subprocess)
import main   # your updated main.py must be import-safe (no infinite loop at import)


# Home
@app.route("/")
def home():
    return render_template("home.html")


# Dashboard
@app.route("/dashboard")
def dashboard():
    # Read system status
    if os.path.exists("status.txt"):
        with open("status.txt", "r") as f:
            status = f.read().strip()
    else:
        status = "Unknown"

    # Read recent alerts
    if os.path.exists("alerts.txt"):
        with open("alerts.txt", "r") as f:
            alerts = [line.strip() for line in f.readlines()]
    else:
        alerts = []

    # Status class mapping
    if "fire detected" in status.lower():
        status_class = "danger"
    elif "emergency sound detected" in status.lower():
        status_class = "warning"
    elif "safe" in status.lower():
        status_class = "safe"
    else:
        status_class = "unknown"

    return render_template(
        "dashboard.html",
        status=status,
        status_class=status_class,
        alerts=alerts,
        running=running
    )


# About
@app.route("/about")
def about():
    return render_template("about.html")


# ✅ Start Detection
@app.route("/start")
def start_detection():
    global detection_thread, running

    if not running:
        running = True

        # Reload main module to reset variables
        importlib.reload(main)

        def run_detection():
            main.running = True
            main.run_detection()  # we will add a function in main.py

        detection_thread = threading.Thread(target=run_detection, daemon=True)
        detection_thread.start()

    return redirect(url_for("dashboard"))


# ✅ Stop Detection
@app.route("/stop")
def stop_detection():
    global running
    if running:
        main.running = False
        running = False
    return redirect(url_for("dashboard"))


# ✅ Video Feed
def gen_frames():
    while True:
        if main.last_frame is not None:
            _, buffer = cv2.imencode('.jpg', main.last_frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


@app.route("/video_feed")
def video_feed():
    return Response(gen_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")


if __name__ == "__main__":
    app.run(debug=True, threaded=True)
