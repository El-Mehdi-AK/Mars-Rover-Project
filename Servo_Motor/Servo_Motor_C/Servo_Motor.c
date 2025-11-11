#!/usr/bin/env python3

import time
import RPi.GPIO as GPIO
from board import SCL, SDA
import busio
from adafruit_motor import servo
from adafruit_pca9685 import PCA9685

# === GPIO SETUP FOR ULTRASONIC ===
TRIG = 23
ECHO = 24
GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

def measure_distance():
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    start_time = time.time()
    while GPIO.input(ECHO) == 0:
        start_time = time.time()
    stop_time = time.time()
    while GPIO.input(ECHO) == 1:
        stop_time = time.time()

    elapsed = stop_time - start_time
    distance = (elapsed * 34300) / 2
    return distance

# === I2C AND PCA9685 SETUP ===
i2c = busio.I2C(SCL, SDA)
pca = PCA9685(i2c, address=0x5f)
pca.frequency = 50

# === SERVO SETUP ===
head_servo = servo.Servo(pca.channels[1], min_pulse=500, max_pulse=2400, actuation_range=180)

def look(angle):
    head_servo.angle = angle
    time.sleep(0.5)

# === MAIN LOOP ===
def test(channel):
    for i in range(180): # The servo turns from 0 to 180 degrees.
        set_angle(channel, i)
        right = measure_distance
        print(right)
        time.sleep(0.01)
    time.sleep(0.5)
    for i in range(180): # The servo turns from 180 to 0 degrees.
        set_angle(channel, 180-i)
        left = measure_distance
        print(left)
        time.sleep(0.01)
    time.sleep(0.5)

if __name__ == "__main__":
    channel = 1
    while True:
        test(channel)

except KeyboardInterrupt:
    print("\nStopped by user.")
    pca.deinit()
    GPIO.cleanup()
