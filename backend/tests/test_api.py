from datetime import date, timedelta

from app.models import Role, User
from app.security import hash_password


def register(client, *, email: str, role: str) -> dict:
    response = client.post(
        "/api/auth/register",
        json={
            "full_name": role.title() + " User",
            "organization_name": role.title() + " Organization",
            "wilaya_code": 16,
            "email": email,
            "password": "a-secure-test-password",
            "role": role,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def token_for(client, email: str) -> str:
    response = client.post(
        "/api/auth/login",
        data={"username": email, "password": "a-secure-test-password"},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def create_listing(client, farmer_token: str, quantity: str = "10.000") -> dict:
    today = date.today()
    response = client.post(
        "/api/listings",
        headers=auth(farmer_token),
        json={
            "product": "Spunta potatoes",
            "category": "Vegetables",
            "harvest_date": today.isoformat(),
            "wilaya_code": 9,
            "quantity_tonnes": quantity,
            "price_dzd_per_kg": "60.00",
            "order_deadline": (today + timedelta(days=30)).isoformat(),
            "notes": "25 kg sacks",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_manager(client) -> str:
    with client.app.state.session_factory() as db:
        db.add(
            User(
                full_name="Manager User",
                organization_name="Ministry",
                email="manager@example.com",
                password_hash=hash_password("a-secure-test-password"),
                role=Role.MANAGER,
            )
        )
        db.commit()
    return token_for(client, "manager@example.com")


def test_registration_login_and_role_protection(client):
    register(client, email="farmer@example.com", role="farmer")
    farmer_token = token_for(client, "farmer@example.com")

    assert client.get("/api/auth/me", headers=auth(farmer_token)).json()["role"] == "farmer"
    register(client, email="buyer@example.com", role="buyer")
    buyer_token = token_for(client, "buyer@example.com")
    today = date.today()
    forbidden_listing = client.post(
        "/api/listings",
        headers=auth(buyer_token),
        json={
            "product": "Spunta potatoes",
            "category": "Vegetables",
            "harvest_date": today.isoformat(),
            "wilaya_code": 9,
            "quantity_tonnes": "10",
            "price_dzd_per_kg": "60",
            "order_deadline": (today + timedelta(days=30)).isoformat(),
        },
    )
    assert forbidden_listing.status_code == 403
    assert client.post(
        "/api/auth/register",
        json={
            "full_name": "Manager",
            "organization_name": "Ministry",
            "wilaya_code": 16,
            "email": "public-manager@example.com",
            "password": "a-secure-test-password",
            "role": "manager",
        },
    ).status_code == 422


def test_marketplace_listing_and_search(client):
    register(client, email="farmer@example.com", role="farmer")
    farmer_token = token_for(client, "farmer@example.com")
    listing = create_listing(client, farmer_token)

    response = client.get("/api/listings", params={"q": "potato", "wilaya_code": 9})
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [listing["id"]]
    assert response.json()[0]["available_tonnes"] == "10.000"
    mine = client.get("/api/listings/mine", headers=auth(farmer_token))
    assert mine.status_code == 200
    assert [item["id"] for item in mine.json()] == [listing["id"]]
    invalid_dates = client.patch(
        f"/api/listings/{listing['id']}",
        headers=auth(farmer_token),
        json={
            "harvest_date": (date.today() + timedelta(days=10)).isoformat(),
            "order_deadline": (date.today() + timedelta(days=5)).isoformat(),
        },
    )
    assert invalid_dates.status_code == 422


def test_order_acceptance_reserves_stock_and_blocks_overselling(client):
    register(client, email="farmer@example.com", role="farmer")
    register(client, email="buyer-one@example.com", role="buyer")
    register(client, email="buyer-two@example.com", role="buyer")
    farmer_token = token_for(client, "farmer@example.com")
    buyer_one_token = token_for(client, "buyer-one@example.com")
    buyer_two_token = token_for(client, "buyer-two@example.com")
    listing = create_listing(client, farmer_token, quantity="1.000")

    def request_one_tonne(token: str) -> dict:
        response = client.post(
            "/api/orders",
            headers=auth(token),
            json={
                "listing_id": listing["id"],
                "quantity_tonnes": "1.000",
                "delivery_date": (date.today() + timedelta(days=5)).isoformat(),
                "delivery_wilaya_code": 16,
                "delivery_address": "Warehouse, Algiers",
            },
        )
        assert response.status_code == 201, response.text
        return response.json()

    first_order = request_one_tonne(buyer_one_token)
    second_order = request_one_tonne(buyer_two_token)
    accepted = client.patch(
        f"/api/orders/{first_order['id']}/decision",
        headers=auth(farmer_token),
        json={"status": "accepted"},
    )
    assert accepted.status_code == 200, accepted.text
    assert accepted.json()["status"] == "accepted"
    assert client.get("/api/listings").json() == []

    completed = client.patch(
        f"/api/orders/{first_order['id']}/status",
        headers=auth(farmer_token),
        json={"status": "completed"},
    )
    assert completed.status_code == 200, completed.text
    assert completed.json()["status"] == "completed"

    rejected = client.patch(
        f"/api/orders/{second_order['id']}/decision",
        headers=auth(farmer_token),
        json={"status": "accepted"},
    )
    assert rejected.status_code == 409


def test_manager_dashboard_aggregates_snapshots_and_decisions_are_persisted(client):
    manager_token = create_manager(client)
    headers = auth(manager_token)
    season_response = client.post(
        "/api/manager/seasons",
        headers=headers,
        json={
            "name": "Autumn 2025",
            "start_date": "2025-09-01",
            "end_date": "2025-11-30",
            "is_active": True,
        },
    )
    assert season_response.status_code == 201, season_response.text
    season_id = season_response.json()["id"]

    snapshot_response = client.post(
        "/api/manager/snapshots",
        headers=headers,
        json={
            "season_id": season_id,
            "region": "Centre",
            "commodity": "Potatoes",
            "production_tonnes": "500",
            "available_stock_tonnes": "120",
            "domestic_demand_tonnes": "100",
            "strategic_reserves_tonnes": "10",
        },
    )
    assert snapshot_response.status_code == 201, snapshot_response.text
    dashboard = client.get("/api/manager/dashboard", headers=headers).json()
    assert dashboard["totals_tonnes"]["exportable_surplus"] == 10.0
    assert dashboard["regions"][0]["classification"] == "surplus"

    transfer = client.post(
        "/api/manager/transfers",
        headers=headers,
        json={
            "commodity": "Potatoes",
            "source_region": "Centre",
            "target_region": "South",
            "quantity_tonnes": "5",
            "rationale": "Close forecast gap",
            "explanation": "Move stock to the region with the current shortage.",
        },
    )
    assert transfer.status_code == 201, transfer.text
    decision = client.patch(
        f"/api/manager/transfers/{transfer.json()['id']}/decision",
        headers=headers,
        json={"status": "approved", "decision_note": "Approved for dispatch."},
    )
    assert decision.status_code == 200, decision.text
    assert decision.json()["status"] == "approved"

    candidate = client.post(
        "/api/manager/export-candidates",
        headers=headers,
        json={"commodity": "Yellow onions", "region": "Centre", "quantity_tonnes": "18"},
    )
    assert candidate.status_code == 201, candidate.text
    export_decision = client.patch(
        f"/api/manager/export-candidates/{candidate.json()['id']}/decision",
        headers=headers,
        json={"status": "on_hold", "decision_note": "Recheck domestic reserves."},
    )
    assert export_decision.status_code == 200, export_decision.text
    assert export_decision.json()["status"] == "on_hold"


def test_manager_endpoints_require_manager_role(client):
    register(client, email="buyer@example.com", role="buyer")
    buyer_token = token_for(client, "buyer@example.com")
    assert client.get("/api/manager/seasons", headers=auth(buyer_token)).status_code == 403
    assert client.get("/api/manager/seasons").status_code == 401
