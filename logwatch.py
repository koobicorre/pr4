from datetime import datetime, timedelta

from store import FMT, compare, load_json, read_csv


def bruteforce(log, attempts, minutes):
    failed = {}

    for r in log:
        if r["result"] == "fail":
            failed.setdefault(r["ip"], []).append(
                datetime.strptime(r["time"], FMT)
            )

    result = []

    for ip, times in failed.items():
        times.sort()

        for i in range(len(times) - attempts + 1):
            if times[i + attempts - 1] - times[i] <= timedelta(minutes=minutes):
                result.append(ip)
                break

    return sorted(result)


def off_hours(log, start, end):
    result = []

    for r in log:
        if r["result"] == "success":
            hour = datetime.strptime(r["time"], FMT).hour

            if hour < start or hour >= end:
                result.append(r)

    return result


def disabled_logins(log, accounts):
    disabled = {
        a["login"]: a["disabled_at"]
        for a in accounts
        if a["disabled_at"]
    }

    result = []

    for r in log:
        if r["result"] == "success" and r["login"] in disabled:
            login_date = datetime.strptime(r["time"], FMT).date()

            if login_date.isoformat() >= disabled[r["login"]]:
                result.append(r)

    return result


if __name__ == "__main__":
    cfg, log, acc = (
        load_json("config.json"),
        read_csv("auth_log.csv"),
        read_csv("accounts.csv"),
    )

    bf = cfg["bruteforce"]

    compare(
        {
            "IP-адреса с подбором пароля": len(
                bruteforce(log, bf["attempts"], bf["minutes"])
            ),
            "Входы в нерабочее время": len(
                off_hours(log, *cfg["work_hours"])
            ),
            "Входы в отключённые учётные записи": len(
                disabled_logins(log, acc)
            ),
        }
    )
    print("\nIP-адреса с подбором пароля:")
for ip in bruteforce(log, bf["attempts"], bf["minutes"]):
    print(ip)

print("\nВходы в нерабочее время:")
for r in off_hours(log, *cfg["work_hours"]):
    print(r["login"], r["time"], r["ip"])

print("\nВходы в отключённые учётные записи:")
for r in disabled_logins(log, acc):
    print(r["login"], r["time"], r["ip"])