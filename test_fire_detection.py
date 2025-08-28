import cv2
from fire_detection import detect_fire_color

print("[TEST] Starting fire detection webcam test...")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("[ERROR] Could not open webcam.")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Failed to capture frame.")
        break

    fire_detected, fire_frame = detect_fire_color(frame)

    if fire_detected:
        cv2.putText(fire_frame, "🔥 FIRE DETECTED!", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
        print("[ALERT] Fire detected!")

    cv2.imshow("Fire Detection Test", fire_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
