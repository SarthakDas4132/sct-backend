def get_token(client, username):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": "password123"}
    )
    return response.json()["access_token"]

def test_create_case_new_success(client):
    token = get_token(client, "junnar_exec")
    response = client.post(
        "/api/v1/cases/",
        json={
            "case_type": "NEW",
            "customer_name": "Rajesh Kumar",
            "customer_mobile": "9876543210",
            "customer_email": "rajesh@gmail.com",
            "registration_number": "MH-14-FU-1234",
            "model": "Mahindra Arjun Ultra",
            "invoice_number": "INV-2026-001"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["branch"] == "Junnar"
    assert json_data["case_type"] == "NEW"
    assert json_data["status"] == "Pending Documents"
    assert len(json_data["customer_parties"]) == 1
    assert json_data["customer_parties"][0]["party_type"] == "CUSTOMER"
    assert json_data["customer_parties"][0]["name"] == "Rajesh Kumar"
    assert len(json_data["document_checklist"]) == 8 # 5 Customer docs + 3 Vehicle docs (Invoice, RC, Insurance)

def test_create_case_transfer_success(client):
    token = get_token(client, "ambegaon_exec")
    response = client.post(
        "/api/v1/cases/",
        json={
            "case_type": "TRANSFER",
            "buyer_name": "Amit Shah",
            "buyer_mobile": "9999988888",
            "seller_name": "Vijay Mallya",
            "seller_mobile": "7777766666",
            "registration_number": "MH-14-FU-7777",
            "model": "Sonalika DI 35",
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["branch"] == "Ambegaon"
    assert json_data["case_type"] == "TRANSFER"
    assert len(json_data["customer_parties"]) == 2 # BUYER and SELLER
    assert len(json_data["document_checklist"]) == 10 # 3 Buyer + 3 Seller + 4 Vehicle (Existing RC, Existing Ins, New RC, New Ins)

def test_branch_scoping_enforcement(client):
    token_junnar = get_token(client, "junnar_exec")
    token_ambegaon = get_token(client, "ambegaon_exec")
    token_manager = get_token(client, "rto_manager")
    
    # 1. Junnar exec creates case
    case_response = client.post(
        "/api/v1/cases/",
        json={
            "case_type": "NEW",
            "customer_name": "Rajesh",
            "customer_mobile": "9876543210",
            "registration_number": "MH-14-FU-0001",
            "model": "Model 1"
        },
        headers={"Authorization": f"Bearer {token_junnar}"}
    )
    case_id = case_response.json()["id"]
    
    # 2. Junnar exec list cases (should see 1 case)
    junnar_list = client.get("/api/v1/cases/", headers={"Authorization": f"Bearer {token_junnar}"})
    assert len(junnar_list.json()) == 1
    
    # 3. Ambegaon exec list cases (should see 0 cases)
    amb_list = client.get("/api/v1/cases/", headers={"Authorization": f"Bearer {token_ambegaon}"})
    assert len(amb_list.json()) == 0
    
    # 4. Ambegaon exec tries to fetch Junnar case directly (should be 403 Forbidden)
    direct_fetch_bad = client.get(f"/api/v1/cases/{case_id}", headers={"Authorization": f"Bearer {token_ambegaon}"})
    assert direct_fetch_bad.status_code == 403
    
    # 5. RTO Manager lists cases (should see 1 case)
    mgr_list = client.get("/api/v1/cases/", headers={"Authorization": f"Bearer {token_manager}"})
    assert len(mgr_list.json()) == 1
    
    # 6. RTO Manager fetches Junnar case directly (should be 200)
    direct_fetch_good = client.get(f"/api/v1/cases/{case_id}", headers={"Authorization": f"Bearer {token_manager}"})
    assert direct_fetch_good.status_code == 200

def test_add_remark(client):
    token = get_token(client, "junnar_exec")
    case_res = client.post(
        "/api/v1/cases/",
        json={
            "case_type": "NEW",
            "customer_name": "Rajesh",
            "customer_mobile": "9876543210",
            "registration_number": "MH-14-FU-0002",
            "model": "Model 1"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    case_id = case_res.json()["id"]
    
    response = client.post(
        "/api/v1/cases/{}/remarks".format(case_id),
        json={"content": "Verified customer identity manually."},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["content"] == "Verified customer identity manually."
    assert response.json()["created_by_user"] == "junnar_exec"
