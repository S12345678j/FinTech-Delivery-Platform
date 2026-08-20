from decimal import Decimal

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def get_auth_headers():
    """Register/login a test customer and return JWT headers."""
    email = "test-loan-user@example.com"
    password = "StrongPassword123!"

    register_response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert register_response.status_code in (201, 409)

    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}",
    }


def create_test_loan(headers):
    return client.post(
        "/loans/",
        headers=headers,
        json={
            "applicant_name": "Test User",
            "amount": 500000,
            "tenure_months": 60,
            "employment_status": "employed",
        },
    )


def test_create_loan():
    headers = get_auth_headers()

    response = create_test_loan(headers)

    assert response.status_code == 201

    data = response.json()

    assert data["applicant_name"] == "Test User"
    assert Decimal(data["amount"]) == Decimal("500000.00")
    assert data["tenure_months"] == 60
    assert data["employment_status"] == "employed"
    assert data["status"] == "pending"


def test_get_loan():
    headers = get_auth_headers()

    create_response = create_test_loan(headers)

    assert create_response.status_code == 201

    loan_id = create_response.json()["id"]

    response = client.get(
        f"/loans/{loan_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == loan_id


def test_list_loans():
    headers = get_auth_headers()

    create_test_loan(headers)

    response = client.get(
        "/loans/",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) >= 1


def test_update_loan():
    headers = get_auth_headers()

    create_response = create_test_loan(headers)

    assert create_response.status_code == 201

    loan_id = create_response.json()["id"]

    response = client.patch(
        f"/loans/{loan_id}",
        headers=headers,
        json={
            "amount": 750000,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == loan_id
    assert Decimal(data["amount"]) == Decimal("750000.00")


def test_nonexistent_loan_returns_404():
    headers = get_auth_headers()

    response = client.get(
        "/loans/999999",
        headers=headers,
    )

    assert response.status_code == 404


def test_invalid_amount_rejected():
    headers = get_auth_headers()

    response = client.post(
        "/loans/",
        headers=headers,
        json={
            "applicant_name": "Test User",
            "amount": -50000,
            "tenure_months": 60,
            "employment_status": "employed",
        },
    )

    assert response.status_code == 422


def test_invalid_tenure_rejected():
    headers = get_auth_headers()

    response = client.post(
        "/loans/",
        headers=headers,
        json={
            "applicant_name": "Test User",
            "amount": 500000,
            "tenure_months": 0,
            "employment_status": "employed",
        },
    )

    assert response.status_code == 422


def test_invalid_status_rejected():
    headers = get_auth_headers()

    response = client.post(
        "/loans/",
        headers=headers,
        json={
            "applicant_name": "Test User",
            "amount": 500000,
            "tenure_months": 60,
            "employment_status": "employed",
            "status": "hacked",
        },
    )

    assert response.status_code == 422