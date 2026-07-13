import io

def get_token(client, username):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": "password123"}
    )
    return response.json()["access_token"]

def test_upload_and_verify_document_flow(client):
    token = get_token(client, "junnar_exec")
    
    # 1. Create a NEW case
    case_res = client.post(
        "/api/v1/cases/",
        json={
            "case_type": "NEW",
            "customer_name": "Suresh Raina",
            "customer_mobile": "9998887776",
            "registration_number": "MH-14-FU-0100",
            "model": "Mahindra Arjun 555"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    case_id = case_res.json()["id"]
    
    # 2. Upload Aadhaar file
    file_data = {"file": ("aadhaar.pdf", io.BytesIO(b"dummy pdf content"), "application/pdf")}
    upload_res = client.post(
        f"/api/v1/documents/{case_id}/upload",
        data={
            "category": "CUSTOMER",
            "document_type": "Aadhaar",
            "party_type": "CUSTOMER",
            "provider": "manual"
        },
        files=file_data,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert upload_res.status_code == 200
    assert upload_res.json()["status"] == "Uploaded"
    assert "uploads/cases/" in upload_res.json()["file_path"].replace("\\", "/")
    
    # 3. Reject Aadhaar document (verification testing)
    reject_res = client.post(
        f"/api/v1/documents/{case_id}/verify",
        json={
            "document_category": "CUSTOMER",
            "document_type": "Aadhaar",
            "party_type": "CUSTOMER",
            "status": "Rejected",
            "remarks": "Aadhaar photo is blurred and address is not readable."
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert reject_res.status_code == 200
    assert reject_res.json()["status"] == "Rejected"
    assert reject_res.json()["remarks"] == "Aadhaar photo is blurred and address is not readable."
    
    # Check case detail check lists
    detail_res = client.get(f"/api/v1/cases/{case_id}", headers={"Authorization": f"Bearer {token}"})
    checklist = detail_res.json()["document_checklist"]
    aadhaar_item = next(item for item in checklist if item["document_type"] == "Aadhaar")
    assert aadhaar_item["status"] == "Rejected"
    assert aadhaar_item["remarks"] == "Aadhaar photo is blurred and address is not readable."
    
    # Verify the document now
    verify_res = client.post(
        f"/api/v1/documents/{case_id}/verify",
        json={
            "document_category": "CUSTOMER",
            "document_type": "Aadhaar",
            "party_type": "CUSTOMER",
            "status": "Verified"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert verify_res.status_code == 200
    assert verify_res.json()["status"] == "Verified"
    
    # Check detail checklist status again
    detail_res2 = client.get(f"/api/v1/cases/{case_id}", headers={"Authorization": f"Bearer {token}"})
    checklist2 = detail_res2.json()["document_checklist"]
    aadhaar_item2 = next(item for item in checklist2 if item["document_type"] == "Aadhaar")
    assert aadhaar_item2["status"] == "Verified"
    assert aadhaar_item2["remarks"] is None
