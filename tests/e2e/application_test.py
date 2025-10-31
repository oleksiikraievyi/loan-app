import pytest

from typing import Generator
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def test_client() -> Generator[TestClient, None, None]:
    with TestClient(app) as client:
        yield client


def create_application_request(
    applicant_id: str = "test-applicant-default",
    amount: int = 10000,
    term_months: int = 12,
) -> dict:
    return {"applicant_id": applicant_id, "amount": amount, "term_months": term_months}


class TestCreateApplication:
    def test_create_application_success(self, test_client: TestClient):
        payload = create_application_request(applicant_id="test-applicant-123")
        response = test_client.post("/applications/", json=payload)

        assert response.status_code == 204

    @pytest.mark.parametrize(
        "create_request",
        [
            create_application_request(applicant_id="test-applicant-456", amount=0),
            create_application_request(
                applicant_id="test-applicant-789", amount=-5000, term_months=24
            ),
            create_application_request(
                applicant_id="test-applicant-101", amount=5000, term_months=0
            ),
            create_application_request(
                applicant_id="test-applicant-102", amount=50000, term_months=61
            ),
            create_application_request(applicant_id=None),
            create_application_request(applicant_id="test-applicant-103", amount=None),
        ],
    )
    def test_create_application_invalid_request(
        self, test_client: TestClient, create_request: dict
    ):
        response = test_client.post("/applications/", json=create_request)
        assert response.status_code == 422


class TestGetApplication:
    def test_get_application_success(self, test_client: TestClient):
        applicant_id = "test-applicant-get-200"
        create_payload = create_application_request(
            applicant_id=applicant_id, amount=15000, term_months=18
        )

        create_response = test_client.post("/applications/", json=create_payload)
        assert create_response.status_code == 204

        get_response = test_client.get(f"/applications/{applicant_id}")

        assert get_response.status_code == 200
        assert get_response.json() == {
            "id": applicant_id,
            "applicant_id": applicant_id,
            "amount": 15000,
            "term_months": 18,
            "status": "approved",
        }

    def test_get_application_not_found(self, test_client: TestClient):
        non_existent_id = "non-existent-applicant-999"
        response = test_client.get(f"/applications/{non_existent_id}")

        assert response.status_code == 404

    def test_get_application_empty_applicant_id(self, test_client: TestClient):
        response = test_client.get("/applications/")
        assert response.status_code - -404
