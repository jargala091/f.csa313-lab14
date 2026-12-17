#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)

NAME_CHARS = re.compile(r"[А-ЯЁӨҮа-яёөү-]+")
STAFF_ID_RE = re.compile(r"S\d{5}")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\d{4}")
ROOM_RE = re.compile(r"\d{3}[а-яёөү]?")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def is_placeholder(value):
    """Толины "Дутуу утгын тохиролцоо": хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'.
    'байхгүй'-г латин 'v'-ээр (байхгvй) бичсэнийг ч орлуулагч гэж үзнэ."""
    v = value.strip().lower().replace("v", "ү")
    return v in ("", "-", "0", "мэдээлэл байхгүй")


def has_value(value):
    return not is_placeholder(value)


def parse_date(value):
    """YYYY-MM-DD бөгөөд бодит огноо бол date, эс бөгөөс None."""
    if not DATE_RE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen = set()
    owner = {}  # staff_id -> (lastname, firstname) анх гарсан эзэн
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        # U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон бол доод мөр нь зөрчил
        sid = r["staff_id"]
        person = (r["lastname"].strip(), r["firstname"].strip())
        if sid in owner and owner[sid] != person:
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон"))
        owner.setdefault(sid, person)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if is_placeholder(r[col]):
                found.append((n, f"C1 заавал талбар {col} утгагүй ({r[col]!r})"))
        for col in OPTIONAL:
            # Заавал биш талбар хоосон ('') байж болно, харин орлуулагч утга зөрчил
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга ({r[col]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    found = []
    for n, r in rows:
        if has_value(r["staff_id"]) and not STAFF_ID_RE.fullmatch(r["staff_id"]):
            found.append((n, f"V1 staff_id формат буруу ({r['staff_id']!r})"))

        email = r["email"]
        if has_value(email):
            parts = [p for p in re.split(r"[;,\s]+", email.strip()) if p]
            if len(parts) > 1:
                found.append((n, f"V3 нэг нүдэнд олон email ({email!r})"))
            elif not EMAIL_RE.fullmatch(email):
                found.append((n, f"V2 email формат буруу ({email!r})"))

        if has_value(r["ext_phone"]) and not PHONE_RE.fullmatch(r["ext_phone"]):
            found.append((n, f"V4 ext_phone 4 орон биш ({r['ext_phone']!r})"))

        if has_value(r["room"]) and not ROOM_RE.fullmatch(r["room"]):
            found.append((n, f"V5 room формат буруу ({r['room']!r})"))

        if has_value(r["hire_date"]):
            d = parse_date(r["hire_date"])
            if d is None:
                found.append((n, f"V6 hire_date YYYY-MM-DD бодит огноо биш ({r['hire_date']!r})"))
            elif d > AS_OF:
                found.append((n, f"V7 hire_date as-of ({AS_OF})-оос хойш ({r['hire_date']})"))

        if has_value(r["updated_at"]) and parse_date(r["updated_at"]) is None:
            found.append((n, f"V8 updated_at YYYY-MM-DD бодит огноо биш ({r['updated_at']!r})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if not has_value(v):
                continue
            if v != v.strip() or "  " in v:
                found.append((n, f"S1 {col}-д илүү зай ({v!r})"))
            bad = sorted({c for c in v.strip() if c != " " and not NAME_CHARS.fullmatch(c)})
            if bad:
                found.append((n, f"S2 {col}-д кирилл биш тэмдэгт {bad} ({v!r})"))
        if has_value(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"S3 education жагсаалтаас гадуур ({r['education']!r})"))
        if has_value(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"S4 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if not has_value(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй ({uid!r})"))
        elif has_value(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid} нэр лавлахтай таарахгүй ({r['unit_name']!r} ≠ {units[uid]!r})"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])  # формат буруу бол Validity (V8) тоолсон
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at {d} < {STALE_BEFORE} (2+ жил шинэчлэгдээгүй)"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
