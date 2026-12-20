import pytest

from database.connection import connect, initialize


@pytest.fixture
def conn():
    connection = connect(":memory:")
    initialize(connection)
    yield connection
    connection.close()