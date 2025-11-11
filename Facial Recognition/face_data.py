import cv2
from picamera2 import Picamera2
import os
import time

person_name = input("Enter the person's name: ").strip()
dataset_dir = f"known_faces/{person_name}"
os.makedirs(dataset_dir, exist_ok=True)

picam2 = Picamera2()
config = picam2.create_preview_configuration(main={"format": "XRGB8888", "size": (640, 480)})
picam2.configure(config)
picam2.start()

face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

count = 0
print("Starting face data collection (headless).")

try:
    while True:
        frame = picam2.capture_array()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

        for (x, y, w, h) in faces:
            face_img = frame[y:y+h, x:x+w]
            img_path = os.path.join(dataset_dir, f"{person_name}_{count:03d}.jpg")
            cv2.imwrite(img_path, face_img)
            count += 1
            print(f"Saved image {count}")

        if count >= 10:
            print(f"Collected {count} images for {person_name}.")
            break

        time.sleep(0.1)

finally:
    picam2.stop()
    print("Camera stopped, script finished.")
