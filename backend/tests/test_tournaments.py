import pytest
from fastapi import status


class TestTournaments:
    """Tests para el endpoint de torneos"""

    @pytest.fixture(autouse=True)
    def setup_users(self, client):
        """Crear usuarios antes de cada test"""
        self.user_ids = []
        for i in range(8):
            response = client.post("/users/", json={
                "username": f"torneo_player_{i}",
                "email": f"torneo{i}@test.com"
            })
            self.user_ids.append(response.json()["id"])

    def test_create_tournament_8_players(self, client):
        """Test crear torneo con 8 jugadores"""
        tournament_data = {
            "name": "Torneo del Bar",
            "player_ids": self.user_ids
        }
        response = client.post("/tournaments/", json=tournament_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == "Torneo del Bar"
        assert data["status"] == "pending"

    def test_create_tournament_4_players(self, client):
        """Test crear torneo con 4 jugadores"""
        tournament_data = {
            "name": "Mini Torneo",
            "player_ids": self.user_ids[:4]
        }
        response = client.post("/tournaments/", json=tournament_data)

        assert response.status_code == status.HTTP_201_CREATED

    def test_create_tournament_2_players(self, client):
        """Test crear torneo con 2 jugadores (final directa)"""
        tournament_data = {
            "name": "Final Directa",
            "player_ids": self.user_ids[:2]
        }
        response = client.post("/tournaments/", json=tournament_data)

        assert response.status_code == status.HTTP_201_CREATED

    def test_create_tournament_invalid_player_count(self, client):
        """Test error con cantidad no potencia de 2"""
        tournament_data = {
            "name": "Torneo Inválido",
            "player_ids": self.user_ids[:6]  # 6 no es potencia de 2
        }
        response = client.post("/tournaments/", json=tournament_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "potencia de 2" in response.json()["detail"].lower()

    def test_create_tournament_too_few_players(self, client):
        """Test error con menos de 2 jugadores"""
        tournament_data = {
            "name": "Torneo Inválido",
            "player_ids": [self.user_ids[0]]
        }
        response = client.post("/tournaments/", json=tournament_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_tournament_nonexistent_user(self, client):
        """Test error con usuario inexistente"""
        tournament_data = {
            "name": "Torneo Fantasma",
            "player_ids": [999, 888, self.user_ids[0], self.user_ids[1]]
        }
        response = client.post("/tournaments/", json=tournament_data)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_list_tournaments(self, client):
        """Test listar torneos"""
        # Crear torneo
        client.post("/tournaments/", json={
            "name": "Torneo Test",
            "player_ids": self.user_ids[:4]
        })

        response = client.get("/tournaments/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) >= 1

    def test_get_tournament_by_id(self, client):
        """Test obtener torneo por ID"""
        create_response = client.post("/tournaments/", json={
            "name": "Torneo Test",
            "player_ids": self.user_ids[:4]
        })
        tournament_id = create_response.json()["id"]

        response = client.get(f"/tournaments/{tournament_id}")

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["name"] == "Torneo Test"

    def test_get_tournament_not_found(self, client):
        """Test obtener torneo inexistente"""
        response = client.get("/tournaments/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_start_tournament(self, client):
        """Test iniciar torneo"""
        create_response = client.post("/tournaments/", json={
            "name": "Torneo a Iniciar",
            "player_ids": self.user_ids[:4]
        })
        tournament_id = create_response.json()["id"]

        response = client.post(f"/tournaments/{tournament_id}/start")

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == "in_progress"

    def test_start_tournament_already_started(self, client):
        """Test error al iniciar torneo ya iniciado"""
        create_response = client.post("/tournaments/", json={
            "name": "Torneo Doble",
            "player_ids": self.user_ids[:4]
        })
        tournament_id = create_response.json()["id"]

        # Iniciar primera vez
        client.post(f"/tournaments/{tournament_id}/start")

        # Intentar iniciar de nuevo
        response = client.post(f"/tournaments/{tournament_id}/start")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_get_tournament_bracket(self, client):
        """Test obtener bracket del torneo"""
        create_response = client.post("/tournaments/", json={
            "name": "Torneo Bracket",
            "player_ids": self.user_ids[:8]
        })
        tournament_id = create_response.json()["id"]

        response = client.get(f"/tournaments/{tournament_id}/bracket")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "rounds" in data
        assert data["status"] == "pending"
        # Para 8 jugadores: 3 rondas (4 partidos primera, 2 segunda, 1 final)
        assert len(data["rounds"]) > 0