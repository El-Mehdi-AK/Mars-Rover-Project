#!/usr/bin/env python3

import sys
import time
import termios
import tty
import RPi.GPIO as GPIO
from board import SCL, SDA
import busio
from adafruit_motor import motor, servo
from adafruit_pca9685 import PCA9685

# === GPIO SETUP ===
TRIG = 23
ECHO = 24
GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

# === I2C AND PCA9685 SETUP ===
i2c = busio.I2C(SCL, SDA)
pca = PCA9685(i2c, address=0x5f)
pca.frequency = 50

# === MOTOR SETUP ===
MOTOR_M1_IN1 = 14
MOTOR_M1_IN2 = 15
motor1 = motor.DCMotor(pca.channels[MOTOR_M1_IN1], pca.channels[MOTOR_M1_IN2])
motor1.decay_mode = motor.SLOW_DECAY
motor1.throttle = 0.0

# Setup servos on channels 1 and 2 for camera control
servo_lr = servo.Servo(pca.channels[1])  # left-right servo (camera pan)
servo_ud = servo.Servo(pca.channels[2])  # up-down servo (camera tilt)

# === SERVO SETUP ===
steering_servo = servo.Servo(pca.channels[0], min_pulse=500, max_pulse=2400)

# Initial angles (0 to 180 degrees)
angle_lr = 90
angle_ud = 90
servo_lr.angle = angle_lr
servo_ud.angle = angle_ud

ANGLE_STEP = 5  # degrees to move per key press

def steer(angle):
    angle = max(30, min(150, angle))
    steering_servo.angle = angle
    print(f"Steering set to {angle}°")

def stop():
    motor1.throttle = 0.0
    print("Motors stopped")

def drive_forward():
    steer(80)
    motor1.throttle = 0.6
    print("Driving forward")

def drive_backward():
    steer(80)
    motor1.throttle = -0.6
    print("Reversing")

def turn_left():
    steer(120)
    motor1.throttle = 0.6
    print("Turning left")

def turn_right():
    steer(40)
    motor1.throttle = 0.6
    print("Turning right")

def get_key():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch1 = sys.stdin.read(1)
        if ch1 == '\x1b':
            ch2 = sys.stdin.read(1)
            ch3 = sys.stdin.read(1)
            if ch2 == '[':
                if ch3 == 'A':
                    return 'up'
                elif ch3 == 'B':
                    return 'down'
                elif ch3 == 'C':
                    return 'right'
                elif ch3 == 'D':
                    return 'left'
        else:
            return ch1
            
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

# === MAIN LOOP ===
try:
    print("Use arrow keys to control the robot movement.")
    print("Use 'w'/'s' to move camera up/down, 'a'/'d' to move camera left/right.")
    print("Press 'q' to quit.")

    while True:
        key = get_key()

        # Robot movement controls (arrow keys)
        if key == 'up':
            drive_forward()
        elif key == 'down':
            drive_backward()
        elif key == 'left':
            turn_left()
        elif key == 'right':
            turn_right()

        # Camera control (WASD keys)
        elif key == 'd':
            angle_lr = max(0, angle_lr - ANGLE_STEP)
            servo_lr.angle = angle_lr
            print(f"Camera Left-Right angle: {angle_lr}°")
        elif key == 'a':
            angle_lr = min(180, angle_lr + ANGLE_STEP)
            servo_lr.angle = angle_lr
            print(f"Camera Left-Right angle: {angle_lr}°")
        elif key == 'w':
            angle_ud = min(180, angle_ud + ANGLE_STEP)
            servo_ud.angle = angle_ud
            print(f"Camera Up-Down angle: {angle_ud}°")
        elif key == 's':
            angle_ud = max(0, angle_ud - ANGLE_STEP)
            servo_ud.angle = angle_ud
            print(f"Camera Up-Down angle: {angle_ud}°")

        elif key == 'q':
            stop()
            break
        else:
            stop()

except KeyboardInterrupt:
    print("\nInterrupted by user")

finally:
    stop()
    pca.deinit()
    GPIO.cleanup()
    print("Shutdown complete.")

