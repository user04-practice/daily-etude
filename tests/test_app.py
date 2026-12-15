import pytest

from dailyetude import create_app

@pytest.fixture
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    return app.test_client()

def test_index_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200


def test_index_shows_app_name(client):
    response = client.get("/")
    assert "Daily Etude" in response.get_data(as_text=True)