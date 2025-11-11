#!/usr/bin/env python3

import time
from board import SCL, SDA
import busio
from adafruit_motor import servo, motor
from adafruit_pca9685 import PCA9685

# === I2C SETUP ===
i2c = busio.I2C(SCL, SDA)

# === PCA9685 FOR MOTOR AND SERVO ===
pca = PCA9685(i2c, address=0x5f)
pca.frequency = 50

# === MOTOR SETUP ===
motor1 = motor.DCMotor(pca.channels[15], pca.channels[14])

for m in motors:
    m.decay_mode = motor.SLOW_DECAY

def set_motor_speed(speed):  # speed in range [-100, 100]
    # REVERSE direction by negating throttle
    throttle = -max(min(speed, 100), -100) / 100.0
    for m in motors:
        m.throttle = throttle

def stop_motors():
    for m in motors:
        m.throttle = 0

# === SERVO SETUP ===
steering_channel = 0
steering = servo.Servo(pca.channels[steering_channel], min_pulse=500, max_pulse=2400, actuation_range=180)

def steer(angle):
    steering.angle = angle

# === MOVEMENT SEQUENCE ===
def move_and_turn_loop():
    while True:
        # Backward straight (reversed)
        steer(90)  # center
        set_motor_speed(40)
        time.sleep(1.5)

        # Turn right
        steer(65)
        time.sleep(1.2)

        # Straighten and go backward
        steer(90)
        time.sleep(0.8)

        # Turn left
        steer(125)
        time.sleep(1.2)

        # Straighten and go backward
        steer(90)
        time.sleep(1.2)

        stop_motors()
        time.sleep(1)

if __name__ == "__main__":
    try:
        move_and_turn_loop()
    except KeyboardInterrupt:
        stop_motors()
        pca.deinit()
        print("\nStopped by user.")

