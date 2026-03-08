import pytest
from fastapi import status


class TestMatches:
    """Tests para el endpoint de partidas"""

    @pytest.fixture(autouse=True)
    def setup_users(self, client):
        """Crear usuarios antes de cada test"""
        self.user_ids = []
        for i in range(4):
            response = client.post("/users/", json={
                "username": f"jugador_{i}",
                "email": f"jugador{i}@test.com"
            })
            self.user_ids.append(response.json()["id"])

    def test_create_match_1v1_success(self, client):
        """Test crear partida 1vs1"""
        match_data = {
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        }
        response = client.post("/matches/", json=match_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["target_score"] == 30
        assert data["score_nosotros"] == 0
        assert data["score_ellos"] == 0
        assert data["status"] == "in_progress"

    def test_create_match_2v2_success(self, client):
        """Test crear partida 2vs2"""
        match_data = {
            "target_score": 15,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "nosotros"},
                {"user_id": self.user_ids[2], "team": "ellos"},
                {"user_id": self.user_ids[3], "team": "ellos"}
            ]
        }
        response = client.post("/matches/", json=match_data)

        assert response.status_code == status.HTTP_201_CREATED

    def test_create_match_invalid_target_score(self, client):
        """Test error con target_score inválido"""
        match_data = {
            "target_score": 20,  # Solo válido 15 o 30
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        }
        response = client.post("/matches/", json=match_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_match_invalid_player_count(self, client):
        """Test error con cantidad inválida de jugadores"""
        match_data = {
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"}
            ]
        }
        response = client.post("/matches/", json=match_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_match_missing_team(self, client):
        """Test error cuando falta un equipo"""
        match_data = {
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "nosotros"}
            ]
        }
        response = client.post("/matches/", json=match_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_match_nonexistent_user(self, client):
        """Test error con usuario inexistente"""
        match_data = {
            "target_score": 30,
            "players": [
                {"user_id": 9999, "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        }
        response = client.post("/matches/", json=match_data)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_list_matches(self, client):
        """Test listar partidas"""
        # Crear partida
        client.post("/matches/", json={
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })

        response = client.get("/matches/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert "players_nosotros" in data[0]
        assert "players_ellos" in data[0]

    def test_get_match_by_id(self, client):
        """Test obtener partida por ID"""
        create_response = client.post("/matches/", json={
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })
        match_id = create_response.json()["id"]

        response = client.get(f"/matches/{match_id}")

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["id"] == match_id

    def test_get_match_not_found(self, client):
        """Test obtener partida inexistente"""
        response = client.get("/matches/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_score_nosotros(self, client):
        """Test sumar puntos a nosotros"""
        create_response = client.post("/matches/", json={
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })
        match_id = create_response.json()["id"]

        response = client.patch(f"/matches/{match_id}/score", json={
            "team": "nosotros",
            "points": 3
        })

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["score_nosotros"] == 3
        assert data["score_ellos"] == 0

    def test_update_score_ellos(self, client):
        """Test sumar puntos a ellos"""
        create_response = client.post("/matches/", json={
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })
        match_id = create_response.json()["id"]

        response = client.patch(f"/matches/{match_id}/score", json={
            "team": "ellos",
            "points": 5
        })

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["score_nosotros"] == 0
        assert data["score_ellos"] == 5

    def test_update_score_match_finished(self, client):
        """Test que el partido se marca como terminado al alcanzar target"""
        create_response = client.post("/matches/", json={
            "target_score": 15,  # Target más bajo para test
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })
        match_id = create_response.json()["id"]

        # Sumar 15 puntos para ganar
        for _ in range(5):
            client.patch(f"/matches/{match_id}/score", json={
                "team": "nosotros",
                "points": 3
            })

        # Verificar que terminó
        response = client.get(f"/matches/{match_id}")
        data = response.json()

        assert data["score_nosotros"] >= 15
        assert data["winner"] == "nosotros"
        assert data["status"] == "finished"

    def test_update_score_finished_match(self, client):
        """Test error al actualizar partida terminada"""
        create_response = client.post("/matches/", json={
            "target_score": 15,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })
        match_id = create_response.json()["id"]

        # Terminar la partida
        for _ in range(5):
            client.patch(f"/matches/{match_id}/score", json={
                "team": "nosotros",
                "points": 3
            })

        # Intentar agregar más puntos
        response = client.patch(f"/matches/{match_id}/score", json={
            "team": "ellos",
            "points": 1
        })

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_add_hand_to_match(self, client):
        """Test agregar mano/jugada a una partida"""
        create_response = client.post("/matches/", json={
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })
        match_id = create_response.json()["id"]

        hand_data = {
            "envido_nosotros": 33,
            "envido_ellos": 27,
            "envido_winner": "nosotros",
            "truco_level": 2,
            "truco_winner": "ellos",
            "points_nosotros": 2,
            "points_ellos": 2
        }
        response = client.post(f"/matches/{match_id}/hands", json=hand_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["envido_winner"] == "nosotros"
        assert data["truco_level"] == 2

    def test_delete_match(self, client):
        """Test eliminar partida"""
        create_response = client.post("/matches/", json={
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })
        match_id = create_response.json()["id"]

        response = client.delete(f"/matches/{match_id}")

        assert response.status_code == status.HTTP_204_NO_CONTENT

        # Verificar que ya no existe
        get_response = client.get(f"/matches/{match_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND