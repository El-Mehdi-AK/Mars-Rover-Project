#!/usr/bin/env python3

import os
import cv2
from picamera2 import Picamera2
import numpy as np
import time

# Paths
KNOWN_FACES_DIR = "known_face"
CASCADE_PATH = "haarcascade_frontalface_default.xml"

# Load Haar cascade
face_cascade = cv2.CascadeClassifier(CASCADE_PATH)

# Load known faces into memory
known_faces = {}
print("[INFO] Loading known faces...")

for name in os.listdir(KNOWN_FACES_DIR):
    person_dir = os.path.join(KNOWN_FACES_DIR, name)
    if not os.path.isdir(person_dir):
        continue
    images = []
    for filename in os.listdir(person_dir):
        filepath = os.path.join(person_dir, filename)
        img = cv2.imread(filepath, cv2.IMREAD_GRAYSCALE)
        if img is not None:
            images.append(img)
    if images:
        known_faces[name] = images

print(f"[INFO] Loaded faces for {len(known_faces)} people.")

# Initialize Picamera2
picam2 = Picamera2()
config = picam2.create_preview_configuration(main={"format": "BGR888", "size": (640, 480)})
picam2.configure(config)
picam2.start()
time.sleep(1)  # warm-up

print("[INFO] Starting face recognition... Press Ctrl+C to stop.")

try:
    while True:
        frame = picam2.capture_array()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

        for (x, y, w, h) in faces:
            face_img = gray[y:y+h, x:x+w]

            recognized_name = "Unknown"
            # Compare to known faces using simple template matching
            best_score = 0
            for name, images in known_faces.items():
                for known_img in images:
                    # Resize known face to detected face size
                    resized_known = cv2.resize(known_img, (w, h))
                    result = cv2.matchTemplate(face_img, resized_known, cv2.TM_CCOEFF_NORMED)
                    score = result[0][0]
                    if score > best_score:
                        best_score = score
                        recognized_name = name

            print(f"[INFO] Detected: {recognized_name} (score: {best_score:.2f})")

except KeyboardInterrupt:
    print("\n[INFO] Exiting...")

finally:
    picam2.close()
