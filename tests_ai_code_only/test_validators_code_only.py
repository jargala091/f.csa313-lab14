"""
Туршилт: AI-д (Claude Opus 5.5, 2026-12-18) validators.py-гийн ЗӨВХӨН кодыг (docstring-гүй)
өгч бичүүлсэн тестүүд. Спецификаци байхгүй тул AI кодын одоогийн үйлдлийг "зөв" гэж үзсэн.
"""
from validators import is_valid_email, password_strength


def test_email_with_at_is_valid():
    assert is_valid_email("user@example.com") is True


def test_email_without_at_is_invalid():
    assert is_valid_email("user.example.com") is False


def test_test_com_is_rejected():
    assert is_valid_email("user@test.com") is False


def test_uppercase_test_com_is_accepted():
    # Код endswith("@test.com") тул том үсгээр бичсэнийг хүлээж авна
    assert is_valid_email("user@TEST.COM") is True


def test_multiple_at_signs_accepted():
    # Код зөвхөн '@' байгаа эсэхийг шалгадаг
    assert is_valid_email("a@b@c.com") is True


def test_domain_without_dot_accepted():
    assert is_valid_email("user@localhost") is True


def test_empty_local_part_accepted():
    assert is_valid_email("@example.com") is True


def test_short_password_weak():
    assert password_strength("abc12") == "weak"


def test_letters_and_digits_strong():
    assert password_strength("abcd1234") == "strong"


def test_letters_only_medium():
    assert password_strength("abcdefgh") == "medium"


def test_digits_only_medium():
    assert password_strength("12345678") == "medium"
