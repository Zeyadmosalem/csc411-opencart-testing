import pytest

from tests.support import epbva


@pytest.fixture(scope="module", autouse=True)
def fresh_database():
    """Reset to the seeded baseline before each test module (EP/BVA suite)."""
    epbva.reset_db()
    yield


@pytest.fixture
def shop(settings):
    return epbva.Shop(settings)


def pytest_terminal_summary(terminalreporter):
    stats = terminalreporter.stats
    passed = len(stats.get("passed", []))
    xfailed = len(stats.get("xfailed", []))
    xpassed = len(stats.get("xpassed", []))
    skipped = len(stats.get("skipped", []))
    failed = len(stats.get("failed", [])) + len(stats.get("error", []))
    terminalreporter.write_sep(
        "=", f"EP/BVA summary: {passed} passed, {failed} failed, {xfailed} xfailed, "
             f"{xpassed} xpassed (strict xfail turns these into failures), {skipped} skipped")
