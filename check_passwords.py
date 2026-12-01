from iam import check_password, generate_password
from store import load_json

test_policy = {"min_length": 10, "min_classes": 3}

passwords = [
    "qwerty",
    "Summer24",
    "summer2024",
    "Summer2024",
    "Serikov2024!",
    "P@ssw0rd",
    "ALMATYCITY1",
    "Kz#Almaty_77"
]

for password in passwords:
    print(password, check_password(
        password, "a.serikov", test_policy
    ))

policy = load_json("config.json")["password_policy"]

errors = 0

for _ in range(1000):
    password = generate_password(policy)

    if check_password(password, "x.test", policy):
        errors += 1

print("\nПолитика варианта:", policy)
print("Пример пароля:", generate_password(policy))
print("Паролей с нарушениями:", errors, "из 1000")