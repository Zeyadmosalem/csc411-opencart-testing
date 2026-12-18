"""EP e-mail and BVA first/last name length for registration (ep-bva.md sections 2, 3; REQ-09). HTTP."""
import pytest

from tests.support.epbva import sql_value, tc, unique_email

SEEDED_EMAIL = "test.customer@example.com"


def _accounts(email):
    return int(sql_value(f"SELECT COUNT(*) FROM oc_customer WHERE email='{email}'"))


def _created(response):
    return "redirect" in response and "account/success" in response["redirect"]


def _assert_created(shop, **fields):
    email = fields.setdefault("email", unique_email())
    response = shop.register(**fields)
    assert _created(response), f"expected account created, got {response}"
    assert _accounts(email) == 1


def _assert_rejected(shop, field, **fields):
    email = fields.setdefault("email", unique_email())
    response = shop.register(**fields)
    assert "error" in response, f"expected an error, got {response}"
    assert field in response["error"], f"expected a {field!r} error, got {response}"
    assert not _created(response)
    return email, response


# ------------------------------------------------------------- e-mail (EP)
@tc("TC-F7-EP-01")
def test_email_valid_creates_account(shop, tc_id):
    """TC-F7-EP-01"""
    _assert_created(shop, email="new.user01@example.com")


@tc("TC-F7-EP-02")
def test_email_already_registered_warns(shop, tc_id):
    """TC-F7-EP-02"""
    before = _accounts(SEEDED_EMAIL)
    response = shop.register(email=SEEDED_EMAIL)
    assert "already registered" in response.get("error", {}).get("warning", ""), response
    assert _accounts(SEEDED_EMAIL) == before == 1


@pytest.mark.parametrize("email", [
    pytest.param("new.user.example.com", id="TC-F7-EP-03"),
    pytest.param("newuser@", id="TC-F7-EP-04"),
    pytest.param("", id="TC-F7-EP-05"),
    pytest.param("a" * 85 + "@example.com", id="TC-F7-EP-06"),
])
def test_email_invalid_rejected(shop, email):
    response = shop.register(email=email)
    assert "email" in response.get("error", {}), response
    assert _accounts(email) == 0


# ------------------------------------------------- first / last name (BVA)
# (length label, value, accepted)
_BOUNDS = [("0", "", False), ("1", "A", True), ("2", "Al", True),
           ("31", "a" * 31, True), ("32", "a" * 32, True), ("33", "a" * 33, False)]

FIRST = [pytest.param(v, ok, id=f"TC-F7-BVA-{n:02d}") for n, (_, v, ok) in
         zip(range(1, 7), _BOUNDS)] + [
    pytest.param("   ", False, id="TC-F7-BVA-07"),
    pytest.param("\u0632" * 32, True, id="TC-F7-BVA-08"),
]
LAST = [pytest.param(v, ok, id=f"TC-F7-BVA-{n:02d}") for n, (_, v, ok) in
        zip(range(9, 15), _BOUNDS)]


@pytest.mark.parametrize("firstname,accepted", FIRST)
def test_first_name_length(shop, firstname, accepted):
    if accepted:
        _assert_created(shop, firstname=firstname)
    else:
        email, _ = _assert_rejected(shop, "firstname", firstname=firstname)
        assert _accounts(email) == 0


@pytest.mark.parametrize("lastname,accepted", LAST)
def test_last_name_length(shop, lastname, accepted):
    if accepted:
        _assert_created(shop, lastname=lastname)
    else:
        email, _ = _assert_rejected(shop, "lastname", lastname=lastname)
        assert _accounts(email) == 0


# ------------------------------------------- password and e-mail length (BVA)
# ep-bva.md section 10 (v1.2). REQ-09: password 6-40 characters, e-mail at most 96.
PASSWORD = [pytest.param(n, ok, id=f"TC-F7-BVA-{i}") for i, (n, ok) in zip(
    range(15, 21), [(5, False), (6, True), (7, True), (39, True), (40, True), (41, False)])]


@pytest.mark.parametrize("length,accepted", PASSWORD)
def test_password_length(shop, length, accepted):
    password = "Aa1!" + "x" * (length - 4)
    assert len(password) == length
    if accepted:
        _assert_created(shop, password=password)
    else:
        email, _ = _assert_rejected(shop, "password", password=password)
        assert _accounts(email) == 0


def _email_of_length(total):
    """Well-formed address of exactly `total` characters (local part and labels within RFC limits)."""
    local = "u" + uuid_part()
    domain_len = total - len(local) - 1
    assert 4 <= domain_len <= 120
    labels, remaining = [], domain_len - len(".com")
    while remaining > 0:
        n = min(remaining, 50)
        if remaining - n == 1:  # never leave a 1-char remainder that would need a dot
            n -= 1
        labels.append("d" * n)
        remaining -= n + 1  # label plus its dot
    address = f"{local}@{'.'.join(labels)}.com"
    assert len(address) == total, (len(address), total)
    return address


def uuid_part():
    return unique_email("")[1:11]


@pytest.mark.parametrize("length,accepted", [
    pytest.param(96, True, id="TC-F7-BVA-21"),
    pytest.param(97, False, id="TC-F7-BVA-22"),
])
def test_email_length(shop, length, accepted):
    email = _email_of_length(length)
    assert len(email) == length
    if accepted:
        _assert_created(shop, email=email)
    else:
        response = shop.register(email=email)
        assert "email" in response.get("error", {}), response
        assert not _created(response)
        assert _accounts(email) == 0
