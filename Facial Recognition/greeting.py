#!/usr/bin/env python3

from face_detect_agen import age, gender  # Import variables from your existing script

# Decide greeting based on age and gender
if 50 <= age <= 100:
    greeting = "Greetings Sir" if gender.lower() == "male" else "Greetings Madam"
elif 20 <= age <= 49:
    greeting = "Hello Mister" if gender.lower() == "male" else "Hello Miss"
elif 0 <= age <= 19:
    greeting = "Hey young man!" if gender.lower() == "male" else "Hey young lady!"
else:
    greeting = "Hello there"  # fallback in case of unexpected age

print(greeting)
