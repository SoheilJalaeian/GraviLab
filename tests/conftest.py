import pytest

from src.ingest import build


@pytest.fixture(scope="session")
def data():
    return build()
