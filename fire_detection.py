import torch
import cv2
import numpy as np

# Load YOLOv5 model (make sure fire_model.pt is in the correct location)
model = torch.hub.load('yolov5', 'custom', path='fire_model.pt', source='local')
model.conf = 0.4  # Confidence threshold (adjust as needed)

def detect_fire_color(frame):
    """
    Detect fire using YOLOv5.
    Returns:
        fire_detected (bool): True if fire is detected
        annotated_frame (image): Frame with bounding boxes
    """
    # Convert frame to RGB for YOLOv5
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Run detection
    results = model(img_rgb)

    # Parse results
    fire_detected = False
    annotated_frame = np.squeeze(results.render())  # Draw bounding boxes

    for *box, conf, cls in results.xyxy[0]:
        label = model.names[int(cls)]
        if "fire" in label.lower():  # Optional filter
            fire_detected = True

    return fire_detected, annotated_frame
