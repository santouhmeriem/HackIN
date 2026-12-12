from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import build_engine
from app.main import create_app
from app.models import (
    DistributionTransfer,
    ExportCandidate,
    Listing,
    Order,
    Season,
    SupplySnapshot,
    User,
)
from app.seed_demo import DEMO_MANAGER_EMAIL, DEMO_PASSWORD, seed_demo_data


def test_demo_seed_is_complete_and_idempotent(tmp_path):
    database_url = f"sqlite:///{tmp_path / 'demo.db'}"
    engine = build_engine(database_url)

    assert seed_demo_data(engine) is True
    assert seed_demo_data(engine) is False

    with sessionmaker(bind=engine)() as db:
        assert db.query(User).count() == 6
        assert db.query(Listing).count() == 3
        assert db.query(Order).count() == 4
        assert db.query(Season).count() == 1
        assert db.query(SupplySnapshot).count() == 4
        assert db.query(DistributionTransfer).count() == 1
        assert db.query(ExportCandidate).count() == 1

    with TestClient(create_app(database_url)) as client:
        login = client.post(
            "/api/auth/login",
            data={"username": DEMO_MANAGER_EMAIL, "password": DEMO_PASSWORD},
        )
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        assert len(client.get("/api/listings").json()) == 3
        dashboard = client.get("/api/manager/dashboard", headers=headers)
        assert dashboard.status_code == 200
        assert dashboard.json()["completed_marketplace_orders"] == 1
