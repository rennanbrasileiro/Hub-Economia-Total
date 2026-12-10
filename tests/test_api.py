import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine, select

import app.main as app_module
from app.admin import provision_admin
from app.main import app, User, Role

ADMIN_EMAIL = 'qa-admin@example.com'
ADMIN_PASSWORD = 'synthetic-only-password-for-tests'


@pytest.fixture(scope='module', autouse=True)
def isolated_database(tmp_path_factory):
    global client
    db_path = tmp_path_factory.mktemp('economia-test') / 'test.db'
    test_engine = create_engine(f'sqlite:///{db_path}', connect_args={'check_same_thread': False})
    previous_engine = app_module.engine
    app_module.engine = test_engine
    try:
        with TestClient(app) as client:
            with Session(test_engine) as session:
                assert session.exec(select(User).where(User.role == Role.ADMIN)).first() is None
                provision_admin(session, ADMIN_EMAIL, ADMIN_PASSWORD)
            yield
    finally:
        app_module.engine = previous_engine
        test_engine.dispose()


def login(email: str, password: str) -> str:
    resp = client.post("/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return resp.json()["access_token"]


def test_health_home_and_offers():
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    home = client.get("/")
    assert home.status_code == 200

    offers = client.get("/offers?only_active=true")
    assert offers.status_code == 200
    assert len(offers.json()) >= 4


def test_auth_alert_watchlist_and_notifications_flow():
    email = "flow_user@example.com"
    register = client.post("/auth/register", json={"email": email, "password": "123456", "role": "user"})
    assert register.status_code in (200, 400)

    token = login(email, "123456")
    headers = {"Authorization": f"Bearer {token}"}

    alert = client.post("/alerts", json={"keyword": "Smart TV", "target_price": 2500}, headers=headers)
    assert alert.status_code == 200

    add = client.post("/watchlist/1", headers=headers)
    assert add.status_code == 200

    watchlist = client.get("/watchlist/me", headers=headers)
    assert watchlist.status_code == 200
    assert isinstance(watchlist.json(), list)

    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    run_alerts = client.post("/alerts/run", headers=admin_headers)
    assert run_alerts.status_code == 200

    notifications = client.get("/notifications/me", headers=headers)
    assert notifications.status_code == 200
    assert isinstance(notifications.json(), list)


def test_coupon_subscription_and_affiliate_click():
    email = "assinante2@example.com"
    client.post("/auth/register", json={"email": email, "password": "123456", "role": "user"})

    token = login(email, "123456")
    headers = {"Authorization": f"Bearer {token}"}

    valid = client.post("/coupons/validate", json={"offer_id": 2, "code": "SAUDE20"})
    assert valid.status_code == 200
    assert valid.json()["valid"] is True

    subscribe = client.post("/billing/subscribe?plan=pro", headers=headers)
    assert subscribe.status_code == 200
    assert subscribe.json()["plan"] == "pro"

    click = client.post("/affiliate/click/1?partner=teste", headers=headers)
    assert click.status_code == 200
    assert click.json()["status"] == "tracked"


def test_admin_sources_ingestion_offer_create_and_analytics():
    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    headers = {"Authorization": f"Bearer {admin_token}"}

    list_sources = client.get("/sources", headers=headers)
    assert list_sources.status_code == 200
    assert len(list_sources.json()) >= 3

    create_source = client.post(
        "/sources",
        headers=headers,
        json={
            "name": "Fonte QA",
            "source_type": "api",
            "reliability_score": 0.95,
            "frequency_minutes": 30,
        },
    )
    assert create_source.status_code in (200, 409)

    run_ingestion = client.post("/admin/ingestion/run", headers=headers)
    assert run_ingestion.status_code == 200

    payload = {
        "source_id": 1,
        "offer_type": "retail",
        "title": "Notebook Ryzen 16GB",
        "merchant": "Loja X",
        "category": "eletronicos",
        "url": "https://example.com/notebook",
        "current_price": 2999,
        "previous_price": 3999,
        "shipping_cost": 20,
        "expires_at": "2030-01-01T00:00:00Z",
        "stock": 4,
        "cashback_pct": 2,
    }
    create_offer = client.post("/offers", json=payload, headers=headers)
    assert create_offer.status_code in (200, 409)

    analytics = client.get("/analytics/summary")
    assert analytics.status_code == 200
    assert "offers_total" in analytics.json()


def test_public_registration_cannot_grant_admin():
    response = client.post("/auth/register", json={
        "email": "admin-denied@example.com", "password": "synthetic-test-password", "role": "admin",
    })
    assert response.status_code == 403
