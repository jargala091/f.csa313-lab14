"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity, k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def codes(found):
    return [why.split()[0] for _, why in found]


# ------------------------------------------------------------------ Uniqueness (U2)
def test_u2_same_id_different_person_flags_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert check_uniqueness(rows) == [(3, "U2 S10001 өөр хүнд давхар олгогдсон")]


def test_u2_exact_duplicate_is_only_u1_not_u2():
    rows = rows_of(row(), row())
    assert codes(check_uniqueness(rows)) == ["U1"]


# ------------------------------------------------------------------ Completeness
def test_c1_empty_required_email_is_found():
    found = check_completeness(rows_of(row(email="")))
    assert [(n, c) for (n, _), c in zip(found, codes(found))] == [(2, "C1")]


@pytest.mark.parametrize("value", ["0", "-", " ", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c2_placeholder_in_optional_field_is_found(value):
    assert codes(check_completeness(rows_of(row(room=value)))) == ["C2"]


def test_completeness_empty_optional_field_is_not_violation():
    # ext_phone, room заавал биш — '' байж болно
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


def test_completeness_clean_row():
    assert check_completeness(rows_of(row())) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email", ["a.b@example", "a.b@example.edu.", "a@@example.edu", "a.bexample.edu"])
def test_v2_bad_email_format_is_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == ["V2"]


@pytest.mark.parametrize("email", ["a@example.edu; b@example.edu", "a@example.edu b@example.edu"])
def test_v3_multiple_emails_in_cell_is_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == ["V3"]


@pytest.mark.parametrize("d", ["2019/03/15", "15.03.2019", "2026-13-01"])
def test_v6_bad_hire_date_is_found(d):
    assert codes(check_validity(rows_of(row(hire_date=d)))) == ["V6"]


def test_v7_hire_date_after_as_of_is_found():
    assert codes(check_validity(rows_of(row(hire_date="2026-09-02")))) == ["V7"]


def test_v7_hire_date_equal_as_of_is_valid():
    # Зааг: as-of өдөр өөрөө "хойш" биш
    assert check_validity(rows_of(row(hire_date="2026-09-01"))) == []


def test_validity_room_with_cyrillic_letter_and_clean_row():
    assert check_validity(rows_of(row(room="321а"), row(staff_id="S10002"))) == []


def test_validity_skips_placeholder_values():
    # Орлуулагч утга Completeness-д тоологдоно, Validity-д давхар тоолохгүй
    assert check_validity(rows_of(row(ext_phone="0", room="-", email=""))) == []


def test_v4_v5_bad_phone_and_room_are_found():
    assert sorted(codes(check_validity(rows_of(row(ext_phone="12345", room="30a"))))) == ["V4", "V5"]


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("name", ["Tэмүүлэн", "Жaргал", "Эpдэнэ"])  # латин T, a, p
def test_s2_latin_homoglyph_in_name_is_found(name):
    assert codes(check_consistency(rows_of(row(firstname=name)))) == ["S2"]


@pytest.mark.parametrize("name", [" Сүх", "Номин ", "Бат  Болд"])
def test_s1_extra_space_in_name_is_found(name):
    assert codes(check_consistency(rows_of(row(lastname=name)))) == ["S1"]


@pytest.mark.parametrize("edu", ["MSc", "магистр", "Магистр ", "Бакалавр.", "Доктор (Ph.D)"])
def test_s3_education_outside_list_is_found(edu):
    assert codes(check_consistency(rows_of(row(education=edu)))) == ["S3"]


def test_consistency_hyphen_and_cyrillic_names_are_clean():
    rows = rows_of(row(lastname="Бат-Эрдэнэ", firstname="Өнөрмаа"), row(education="Доктор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a2_unit_name_mismatch_is_found():
    found = check_accuracy(rows_of(row(unit_name="Хүний нөөцийн алба")), UNITS)
    assert codes(found) == ["A2"]


def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == ["A1"]


def test_accuracy_matching_unit_is_clean():
    assert check_accuracy(rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим")), UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_stale_record_is_found():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == ["T1"]


def test_t1_boundary_2024_09_01_is_not_stale():
    # Зааг: "< 2024-09-01" тул яг 2024-09-01 хуучирсан БИШ
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"))) == []


def test_timeliness_invalid_date_is_not_double_counted():
    assert check_timeliness(rows_of(row(updated_at="2019/01/01"))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combo():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", job_title="Профессор"))
    assert k_anonymity(rows) == [4]
