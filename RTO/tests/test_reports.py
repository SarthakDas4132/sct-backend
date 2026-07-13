def get_token(client, username):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": username, "password": "password123"}
    )
    return response.json()["access_token"]

def test_dashboard_stats_and_reports(client):
    token_junnar = get_token(client, "junnar_exec")
    token_manager = get_token(client, "rto_manager")
    
    # 1. Junnar exec creates a case
    client.post(
        "/api/v1/cases/",
        json={
            "case_type": "NEW",
            "customer_name": "Hardik Pandya",
            "customer_mobile": "9998881112",
            "registration_number": "MH-14-FU-0300",
            "model": "Model X"
        },
        headers={"Authorization": f"Bearer {token_junnar}"}
    )
    
    # 2. Junnar exec queries stats (should see 1 case in pending_documents)
    stats_res = client.get("/api/v1/dashboard/stats", headers={"Authorization": f"Bearer {token_junnar}"})
    assert stats_res.status_code == 200
    assert stats_res.json()["pending_documents"] == 1
    
    # 3. Junnar exec tries to fetch reports (should be 403 Access Denied)
    reports_bad = client.get("/api/v1/dashboard/reports", headers={"Authorization": f"Bearer {token_junnar}"})
    assert reports_bad.status_code == 403
    
    # 4. RTO Manager queries reports (should succeed and see branch data)
    reports_good = client.get("/api/v1/dashboard/reports", headers={"Authorization": f"Bearer {token_manager}"})
    assert reports_good.status_code == 200
    json_data = reports_good.json()
    assert len(json_data["branch_summary"]) == 3
    
    # Junnar summary should show total_cases = 1
    junnar_sum = next(b for b in json_data["branch_summary"] if b["branch"] == "Junnar")
    assert junnar_sum["total_cases"] == 1
    assert junnar_sum["completed_cases"] == 0
    
    # Daily trends should have at least 1 entry
    assert len(json_data["daily_trends"]) >= 1
    assert json_data["pending_documents_count"] == 1
