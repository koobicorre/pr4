import sys
from datetime import date

from iam import effective_permissions, new_hires
from store import compare, load_json, read_csv, today


def enabled(account):
    return account["disabled_at"] == ""


def active_accounts(employees, accounts):
    active = {
        e["emp_id"]: e
        for e in employees
        if e["status"] == "active"
    }
    return [
        (a, active[a["emp_id"]])
        for a in accounts
        if enabled(a) and a["emp_id"] in active
    ]


def fired_enabled(employees, accounts):
    fired = {
        e["emp_id"] for e in employees
        if e["status"] == "fired"
    }
    return [
        a["login"] for a in accounts
        if enabled(a) and a["emp_id"] in fired
    ]


def orphans(employees, accounts):
    ids = {e["emp_id"] for e in employees}

    return [
        a["login"] for a in accounts
        if enabled(a) and a["emp_id"] not in ids
    ]


def inactive(employees, accounts, today_, days):
    result = []

    for a, e in active_accounts(employees, accounts):
        if a["last_login"]:
            last = date.fromisoformat(a["last_login"])

            if (today_ - last).days > days:
                result.append(a["login"])

    return result


def excess_rights(employees, accounts, grants, roles):
    result = []

    for a, e in active_accounts(employees, accounts):
        allowed = effective_permissions(e["position"], roles)

        for g in grants:
            if g["login"] == a["login"]:
                if g["permission"] not in allowed:
                    result.append(
                        (a["login"], g["permission"])
                    )

    return result


def sod_conflicts(employees, accounts, grants, roles):
    result = []

    for a, e in active_accounts(employees, accounts):
        permissions = {
            g["permission"] for g in grants
            if g["login"] == a["login"]
        }

        for p1, p2 in roles["sod_conflicts"]:
            if p1 in permissions and p2 in permissions:
                result.append((a["login"], p1, p2))

    return result


def run_audit():
    cfg, roles = load_json("config.json"), load_json("roles.json")
    emp, acc, gr = read_csv("hr.csv"), read_csv("accounts.csv"), read_csv("grants.csv")
    days = cfg["inactive_days"]

    return {
        "Новые сотрудники без учётной записи": len(new_hires(emp, acc)),
        "Уволенные с активной учётной записью": len(fired_enabled(emp, acc)),
        "Учётные записи без сотрудника": len(orphans(emp, acc)),
        f"Неактивные более {days} дней": len(inactive(emp, acc, today(), days)),
        "Лишние права (пар логин-право)": len(excess_rights(emp, acc, gr, roles)),
        "Сотрудники с конфликтом SoD": len(
            {c[0] for c in sod_conflicts(emp, acc, gr, roles)}
        ),
    }


if __name__ == "__main__":
    compare(run_audit(), after_fix="--after-fix" in sys.argv)
