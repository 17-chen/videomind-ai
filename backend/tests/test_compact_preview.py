import runpy
from pathlib import Path
from threading import Event, Thread
from types import SimpleNamespace
from uuid import uuid4

from cryptography.fernet import Fernet
import pytest

from app.core.config import settings
from app.services.video_processing import transcriber
from scripts import video_worker


def test_compact_isolation_and_fail_closed():
    configure = runpy.run_path(str(Path(__file__).parents[2] / "deploy/compact.py"))["configure"]
    public = ["https://test.supabase.co", "synthetic"]
    env = dict(
        PATH="/bin", SUPABASE_URL=public[0], SUPABASE_ANON_KEY=public[1],
        SUPABASE_STORAGE_SERVICE_KEY="private", USER_API_KEY_ENCRYPTION_KEY=Fernet.generate_key().decode(),
        RENDER_EXTERNAL_URL="https://example.onrender.com", INVITED_USER_IDS=f"{uuid4()},{uuid4()}",
        DATABASE_URL="postgresql+psycopg://user:password@demo.pooler.supabase.com/test",
    )
    for key in env:
        with pytest.raises((ValueError, KeyError)):
            configure({k: v for k, v in env.items() if k != key}, public)
    with pytest.raises(ValueError):
        configure(env.copy(), [public[0], "another"])
    ui = configure(env, public)
    assert env["AUTH_MODE"] == "supabase" and env["INVITE_ONLY"] == "true"
    assert "verify-full" in env["DATABASE_URL"] and env["IN_PROCESS_WORKER"] == "true"
    assert "supabase-root.crt" in env["DATABASE_URL"]
    assert ui["PREVIEW_ORIGIN"] == env["RENDER_EXTERNAL_URL"]
    assert ui["PREVIEW_LOGIN_ONLY"] == "true"
    assert not {"DATABASE_URL", "USER_API_KEY_ENCRYPTION_KEY", "SUPABASE_STORAGE_SERVICE_KEY", "INVITED_USER_IDS"} & ui.keys()


def test_worker_sleeps_until_signalled_and_drains(monkeypatch):
    from contextlib import nullcontext

    wake, stop, drained = Event(), Event(), Event()
    tasks = [SimpleNamespace(id="a"), SimpleNamespace(id="b")]
    calls = []

    def claim(db, worker):
        if tasks:
            return tasks.pop()
        drained.set()

    monkeypatch.setattr(video_worker, "SessionLocal", nullcontext)
    monkeypatch.setattr(video_worker, "recover_expired_tasks", lambda db: 0)
    monkeypatch.setattr(video_worker, "claim_next_task", claim)
    monkeypatch.setattr(video_worker, "execute_claimed_task", lambda db, tid, wid: calls.append(tid))
    thread = Thread(target=video_worker.main, args=(wake, stop), daemon=True)
    thread.start()
    try:
        assert not drained.wait(0.1)
        wake.set()
        assert drained.wait(3)
        assert calls == ["b", "a"]
        assert not wake.is_set()
    finally:
        stop.set()
        wake.set()
        thread.join(3)
    assert not thread.is_alive()


def test_cpp_asr_never_forwards_credentials(tmp_path, monkeypatch):
    model = tmp_path / "model"
    model.touch()
    monkeypatch.setattr(settings, "asr_provider", "whisper_cpp")
    monkeypatch.setattr(settings, "local_whisper_model", str(model))
    monkeypatch.setattr(settings, "transcript_storage_dir", str(tmp_path))
    monkeypatch.setattr(transcriber.shutil, "which", lambda name: name)

    def run(args, **kwargs):
        assert "synthetic-key" not in str(args)
        assert set(kwargs["env"]) == {"PATH", "OMP_NUM_THREADS"}
        return SimpleNamespace(stdout=b"local result")

    monkeypatch.setattr(transcriber.subprocess, "run", run)
    assert transcriber.transcribe_audio("test.mp3", "video", "synthetic-key").content == "local result"
