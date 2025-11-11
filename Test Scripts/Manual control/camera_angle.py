import time
import board
import busio
from adafruit_pca9685 import PCA9685
from adafruit_motor import servo

# Setup I2C and PCA9685
i2c = busio.I2C(board.SCL, board.SDA)
pca = PCA9685(i2c)
pca.frequency = 50

# Setup servos on channels 1 and 2
servo_lr = servo.Servo(pca.channels[1])  # left-right servo
servo_ud = servo.Servo(pca.channels[2])  # up-down servo

# Initial angles (0 to 180 degrees)
angle_lr = 90
angle_ud = 90
servo_lr.angle = angle_lr
servo_ud.angle = angle_ud

ANGLE_STEP = 5  # degrees to move per key press

print("Use 'a' and 'd' for left-right servo")
print("Use 'w' and 's' for up-down servo")
print("Press 'q' to quit")

# For capturing keypresses in the terminal without Enter:
try:
    import sys
    import tty
    import termios

    def getch():
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch

    while True:
        key = getch()

        if key == 'a':
            angle_lr = max(0, angle_lr - ANGLE_STEP)
            servo_lr.angle = angle_lr
            print(f"Left-right servo angle: {angle_lr}")
        elif key == 'd':
            angle_lr = min(180, angle_lr + ANGLE_STEP)
            servo_lr.angle = angle_lr
            print(f"Left-right servo angle: {angle_lr}")
        elif key == 'w':
            angle_ud = min(180, angle_ud + ANGLE_STEP)
            servo_ud.angle = angle_ud
            print(f"Up-down servo angle: {angle_ud}")
        elif key == 's':
            angle_ud = max(0, angle_ud - ANGLE_STEP)
            servo_ud.angle = angle_ud
            print(f"Up-down servo angle: {angle_ud}")
        elif key == 'q':
            print("Exiting...")
            break

except KeyboardInterrupt:
    print("Interrupted by user")

finally:
    pca.deinit()

