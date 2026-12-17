"""
AI-аар (Claude Opus 5.5, 2026-12-18) validators.py-г БҮТНЭЭР нь (docstring-спецификаци + код)
өгч бичүүлсэн тестүүд. Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бичсэн.
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
def test_valid_simple_email():
    assert is_valid_email("bold@example.com") is True


def test_valid_email_short_domain():
    # Спецификацийн жишээ: домэйн b.co
    assert is_valid_email("a@b.co") is True


def test_valid_email_subdomain():
    assert is_valid_email("user@mail.example.mn") is True


def test_no_at_sign_is_invalid():
    # Дүрэм 1: '@' яг нэг
    assert is_valid_email("bold.example.com") is False


def test_two_at_signs_is_invalid():
    # Дүрэм 1: '@' яг НЭГ байх ёстой
    assert is_valid_email("a@@b.com") is False


def test_two_separate_at_signs_is_invalid():
    assert is_valid_email("a@b@c.com") is False


def test_domain_without_dot_is_invalid():
    # Дүрэм 2: '@'-ийн дараа дор хаяж нэг '.'
    assert is_valid_email("bold@localhost") is False


def test_dot_only_before_at_is_invalid():
    # '.' нь '@'-ийн ӨМНӨ байгаа нь дүрэм 2-ыг хангахгүй
    assert is_valid_email("bold.b@example") is False


def test_empty_local_part_is_invalid():
    # Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш
    assert is_valid_email("@example.com") is False


def test_empty_string_is_invalid():
    assert is_valid_email("") is False


def test_test_com_domain_rejected():
    # Дүрэм 4
    assert is_valid_email("user@test.com") is False


def test_test_com_domain_uppercase_rejected():
    # Дүрэм 4: домэйн нэр том/жижиг үсэг ялгадаггүй тул TEST.COM ч мөн test.com
    assert is_valid_email("A@TEST.COM") is False


def test_dot_right_after_at_follows_spec_literally():
    # "a@.com" — спецификаци тодорхойгүй. Дүрэм 2 зөвхөн "'@'-ийн дараа дор хаяж нэг '.'"
    # гэж заадаг бөгөөд "a@.com" үүнийг хангана. Спецификацид байхгүй дүрэм
    # (домэйны нэр '.'-ээр эхлэхгүй) зохиохгүй тул True гэж хүлээнэ.
    # Тодруулах асуулт README-д бүртгэгдсэн.
    assert is_valid_email("a@.com") is True


def test_similar_domain_not_rejected():
    # mytest.com нь test.com биш
    assert is_valid_email("user@mytest.com") is True


# ---------------------------------------------------------------- password_strength
@pytest.mark.parametrize("pw", ["", "a", "abc123", "Abc1234"])
def test_short_password_is_weak(pw):
    assert password_strength(pw) == "weak"


def test_exactly_8_letters_and_digits_is_strong():
    # Зааг утга: урт == 8
    assert password_strength("abcd1234") == "strong"


def test_7_chars_with_letters_and_digits_is_weak():
    # Зааг утга: урт == 7
    assert password_strength("abc1234") == "weak"


def test_only_letters_is_medium():
    assert password_strength("abcdefgh") == "medium"


def test_only_digits_is_medium():
    assert password_strength("12345678") == "medium"


def test_long_strong_password():
    assert password_strength("CorrectHorse2026") == "strong"


def test_symbols_and_digits_without_letter_is_medium():
    assert password_strength("!!!!1234") == "medium"


def test_cyrillic_letters_with_digit_is_strong():
    # "үсэг" гэдэгт кирилл үсэг ч орно
    assert password_strength("нууцүг12") == "strong"
