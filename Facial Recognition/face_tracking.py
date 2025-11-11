import cv2
import RPi.GPIO as GPIO
import time

# === SERVO SETUP ===
SERVO_X_PIN = 17  # GPIO pin for left-right
SERVO_Y_PIN = 27  # GPIO pin for up-down

GPIO.setmode(GPIO.BCM)
GPIO.setup(SERVO_X_PIN, GPIO.OUT)
GPIO.setup(SERVO_Y_PIN, GPIO.OUT)

pwm_x = GPIO.PWM(SERVO_X_PIN, 50)  # 50 Hz
pwm_y = GPIO.PWM(SERVO_Y_PIN, 50)

pwm_x.start(7.5)  # Neutral position
pwm_y.start(7.5)

def angle_to_duty(angle):
    """Convert 0-180 angle to duty cycle (2.5-12.5%)."""
    return 2.5 + (angle / 180.0) * 10

x_pos = 90
y_pos = 90

# === CAMERA SETUP ===
cap = cv2.VideoCapture(0)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

THRESH_X = 20
THRESH_Y = 20
SPEED = 0.2

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

    if len(faces) > 0:
        faces = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)
        (x, y, w, h) = faces[0]
        face_center_x = x + w // 2
        face_center_y = y + h // 2

        frame_center_x = frame.shape[1] // 2
        frame_center_y = frame.shape[0] // 2

        error_x = frame_center_x - face_center_x
        error_y = frame_center_y - face_center_y

        if abs(error_x) > THRESH_X:
            x_pos += error_x * SPEED
            x_pos = max(0, min(180, x_pos))
            pwm_x.ChangeDutyCycle(angle_to_duty(x_pos))

        if abs(error_y) > THRESH_Y:
            y_pos += error_y * SPEED
            y_pos = max(0, min(180, y_pos))
            pwm_y.ChangeDutyCycle(angle_to_duty(y_pos))

    cv2.imshow("Face Tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
pwm_x.stop()
pwm_y.stop()
GPIO.cleanup()
