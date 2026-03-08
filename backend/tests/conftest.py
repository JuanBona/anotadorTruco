import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base, get_db
from app.main import app
from app import models


SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Crea una base de datos en memoria para cada test"""
    Base.metadata.create_all(bind=engine)
    db_session = TestingSessionLocal()
    try:
        yield db_session
    finally:
        db_session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Cliente de prueba con la base de datos inyectada"""
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def sample_user_data():
    return {"username": "juan_rosario", "email": "juan@rosario.com"}


@pytest.fixture
def create_test_user(client):
    """Helper fixture para crear un usuario de prueba"""
    def _create(username="test_user", email="test@test.com"):
        response = client.post("/users/", json={"username": username, "email": email})
        return response.json()
    return _create


@pytest.fixture
def create_test_match(client, create_test_user):
    """Helper fixture para crear una partida de prueba"""
    def _create(target_score=30, players=None):
        if players is None:
            user1 = create_test_user("player1", "p1@test.com")
            user2 = create_test_user("player2", "p2@test.com")
            players = [
                {"user_id": user1["id"], "team": "nosotros"},
                {"user_id": user2["id"], "team": "ellos"}
            ]
        response = client.post("/matches/", json={
            "target_score": target_score,
            "players": players
        })
        return response.json()
    return _create