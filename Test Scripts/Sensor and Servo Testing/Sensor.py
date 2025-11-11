# sensor.py

import time
import RPi.GPIO as GPIO
from adafruit_motor import servo
from adafruit_pca9685 import PCA9685
import busio
from board import SCL, SDA
import config

GPIO.setmode(GPIO.BCM)
GPIO.setup(config.TRIG, GPIO.OUT)
GPIO.setup(config.ECHO, GPIO.IN)

i2c = busio.I2C(SCL, SDA)
pca = PCA9685(i2c, address=config.I2C_ADDRESS)
pca.frequency = config.I2C_FREQUENCY

sensor_sweep_servo = servo.Servo(pca.channels[config.SENSOR_SWEEP_SERVO_CHANNEL],
                         min_pulse=500, max_pulse=2400)

def look(angle):
    angle = max(config.HEAD_MIN_ANGLE, min(config.HEAD_MAX_ANGLE, angle))
    sensor_sweep_servo = angle
    time.sleep(0.5)

def measure_distance(timeout=0.05):
    GPIO.output(config.TRIG, False)
    time.sleep(0.002)
    GPIO.output(config.TRIG, True)
    time.sleep(0.00001)
    GPIO.output(config.TRIG, False)

    start_time = time.time()
    timeout_time = start_time + timeout

    while GPIO.input(config.ECHO) == 0:
        start_time = time.time()
        if time.time() > timeout_time:
            return float('inf')

    timeout_time = time.time() + timeout

    while GPIO.input(config.ECHO) == 1:
        stop_time = time.time()
        if time.time() > timeout_time:
            return float('inf')

    elapsed = stop_time - start_time
    distance = (elapsed * 34300) / 2
    return distance





