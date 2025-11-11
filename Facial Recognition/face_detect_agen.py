import cv2
from picamera2 import Picamera2
import numpy as np
import time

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

# Load face detector Haar cascade
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

# Mean values for model preprocessing
MODEL_MEAN_VALUES = (78.4263377603, 87.7689143744, 114.895847746)

# Function to detect gender and age (with majority vote)
def detect_gender_age(iterations=5):
    picam2 = Picamera2()
    config = picam2.create_preview_configuration(main={"format": "XRGB8888", "size": (640, 480)})
    picam2.configure(config)
    picam2.start()

    gender_votes = []
    age_votes = []

    try:
        for _ in range(iterations):
            frame = picam2.capture_array()

            # Convert 4-channel BGRA to 3-channel BGR if necessary
            if frame.shape[2] == 4:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))

            if len(faces) > 0:
                (x, y, w, h) = faces[0]  # Use first face only
                face_img = frame[y:y+h, x:x+w]

                blob = cv2.dnn.blobFromImage(face_img, 1.0, (227, 227), MODEL_MEAN_VALUES, swapRB=False)

                # Predict gender
                gender_net.setInput(blob)
                gender_preds = gender_net.forward()
                gender_votes.append(GENDER_LIST[gender_preds[0].argmax()])

                # Predict age
                age_net.setInput(blob)
                age_preds = age_net.forward()
                age_votes.append(AGE_LIST[age_preds[0].argmax()])

            time.sleep(0.3)  # Small delay

    finally:
        picam2.stop()

    # Majority vote
    gender = max(set(gender_votes), key=gender_votes.count) if gender_votes else "Unknown"
    age = max(set(age_votes), key=age_votes.count) if age_votes else "Unknown"

    return age, gender


if __name__ == "__main__":
    # Only runs if you execute this script directly
    age, gender = detect_gender_age()
    print(f"Detected: Gender={gender}, Age={age}")
