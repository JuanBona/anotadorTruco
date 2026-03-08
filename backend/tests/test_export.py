import pytest
from fastapi import status


class TestExport:
    """Tests para exportación de datos"""

    @pytest.fixture(autouse=True)
    def setup_data(self, client):
        """Crear datos de prueba"""
        # Crear usuarios
        self.user_ids = []
        for i in range(2):
            response = client.post("/users/", json={
                "username": f"export_user_{i}",
                "email": f"export{i}@test.com"
            })
            self.user_ids.append(response.json()["id"])

        # Crear partida
        match_response = client.post("/matches/", json={
            "target_score": 30,
            "players": [
                {"user_id": self.user_ids[0], "team": "nosotros"},
                {"user_id": self.user_ids[1], "team": "ellos"}
            ]
        })
        self.match_id = match_response.json()["id"]

        # Agregar algunas manos
        for i in range(3):
            client.post(f"/matches/{self.match_id}/hands", json={
                "envido_nosotros": 33 if i == 0 else 0,
                "envido_ellos": 27 if i == 0 else 0,
                "envido_winner": "nosotros" if i == 0 else None,
                "truco_level": 1 if i == 0 else 2 if i == 1 else 0,
                "truco_winner": "nosotros" if i < 2 else None,
                "points_nosotros": 2 if i == 0 else 3 if i == 1 else 1,
                "points_ellos": 0
            })

    def test_export_match_to_csv(self, client):
        """Test exportar partida a CSV"""
        response = client.get(f"/export/matches/{self.match_id}/csv")

        assert response.status_code == status.HTTP_200_OK
        assert "text/csv" in response.headers["content-type"]

        # Verificar contenido
        content = response.text
        assert "match_id" in content
        assert "hand_number" in content
        assert "points_nosotros" in content

    def test_export_match_not_found(self, client):
        """Test error al exportar partida inexistente"""
        response = client.get("/export/matches/999/csv")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_export_user_history_csv(self, client):
        """Test exportar historial de usuario a CSV"""
        response = client.get(f"/export/users/{self.user_ids[0]}/history/csv")

        assert response.status_code == status.HTTP_200_OK
        assert "text/csv" in response.headers["content-type"]

        content = response.text
        assert "match_id" in content
        assert "winner" in content

    def test_export_user_not_found(self, client):
        """Test error al exportar usuario inexistente"""
        response = client.get("/export/users/999/history/csv")

        assert response.status_code == status.HTTP_404_NOT_FOUND