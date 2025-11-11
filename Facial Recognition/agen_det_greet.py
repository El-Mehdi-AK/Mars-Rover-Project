from face_detect_agen import detect_gender_age

age, gender = detect_gender_age(iterations=7)

# Extract numeric range from age string "(25-32)"
if age != "Unknown":
    age_min = int(age.strip("()").split("-")[0])
else:
    age_min = -1

if age_min >= 50:
    greeting = f"Greetings {'Sir' if gender == 'Male' else 'Madam'}"
elif 20 <= age_min < 50:
    greeting = f"Hello {'Mister' if gender == 'Male' else 'Miss'}"
elif 0 <= age_min < 20:
    greeting = f"Hey there, young {'man' if gender == 'Male' else 'lady'}"
else:
    greeting = "Hello stranger"

print(greeting)
