import RPi.GPIO as GPIO
import time

BUZZER_PIN = 18

GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

NOTE_FREQS = {
    "B4": 494,
    "D5": 587,
    "E5": 659,
    "F5": 698,
    "F#5": 740,
    "G5": 784,
    "A5": 880,
    "A#5": 932,
    "B5": 988,
    "REST": 0
}

megalovania_intro = [
    ("D5", 0.25), ("D5", 0.25), ("D5", 0.25), ("A#4", 0.2),
    ("D5", 0.25), ("A#4", 0.25), ("D5", 0.25), ("F5", 0.25),
    ("D5", 0.25), ("A#4", 0.25), ("D5", 0.25), ("A#4", 0.25),
    ("D5", 0.25), ("F5", 0.25), ("D5", 0.25), ("A#4", 0.25),
    ("D5", 0.25), ("A#4", 0.25), ("D5", 0.25), ("F5", 0.25),
    ("D5", 0.25), ("A#4", 0.25), ("D5", 0.25), ("F5", 0.25),
    ("D5", 0.25), ("REST", 0.2),
    ("B4", 0.25), ("F5", 0.25), ("F5", 0.25), ("G5", 0.25),
    ("A5", 0.5), ("REST", 0.25), ("F5", 0.25), ("G5", 0.25),
    ("E5", 0.5), ("REST", 0.25), ("F5", 0.25), ("G5", 0.25),
    ("A5", 0.5)
]

def play_note(pwm, frequency, duration):
    if frequency == 0:
        pwm.ChangeDutyCycle(0)
    else:
        pwm.ChangeFrequency(frequency)
        pwm.ChangeDutyCycle(50)
    time.sleep(duration)
    pwm.ChangeDutyCycle(0)
    time.sleep(0.05)

print("Playing Megalovania Intro!")
pwm = GPIO.PWM(BUZZER_PIN, 440)
pwm.start(0)

try:
    for note, duration in megalovania_intro:
        freq = NOTE_FREQS.get(note, 0)
        play_note(pwm, freq, duration)
    print("Done!")
except KeyboardInterrupt:
    print("Interrupted by user.")
finally:
    pwm.stop()
    del pwm
    GPIO.cleanup()

