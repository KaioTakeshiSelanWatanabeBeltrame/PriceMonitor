from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    testing_session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_create_product_and_list(client: TestClient) -> None:
    payload = {"name": "Notebook Gamer", "url": "https://www.amazon.com.br/dp/123"}

    create_response = client.post("/products", json=payload)

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["name"] == payload["name"]
    assert created["current_price"] is None

    list_response = client.get("/products")

    assert list_response.status_code == 200
    body = list_response.json()
    assert len(body) == 1
    assert body[0]["url"] == payload["url"]


def test_create_product_rejects_duplicate_url(client: TestClient) -> None:
    payload = {"name": "Notebook Gamer", "url": "https://www.amazon.com.br/dp/123"}

    first = client.post("/products", json=payload)
    second = client.post("/products", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409


def test_scrape_endpoint_records_history(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    create_response = client.post(
        "/products",
        json={"name": "Mouse", "url": "https://www.mercadolivre.com.br/produto"},
    )
    product_id = create_response.json()["id"]

    monkeypatch.setattr("app.services.scraper_service.fetch_price_from_url", lambda _url: 199.90)

    scrape_response = client.post(f"/products/{product_id}/scrape")

    assert scrape_response.status_code == 200
    data = scrape_response.json()
    assert data["product_id"] == product_id
    assert data["price"] == 199.90

    history_response = client.get(f"/products/{product_id}/history")

    assert history_response.status_code == 200
    history_body = history_response.json()
    assert len(history_body["history"]) == 1
    assert history_body["history"][0]["price"] == 199.90
