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
