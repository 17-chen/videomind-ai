import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_db
from app.api import dependencies
from app.core.config import settings
from app.database.base import Base
from app.main import app
from app.models import Embedding, Summary, Transcript, User, Video  # noqa: F401
from app.services.auth import AuthIdentity


@pytest.fixture
def authenticated_api(monkeypatch: pytest.MonkeyPatch):
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    monkeypatch.setattr(settings, "auth_mode", "supabase")
    monkeypatch.setattr(
        dependencies,
        "decode_supabase_token",
        lambda token: AuthIdentity(subject=token, email=f"{token}@example.com"),
    )
    with Session(engine) as db:
        app.dependency_overrides[get_db] = lambda: db
        try:
            yield TestClient(app)
        finally:
            app.dependency_overrides.pop(get_db, None)
    engine.dispose()


def test_video_api_requires_access_token(authenticated_api: TestClient) -> None:
    response = authenticated_api.get("/api/v1/videos")
    assert response.status_code == 401


def test_video_api_hides_other_users_video(authenticated_api: TestClient) -> None:
    created = authenticated_api.post(
        "/api/v1/videos",
        headers={"Authorization": "Bearer alice"},
        json={"url": "https://www.bilibili.com/video/BV1example", "tags": []},
    )
    assert created.status_code == 201
    video_id = created.json()["id"]

    own_video = authenticated_api.get(f"/api/v1/videos/{video_id}", headers={"Authorization": "Bearer alice"})
    other_video = authenticated_api.get(f"/api/v1/videos/{video_id}", headers={"Authorization": "Bearer bob"})
    other_list = authenticated_api.get("/api/v1/videos", headers={"Authorization": "Bearer bob"})

    assert own_video.status_code == 200
    assert other_video.status_code == 404
    assert other_list.status_code == 200
    assert other_list.json()["total"] == 0


def test_one_click_route_requires_owner_and_users_model(authenticated_api: TestClient) -> None:
    created = authenticated_api.post(
        "/api/v1/videos",
        headers={"Authorization": "Bearer alice"},
        json={"url": "https://www.bilibili.com/video/BV1example", "tags": []},
    )
    video_id = created.json()["id"]
    assert authenticated_api.post(f"/api/v1/videos/{video_id}/run").status_code == 401
    assert authenticated_api.post(f"/api/v1/videos/{video_id}/run", headers={"Authorization": "Bearer bob"}).status_code == 404
    missing_model = authenticated_api.post(f"/api/v1/videos/{video_id}/run", headers={"Authorization": "Bearer alice"})
    assert missing_model.status_code == 400
    assert "设置" in missing_model.json()["detail"]


@pytest.mark.parametrize("ids", ["", " , ", "alice2,bob", "alice@example.com", "*"])
def test_invitation_required_before_provisioning(authenticated_api, monkeypatch, ids):
    monkeypatch.setattr(settings, "invite_only", True)
    monkeypatch.setattr(settings, "invited_user_ids", ids)
    headers = {"Authorization": "Bearer alice"}
    assert authenticated_api.get("/api/v1/videos").status_code == 401
    for path in ("videos", "settings/ai"):
        assert authenticated_api.get("/api/v1/" + path, headers=headers).status_code == 403
    assert authenticated_api.post("/api/v1/chat", headers=headers, json={"question": "hello"}).status_code == 403
    assert authenticated_api.post("/api/v1/videos", headers=headers, json={
        "url": "https://www.bilibili.com/video/BV1example", "tags": [],
    }).status_code == 403
    assert app.dependency_overrides[get_db]().query(User).count() == 0


def test_removing_invitation_blocks_existing_session(authenticated_api, monkeypatch):
    monkeypatch.setattr(settings, "invite_only", True)
    monkeypatch.setattr(settings, "invited_user_ids", " bob, alice ")
    headers = {"Authorization": "Bearer alice"}
    assert authenticated_api.get("/api/v1/videos", headers=headers).status_code == 200
    monkeypatch.setattr(settings, "invited_user_ids", "bob")
    assert authenticated_api.get("/api/v1/videos", headers=headers).status_code == 403
    monkeypatch.setattr(settings, "auth_mode", "demo")
    assert authenticated_api.get("/api/v1/videos").status_code == 503


def test_read_only_preview_limits_access_to_existing_invited_users(authenticated_api, monkeypatch):
    client = authenticated_api
    alice = {"Authorization": "Bearer alice"}
    bob = {"Authorization": "Bearer bob"}
    created = client.post("/api/v1/videos", headers=alice, json={
        "url": "https://www.bilibili.com/video/BV1example", "tags": [],
    })
    detail = "/api/v1/videos/" + created.json()["id"]
    assert client.get("/api/v1/videos", headers=bob).status_code == 200
    monkeypatch.setattr(settings, "preview_read_only", True)
    assert client.get("/api/v1/videos", headers=alice).status_code == 503
    monkeypatch.setattr(settings, "invite_only", True)
    monkeypatch.setattr(settings, "invited_user_ids", "alice,bob,new")
    db = app.dependency_overrides[get_db]()
    monkeypatch.setattr(db, "commit", lambda: pytest.fail("unexpected commit"))
    assert client.get("/api/v1/videos").status_code == 401
    assert client.get("/api/v1/videos", headers={"Authorization": "Bearer new"}).status_code == 403
    assert client.get("/api/v1/videos/categories", headers=alice).status_code == 200
    assert client.get(detail, headers=alice).status_code == 200
    assert client.get(detail, headers=bob).status_code == 404
    assert client.get("/api/v1/videos", headers=bob).json()["total"] == 0
    for method, path in (
        ("GET", "/api/v1/settings/ai"), ("POST", "/api/v1/videos"), ("POST", "/api/v1/chat"),
        ("POST", detail + "/run"), ("PATCH", detail), ("DELETE", detail),
    ):
        assert client.request(method, path, headers=alice).status_code == 403
    monkeypatch.setattr(settings, "invited_user_ids", "bob")
    assert client.get(detail, headers=alice).status_code == 403


def test_read_only_startup_skips_schema_and_task_mutation(monkeypatch):
    monkeypatch.setattr(settings, "preview_read_only", True)
    monkeypatch.setattr(settings, "auto_create_database_tables", True)
    monkeypatch.setattr(settings, "recover_interrupted_tasks_on_startup", True)
    monkeypatch.setattr("app.main.create_database_tables", lambda: pytest.fail("schema mutation"))
    monkeypatch.setattr("app.main.SessionLocal", lambda: pytest.fail("task recovery"))
    with TestClient(app) as client:
        assert client.get("/api/v1/videos").status_code == 503
