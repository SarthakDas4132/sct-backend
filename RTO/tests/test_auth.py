def test_login_success(client):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "junnar_exec", "password": "password123"}
    )
    assert response.status_code == 200
    json_data = response.json()
    assert "access_token" in json_data
    assert json_data["token_type"] == "bearer"

def test_login_incorrect_password(client):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "junnar_exec", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert "Incorrect username or password" in response.json()["detail"]

def test_get_me_unauthorized(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401

def test_get_me_success(client):
    # First login
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "junnar_exec", "password": "password123"}
    )
    token = login_response.json()["access_token"]
    
    # Get profile
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["username"] == "junnar_exec"
    assert json_data["role"] == "Branch RTO Executive"
    assert json_data["branch"] == "Junnar"

def test_register_user_success(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "new_exec",
            "email": "new@test.com",
            "password": "password123",
            "full_name": "New Exec",
            "role": "Branch RTO Executive",
            "branch": "Parner"
        }
    )
    assert response.status_code == 201
    assert response.json()["username"] == "new_exec"
    assert response.json()["branch"] == "Parner"
