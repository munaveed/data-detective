import pytest

from detective.db import connect


@pytest.fixture
def conn():
    """A connection whose changes are always undone after the test."""
    connection = connect()
    yield connection
    connection.rollback()
    connection.close()
