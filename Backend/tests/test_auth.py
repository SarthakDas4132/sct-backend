from fastapi import status


def test_register_and_login(client):
    reg_payload = {
        "username": "procurement_exec",
        "email": "exec@tractoros.com",
        "password": "securepassword123",
        "full_name": "John Doe",
    }
    resp = client.post("/api/v1/auth/register", json=reg_payload)
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    data = resp.json()
    assert data["username"] == "procurement_exec"
    assert "id" in data

    login_payload = {"username": "procurement_exec", "password": "securepassword123"}
    resp = client.post("/api/v1/auth/login", data=login_payload)
    assert resp.status_code == status.HTTP_200_OK, resp.text
    token_data = resp.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"

    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    resp = client.get("/api/v1/auth/me", headers=headers)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["email"] == "exec@tractoros.com"
