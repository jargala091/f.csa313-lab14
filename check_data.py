#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанарын шалгалт.

Ажиллуулах:  python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо=20]
Мөрийн дугаар: толгой мөр = 1, эхний өгөгдлийн мөр = 2 (Ажил 5-ын адил).
Асуудал олдвол exit code 1, цэвэр бол 0.
"""
import csv
import re
import sys
from collections import defaultdict

COLUMNS = ["name", "email", "age", "country", "role"]
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}")


def check(path, expected_rows=20):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            problems.append(f"Толгой мөр: {reader.fieldnames} — хүлээгдэж буй {COLUMNS}")
        rows = list(enumerate(reader, start=2))

    # 1. Мөрийн тоо
    if len(rows) != expected_rows:
        problems.append(f"Мөрийн тоо: {len(rows)} — хүлээгдэж буй {expected_rows}")

    emails = defaultdict(list)
    for n, r in rows:
        # 2. Хоосон талбар
        for col in COLUMNS:
            if (r.get(col) or "").strip() == "":
                problems.append(f"Мөр {n}: {col} хоосон")

        # 3. И-мэйлийн формат
        email = (r.get("email") or "").strip()
        if email:
            if not EMAIL_RE.fullmatch(email):
                problems.append(f"Мөр {n}: email={email} — формат буруу")
            emails[email.lower()].append(n)

        # 4. Насны муж 0 < age < 120
        age = (r.get("age") or "").strip()
        if age:
            try:
                a = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age} — бүхэл тоо биш")
            else:
                if not 0 < a < 120:
                    problems.append(f"Мөр {n}: age={a} — мужаас гадуур")

    # 5. И-мэйлийн давхардал
    for email, ns in emails.items():
        if len(ns) > 1:
            problems.append(f"Мөр {', '.join(map(str, ns))}: {email} давхардсан")

    return len(rows), problems


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("Хэрэглээ: python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо]")
    expected = int(sys.argv[2]) if len(sys.argv) == 3 else 20
    total, problems = check(sys.argv[1], expected)
    print(f"Файл: {sys.argv[1]} — өгөгдлийн мөр: {total}")
    for p in problems:
        print(p)
    print(f"Нийт асуудал: {len(problems)}" if problems else "Асуудал олдсонгүй.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
