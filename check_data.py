#!/usr/bin/env python3
"""Лаб 14, Ажил 4: users.csv-ийн чанарын шалгалт.
Ажиллуулах: python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо=20]
Мөрийн дугаар: толгой = 1, эхний өгөгдлийн мөр = 2.
"""
import csv
import re
import sys

COLUMNS = ["name", "email", "age", "country", "role"]
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}")


def check(path, expected=20):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            problems.append(f"Толгой мөр: {reader.fieldnames} — хүлээгдэж буй {COLUMNS}")
        rows = list(enumerate(reader, start=2))

    if len(rows) != expected:
        problems.append(f"Мөрийн тоо: {len(rows)} — хүлээгдэж буй {expected}")

    seen = {}  # email -> анх гарсан мөрийн дугаарууд
    for n, r in rows:
        for col in COLUMNS:
            if not (r.get(col) or "").strip():
                problems.append(f"Мөр {n}: {col} хоосон")

        email = (r.get("email") or "").strip()
        if email:
            if not EMAIL_RE.fullmatch(email):
                problems.append(f"Мөр {n}: email={email} — формат буруу")
            seen.setdefault(email.lower(), []).append(n)

        age = (r.get("age") or "").strip()
        if age:
            if not age.lstrip("-").isdigit():
                problems.append(f"Мөр {n}: age={age} — бүхэл тоо биш")
            elif not 0 < int(age) < 120:
                problems.append(f"Мөр {n}: age={int(age)} — мужаас гадуур")

    for email, ns in seen.items():
        if len(ns) > 1:
            problems.append(f"Мөр {', '.join(map(str, ns))}: {email} давхардсан")

    return len(rows), problems


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("Хэрэглээ: python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо]")
    total, problems = check(sys.argv[1], int(sys.argv[2]) if len(sys.argv) == 3 else 20)
    print(f"Файл: {sys.argv[1]} — өгөгдлийн мөр: {total}")
    print("\n".join(problems) if problems else "Асуудал олдсонгүй.")
    if problems:
        print(f"Нийт асуудал: {len(problems)}")
    sys.exit(1 if problems else 0)