"""Loopback-only Playwright fixture. Run from the browser runner's private copy."""
import json
import os
import secrets
import sys
import time
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from urllib.parse import urlsplit

import uvicorn
from cryptography.fernet import Fernet
from fastapi import Header, HTTPException
from jose import jwt

FACT = "合成实验的校验编号为 M731"
NOTE = "实验记录采用 M731 编号"


class OfflineModel:
    def __init__(self, *, api_key, base_url):
        if api_key != "synthetic-browser-only" or base_url != "https://api.deepseek.com":
            raise ValueError("Unexpected model configuration")
        self.chat = SimpleNamespace(completions=self)

    def create(self, *, messages, model, **kwargs):
        prompt = messages[-1]["content"]
        if model != "deepseek-flash" or FACT not in prompt:
            raise ValueError("Missing evidence or incorrect model")
        if kwargs.get("response_format"):
            content = json.dumps({"title": "合成实验", "summary": NOTE})
        else:
            if "[1]" not in prompt or NOTE not in prompt:
                raise ValueError("Missing indexed note")
            notes = list(Path("notes").glob("*.md"))
            if len(notes) != 1 or NOTE not in notes[0].read_text():
                raise ValueError("Worker note missing from shared directory")
            content = "校验编号是 M731 [1]"
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])


def worker():
    from app.services import ai_provider
    from app.services.video_processing import pipeline
    from app.services.storage_quota import artifact_directory
    from app.services.video_processing.types import DownloadedVideo
    from scripts import video_worker

    def download(url, video_id):
        root = artifact_directory("video")
        path = root / f"{video_id}.mp4"
        path.write_bytes(b"synthetic media placeholder")
        path.with_suffix(".zh.vtt").write_text(f"WEBVTT\n\n00:00:00.000 --> 00:00:03.000\n{FACT}\n")
        return DownloadedVideo(video_id, url, str(path))

    ai_provider.OpenAI = OfflineModel
    pipeline.download_video = download
    video_worker.main()


def install_auth_fixture(app):
    # Short-lived synthetic sessions. Both Next.js and FastAPI call /user.
    signing_key = secrets.token_bytes(32)
    users = {}

    @app.post("/auth/v1/token")
    async def login(payload: dict):
        email = payload.get("email")
        if email not in ("reader@example.invalid", "other@example.invalid", "outsider@example.invalid") or payload.get("password") != "fixture-only":
            raise HTTPException(400)
        user = {"id": email.split("@")[0], "email": email, "user_metadata": {}, "aud": "authenticated"}
        token = jwt.encode({"sub": user["id"], "exp": int(time.time()) + 600}, signing_key)
        users[token] = user
        return {"user": user, "access_token": token, "refresh_token": secrets.token_hex(),
                "token_type": "bearer", "expires_in": 600}

    @app.get("/auth/v1/user")
    async def identity(authorization: str = Header("")):
        user = users.get(authorization.removeprefix("Bearer "))
        if not user:
            raise HTTPException(401)
        return user


def serve():
    from app.database.session import Base, engine
    from app.main import app
    from app.services import ai_provider

    Base.metadata.create_all(engine)
    ai_provider.OpenAI = OfflineModel
    install_auth_fixture(app)
    process = get_context("spawn").Process(target=worker, daemon=True)
    process.start()
    try:
        uvicorn.run(app, host="127.0.0.1", port=urlsplit(os.environ["SUPABASE_URL"]).port, access_log=False)
    finally:
        process.terminate()
        process.join(5)
        if process.is_alive():
            process.kill()
            process.join()


if __name__ == "__main__":
    if os.environ.get("VIDEOMIND_BROWSER_ISOLATED") != "1":
        sys.exit("Use npm run test:journey")
    origins = json.loads(Path("e2e/origins.json").read_text())
    for origin in origins.values():
        url = urlsplit(origin)
        if not url.port or url.port < 40000 or origin != f"http://127.0.0.1:{url.port}":
            sys.exit("Expected isolated loopback origins")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    with TemporaryDirectory() as root:
        os.chdir(root)
        os.environ.clear()
        os.environ.update(
            DATABASE_URL="sqlite:///journey.db", AUTO_CREATE_DATABASE_TABLES="false",
            RECOVER_INTERRUPTED_TASKS_ON_STARTUP="false", AUTH_MODE="supabase",
            INVITE_ONLY="true", INVITED_USER_IDS="reader,other",
            SUPABASE_URL=origins["apiOrigin"], SUPABASE_ANON_KEY="synthetic-only",
            BACKEND_CORS_ORIGINS=origins["appOrigin"], CHROMA_PERSIST_DIR="chroma",
            USER_API_KEY_ENCRYPTION_KEY=Fernet.generate_key().decode(), MIN_MEDIA_FREE_SPACE_MB="0",
            VIDEO_STORAGE_DIR="video", AUDIO_STORAGE_DIR="audio", TRANSCRIPT_STORAGE_DIR="text",
            NOTE_STORAGE_DIR="notes", NO_PROXY="127.0.0.1", ANONYMIZED_TELEMETRY="false",
        )
        serve()
