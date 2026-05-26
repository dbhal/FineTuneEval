import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def experiment_id(client):
    r = await client.post("/api/v1/experiments", json={"name": "eval test"})
    return r.json()["id"]


@pytest.mark.asyncio
async def test_training_logs_empty(client, experiment_id):
    r = await client.get(f"/api/v1/experiments/{experiment_id}/training-logs")
    assert r.status_code == 200
    assert r.json() == []


@pytest.mark.asyncio
async def test_insert_training_logs(client, experiment_id):
    logs = [{"step": 1, "epoch": 0.1, "loss": 2.5, "learning_rate": 0.0002}]
    r = await client.post(f"/api/v1/experiments/{experiment_id}/training-logs", json=logs)
    assert r.status_code == 201
    assert r.json()["inserted"] == 1

    r2 = await client.get(f"/api/v1/experiments/{experiment_id}/training-logs")
    assert len(r2.json()) == 1


@pytest.mark.asyncio
async def test_eval_results_empty(client, experiment_id):
    r = await client.get(f"/api/v1/experiments/{experiment_id}/eval-results")
    assert r.status_code == 200
    assert r.json() == []


@pytest.mark.asyncio
async def test_eval_samples_empty(client, experiment_id):
    r = await client.get(f"/api/v1/experiments/{experiment_id}/eval-samples")
    assert r.status_code == 200
    assert r.json() == []


@pytest.mark.asyncio
async def test_eval_not_found(client):
    r = await client.get("/api/v1/experiments/nonexistent/eval-results")
    assert r.status_code == 404
