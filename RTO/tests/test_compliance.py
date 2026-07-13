import io

def get_token(client, username):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": "password123"}
    )
    return response.json()["access_token"]

def test_compliance_updates(client):
    token = get_token(client, "junnar_exec")
    
    # Create Case
    case_res = client.post(
        "/api/v1/cases/",
        json={
            "case_type": "NEW",
            "customer_name": "Krunal Pandya",
            "customer_mobile": "9998882221",
            "registration_number": "MH-14-FU-0200",
            "model": "Mahindra Arjun Ultra 605"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    case_id = case_res.json()["id"]
    
    # 1. Upload and verify all pre-registration docs
    pre_reg_docs = [
        ("Aadhaar", "CUSTOMER", "CUSTOMER"),
        ("PAN", "CUSTOMER", "CUSTOMER"),
        ("Address Proof", "CUSTOMER", "CUSTOMER"),
        ("Photo", "CUSTOMER", "CUSTOMER"),
        ("Signature", "CUSTOMER", "CUSTOMER"),
        ("Invoice", "VEHICLE", None)
    ]
    
    for dtype, cat, party in pre_reg_docs:
        up_data = {
            "category": cat,
            "document_type": dtype,
            "provider": "manual"
        }
        if party:
            up_data["party_type"] = party
            
        file_payload = {"file": (f"{dtype.lower()}.pdf", io.BytesIO(b"dummy content"), "application/pdf")}
        up_res = client.post(
            f"/api/v1/documents/{case_id}/upload",
            data=up_data,
            files=file_payload,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert up_res.status_code == 200
        
        # Verify
        v_res = client.post(
            f"/api/v1/documents/{case_id}/verify",
            json={
                "document_category": cat,
                "document_type": dtype,
                "party_type": party,
                "status": "Verified"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert v_res.status_code == 200
        
    # After pre-reg verified, overall status should be "Ready for Registration"
    detail_res = client.get(f"/api/v1/cases/{case_id}", headers={"Authorization": f"Bearer {token}"})
    assert detail_res.json()["status"] == "Ready for Registration"
    
    # 2. Upload and verify post-registration compliance docs (RC and Insurance)
    post_reg_docs = [
        ("RC", "VEHICLE", None),
        ("Insurance", "VEHICLE", None)
    ]
    
    for dtype, cat, party in post_reg_docs:
        up_data = {
            "category": cat,
            "document_type": dtype,
            "provider": "manual"
        }
        file_payload = {"file": (f"{dtype.lower()}.pdf", io.BytesIO(b"dummy content"), "application/pdf")}
        up_res = client.post(
            f"/api/v1/documents/{case_id}/upload",
            data=up_data,
            files=file_payload,
            headers={"Authorization": f"Bearer {token}"}
        )
        assert up_res.status_code == 200
        
        # Verify
        v_res = client.post(
            f"/api/v1/documents/{case_id}/verify",
            json={
                "document_category": cat,
                "document_type": dtype,
                "party_type": party,
                "status": "Verified"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert v_res.status_code == 200

    # 3. Fetch case details - status should now be "Completed"
    final_res = client.get(f"/api/v1/cases/{case_id}", headers={"Authorization": f"Bearer {token}"})
    assert final_res.json()["status"] == "Completed"
