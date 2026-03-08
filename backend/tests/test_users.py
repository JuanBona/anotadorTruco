import pytest
from fastapi import status


class TestUsers:
    """Tests para el endpoint de usuarios"""

    def test_create_user_success(self, client, sample_user_data):
        """Test crear usuario correctamente"""
        response = client.post("/users/", json=sample_user_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["username"] == sample_user_data["username"]
        assert data["email"] == sample_user_data["email"]
        assert "id" in data

    def test_create_user_duplicate_username(self, client, sample_user_data):
        """Test error al crear usuario con username duplicado"""
        # Crear primer usuario
        client.post("/users/", json=sample_user_data)

        # Intentar crear con mismo username
        duplicate_data = {
            "username": sample_user_data["username"],
            "email": "otro@email.com"
        }
        response = client.post("/users/", json=duplicate_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_create_user_duplicate_email(self, client, sample_user_data):
        """Test error al crear usuario con email duplicado"""
        client.post("/users/", json=sample_user_data)

        duplicate_data = {
            "username": "otro_usuario",
            "email": sample_user_data["email"]
        }
        response = client.post("/users/", json=duplicate_data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_list_users_empty(self, client):
        """Test listar usuarios cuando no hay ninguno"""
        response = client.get("/users/")

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_list_users_with_data(self, client):
        """Test listar usuarios con datos"""
        # Crear varios usuarios
        for i in range(3):
            client.post("/users/", json={
                "username": f"usuario_{i}",
                "email": f"usuario{i}@test.com"
            })

        response = client.get("/users/")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 3

    def test_get_user_by_id(self, client, sample_user_data):
        """Test obtener usuario por ID"""
        create_response = client.post("/users/", json=sample_user_data)
        user_id = create_response.json()["id"]

        response = client.get(f"/users/{user_id}")

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["username"] == sample_user_data["username"]

    def test_get_user_not_found(self, client):
        """Test obtener usuario que no existe"""
        response = client.get("/users/999")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_get_user_by_username(self, client, sample_user_data):
        """Test buscar usuario por username"""
        client.post("/users/", json=sample_user_data)

        response = client.get(f"/users/username/{sample_user_data['username']}")

        assert response.status_code == status.HTTP_200_OK
        assert response.json()["username"] == sample_user_data["username"]