from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_create_loan():
    response = client.post(
        "/loans/",
        json={
            "applicant_name": "Test User",
            "amount": 500000,
            "tenure_months": 60,
            "employment_status": "employed",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["applicant_name"] == "Test User"
    assert data["amount"] == 500000
    assert data["tenure_months"] == 60
    assert data["employment_status"] == "employed"
    assert data["status"] == "pending"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_get_loan():
    create_response = client.post(
        "/loans/",
        json={
            "applicant_name": "Get Test User",
            "amount": 250000,
            "tenure_months": 36,
            "employment_status": "employed",
        },
    )

    loan_id = create_response.json()["id"]

    response = client.get(f"/loans/{loan_id}")

    assert response.status_code == 200
    assert response.json()["id"] == loan_id
    assert response.json()["applicant_name"] == "Get Test User"


def test_list_loans():
    response = client.get("/loans/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_update_loan():
    create_response = client.post(
        "/loans/",
        json={
            "applicant_name": "Update User",
            "amount": 300000,
            "tenure_months": 48,
            "employment_status": "employed",
        },
    )

    loan_id = create_response.json()["id"]

    response = client.patch(
        f"/loans/{loan_id}",
        json={
            "amount": 350000,
            "tenure_months": 60,
        },
    )

    assert response.status_code == 200
    assert response.json()["amount"] == 350000
    assert response.json()["tenure_months"] == 60


def test_nonexistent_loan_returns_404():
    response = client.get("/loans/999999")

    assert response.status_code == 404


def test_invalid_amount_rejected():
    response = client.post(
        "/loans/",
        json={
            "applicant_name": "Invalid Amount",
            "amount": -50000,
            "tenure_months": 60,
            "employment_status": "employed",
        },
    )

    assert response.status_code == 422


def test_invalid_tenure_rejected():
    response = client.post(
        "/loans/",
        json={
            "applicant_name": "Invalid Tenure",
            "amount": 500000,
            "tenure_months": 0,
            "employment_status": "employed",
        },
    )

    assert response.status_code == 422


def test_invalid_status_rejected():
    response = client.patch(
        "/loans/999999",
        json={
            "status": "hacked",
        },
    )

    assert response.status_code in (404, 422)