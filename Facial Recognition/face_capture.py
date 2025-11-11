#!/usr/bin/env python3

import os
import cv2
from picamera2 import Picamera2
import time

# Ask for the person's name
name = input("Enter the person's name: ").strip()
save_path = os.path.join("known_face", name)
os.makedirs(save_path, exist_ok=True)

# Load Haar Cascade
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

# Initialize the camera
picam2 = Picamera2()
preview_config = picam2.create_preview_configuration(main={"format": "BGR888", "size": (640, 480)})
picam2.configure(preview_config)
picam2.start()
time.sleep(1)  # Allow camera to warm up

print("[INFO] Capturing faces... Press Ctrl+C to stop.")

count = 0
try:
    while True:
        # Capture frame as numpy array
        frame = picam2.capture_array()

        # Convert to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

        # Save detected faces
        for (x, y, w, h) in faces:
            face_img = frame[y:y+h, x:x+w]
            file_path = os.path.join(save_path, f"{count}.jpg")
            cv2.imwrite(file_path, face_img)
            count += 1
            print(f"[INFO] Saved {file_path}")

except KeyboardInterrupt:
    # Stop capturing when Ctrl+C is pressed
    pass

finally:
    picam2.close()
    print(f"[INFO] Done capturing. Total saved: {count}")
