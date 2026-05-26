import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health(client):
    r = await client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["service"] == "FineTuneEval"


@pytest.mark.asyncio
async def test_list_experiments(client):
    r = await client.get("/api/v1/experiments")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


@pytest.mark.asyncio
async def test_create_experiment(client):
    r = await client.post("/api/v1/experiments", json={"name": "test exp"})
    assert r.status_code == 201
    data = r.json()
    assert "id" in data
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_get_experiment(client):
    create = await client.post("/api/v1/experiments", json={"name": "detail test"})
    exp_id = create.json()["id"]
    r = await client.get(f"/api/v1/experiments/{exp_id}")
    assert r.status_code == 200
    assert r.json()["name"] == "detail test"


@pytest.mark.asyncio
async def test_get_experiment_not_found(client):
    r = await client.get("/api/v1/experiments/nonexistent")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_delete_experiment(client):
    create = await client.post("/api/v1/experiments", json={"name": "to delete"})
    exp_id = create.json()["id"]
    r = await client.delete(f"/api/v1/experiments/{exp_id}")
    assert r.status_code == 200
    check = await client.get(f"/api/v1/experiments/{exp_id}")
    assert check.status_code == 404


@pytest.mark.asyncio
async def test_metrics_summary(client):
    r = await client.get("/api/v1/metrics/summary")
    assert r.status_code == 200
    data = r.json()
    assert "total_experiments" in data
    assert "best_bleu" in data
