import cv2
from picamera2 import Picamera2
import numpy as np
import time
import os

# Paths to your Caffe models
AGE_PROTO = "age_deploy.prototxt"
AGE_MODEL = "age_net.caffemodel"
GENDER_PROTO = "gender_deploy.prototxt"
GENDER_MODEL = "gender_net.caffemodel"

AGE_LIST = ['(0-2)', '(4-6)', '(8-12)', '(15-20)', '(25-32)', '(38-43)', '(48-53)', '(60-100)']
GENDER_LIST = ['Male', 'Female']

# Load networks
age_net = cv2.dnn.readNetFromCaffe(AGE_PROTO, AGE_MODEL)
gender_net = cv2.dnn.readNetFromCaffe(GENDER_PROTO, GENDER_MODEL)

# Load face detector Haar cascade (you can replace with a DNN detector if you want)
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

# Initialize Pi camera
picam2 = Picamera2()
config = picam2.create_preview_configuration(main={"format": "XRGB8888", "size": (640, 480)})
picam2.configure(config)
picam2.start()

# Mean values for model preprocessing
MODEL_MEAN_VALUES = (78.4263377603, 87.7689143744, 114.895847746)

def get_face_box(frame_gray):
    # Use Haar cascade to detect faces
    faces = face_cascade.detectMultiScale(frame_gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
    return faces

try:
    print("Starting gender and age detection (headless)...")

    while True:
        frame = picam2.capture_array()
# Convert 4-channel BGRA to 3-channel BGR if necessary
        if frame.shape[2] == 4:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = get_face_box(gray)

        if len(faces) == 0:
            print("No faces detected.")
        else:
            for (x, y, w, h) in faces:
                face_img = frame[y:y+h, x:x+w]

                # Prepare blob for gender and age nets
                blob = cv2.dnn.blobFromImage(face_img, 1.0, (227, 227), MODEL_MEAN_VALUES, swapRB=False)

                # Predict gender
                gender_net.setInput(blob)
                gender_preds = gender_net.forward()
                gender = GENDER_LIST[gender_preds[0].argmax()]

                # Predict age
                age_net.setInput(blob)
                age_preds = age_net.forward()
                age = AGE_LIST[age_preds[0].argmax()]

                print(f"Detected face: Gender={gender}, Age range={age}")

        time.sleep(0.5)  # delay to reduce CPU usage

finally:
    picam2.stop()
    print("Camera stopped, script finished.")
