import secrets
import string

from store import load_json, log_action, read_csv, today, write_csv

TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d",
    "е": "e", "ё": "e", "ж": "zh", "з": "z", "и": "i",
    "й": "y", "к": "k", "л": "l", "м": "m", "н": "n",
    "о": "o", "п": "p", "р": "r", "с": "s", "т": "t",
    "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "",
    "э": "e", "ю": "yu", "я": "ya", "ә": "a", "ғ": "g",
    "қ": "k", "ң": "n", "ө": "o", "ұ": "u", "ү": "u",
    "һ": "h", "і": "i",
}

COMMON_PASSWORDS = {
    "password", "qwerty", "123456", "12345678", "admin",
    "welcome", "p@ssw0rd", "qwerty123", "iloveyou", "1q2w3e4r",
}


def translit(text):
    result = ""
    for ch in text.lower():
        if ch in TRANSLIT:
            result += TRANSLIT[ch]
        elif ch in string.ascii_lowercase + string.digits:
            result += ch
    return result


def make_login(fullname, existing):
    surname, name = fullname.split()
    base = translit(name[0]) + "." + translit(surname)
    login = base
    number = 2

    while login in existing:
        login = base + str(number)
        number += 1

    return login


def new_hires(employees, accounts):
    existing_ids = {a["emp_id"] for a in accounts}

    return [
        e for e in employees
        if e["status"] == "active"
        and e["emp_id"] not in existing_ids
    ]
def check_password(password, login, policy):
    errors = []

    if len(password) < policy["min_length"]:
        errors.append("LENGTH")

    classes = sum([
        any(c.islower() for c in password),
        any(c.isupper() for c in password),
        any(c.isdigit() for c in password),
        any(not c.isalnum() for c in password)
    ])

    if classes < policy["min_classes"]:
        errors.append("CLASSES")

    surname = login.split(".")[-1].rstrip(string.digits)

    if len(surname) >= 3 and surname.lower() in password.lower():
        errors.append("LOGIN")

    if password.lower() in COMMON_PASSWORDS:
        errors.append("COMMON")

    return errors


def generate_password(policy):
    length = max(policy["min_length"], 12)

    groups = [
        string.ascii_lowercase,
        string.ascii_uppercase,
        string.digits,
        string.punctuation
    ]

    chars = [secrets.choice(group) for group in groups]

    alphabet = "".join(groups)

    for _ in range(length - 4):
        chars.append(secrets.choice(alphabet))

    secrets.SystemRandom().shuffle(chars)

    return "".join(chars)
def effective_permissions(position, roles):
    permissions = set()

    for role in roles["positions"][position]:
        permissions.update(roles["roles"][role])

    return sorted(permissions)


def write_role_matrix(roles, path="role_matrix.csv"):
    import csv

    permissions = sorted({
        permission
        for role in roles["roles"].values()
        for permission in role
    })

    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["position"] + permissions)

        for position in roles["positions"]:
            rights = effective_permissions(position, roles)

            writer.writerow(
                [position] +
                ["+" if p in rights else "" for p in permissions]
            )


def create_account(emp, accounts, grants, roles, policy):
    existing = {a["login"] for a in accounts}

    login = make_login(emp["fullname"], existing)
    password = generate_password(policy)

    accounts.append({
        "login": login,
        "emp_id": emp["emp_id"],
        "created": today().isoformat(),
        "last_login": "",
        "disabled_at": ""
    })

    for permission in effective_permissions(emp["position"], roles):
        grants.append({
            "login": login,
            "permission": permission
        })

    log_action("create", login,
               f"{emp['fullname']}, {emp['position']}")

    return login, password
if __name__ == "__main__":
    cfg, roles = load_json("config.json"), load_json("roles.json")
    employees, accounts, grants = (
        read_csv("hr.csv"),
        read_csv("accounts.csv"),
        read_csv("grants.csv"),
    )

    write_role_matrix(roles)

    for emp in new_hires(employees, accounts):
        login, pw = create_account(emp, accounts, grants, roles, cfg["password_policy"])
        print(f"{emp['emp_id']} {emp['fullname']:<25} {login:<16} {pw}")

    write_csv("accounts.csv", accounts)
    write_csv("grants.csv", grants)