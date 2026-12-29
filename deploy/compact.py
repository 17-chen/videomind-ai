"""Entrypoint for a single, sleeping, invite-only preview container."""
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from uuid import UUID

from cryptography.fernet import Fernet
from sqlalchemy.engine import make_url


def configure(env, public):
    url, anon = public
    origin = env.get("RENDER_EXTERNAL_URL") or env.get("PREVIEW_ORIGIN")
    if not origin and env.get("RAILWAY_PUBLIC_DOMAIN"):
        origin = "https://" + env["RAILWAY_PUBLIC_DOMAIN"]
    if not re.fullmatch(r"https://[a-zA-Z0-9.-]+", origin or ""):
        raise ValueError
    if not anon or not re.fullmatch(r"https://[a-z0-9]+\.supabase\.co", url or ""):
        raise ValueError
    if env.get("SUPABASE_URL") != url or env.get("SUPABASE_ANON_KEY") != anon:
        raise ValueError
    ids = {str(UUID(v.strip())) for v in env["INVITED_USER_IDS"].split(",")}
    if len(ids) != 2 or not env.get("SUPABASE_STORAGE_SERVICE_KEY"):
        raise ValueError
    Fernet(env["USER_API_KEY_ENCRYPTION_KEY"].encode())
    db = make_url(env["DATABASE_URL"])
    if db.drivername != "postgresql+psycopg" or not (db.host or "").endswith(".pooler.supabase.com"):
        raise ValueError
    db = db.set(port=6543).update_query_dict({
        "sslmode": "verify-full", "sslrootcert": "/etc/ssl/certs/ca-certificates.crt", "connect_timeout": "10",
    })
    env.update(
        APP_ENV="production", AUTH_MODE="supabase", INVITE_ONLY="true", INVITED_USER_IDS=",".join(sorted(ids)),
        PREVIEW_READ_ONLY="false", AUTO_CREATE_DATABASE_TABLES="false", RECOVER_INTERRUPTED_TASKS_ON_STARTUP="false",
        DATABASE_URL=db.render_as_string(hide_password=False), DATABASE_TRANSACTION_POOLER="true",
        IN_PROCESS_WORKER="true", BACKEND_CORS_ORIGINS=origin, FILE_STORAGE_BACKEND="supabase",
        VECTOR_STORE_BACKEND="pgvector", EMBEDDING_PROVIDER="local_hash", ASR_PROVIDER="whisper_cpp",
        LOCAL_WHISPER_MODEL="/opt/tiny.bin", MEDIA_RESERVATION_DIR="/tmp/reservations",
        LLM_API_KEY="", OPENAI_API_KEY="", DEEPSEEK_API_KEY="", MAX_UPLOAD_MB="50",
        MAX_USER_STORAGE_MB="350", MAX_USER_UPLOAD_MB="300", MAX_MEDIA_STAGE_MB="128", MIN_MEDIA_FREE_SPACE_MB="128",
    )
    for kind in ("VIDEO", "AUDIO", "NOTE", "TRANSCRIPT"):
        env[kind + "_STORAGE_DIR"] = "/tmp/media/" + kind.lower()
    return dict(
        PATH=env["PATH"], NODE_ENV="production", NEXT_TELEMETRY_DISABLED="1", HOSTNAME="0.0.0.0",
        PORT=env.get("PORT", "10000"), PREVIEW_READ_ONLY="false", PREVIEW_LOGIN_ONLY="true",
        PREVIEW_ORIGIN=origin, INTERNAL_API_BASE_URL="http://127.0.0.1:18004/api/v1",
        NEXT_PUBLIC_SUPABASE_URL=url, NEXT_PUBLIC_SUPABASE_ANON_KEY=anon,
        NODE_OPTIONS="--max-old-space-size=128",
    )


def main():
    os.umask(0o077)
    try:
        ui = configure(os.environ, json.loads(Path("/opt/public-config.json").read_text()))
    except Exception:
        sys.exit("Preview locked: check public build configuration, invitation and private runtime settings.")
    Path("/tmp/reservations").mkdir(mode=0o700, exist_ok=True)
    import uvicorn
    from app.main import app

    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=18004, access_log=False, proxy_headers=False))
    child = subprocess.Popen(["node", "server.js"], cwd="/ui", env=ui)
    try:
        import threading

        def monitor():
            child.wait()
            server.should_exit = True

        threading.Thread(target=monitor, daemon=True).start()
        server.run()
    finally:
        if child.poll() is None:
            child.send_signal(signal.SIGTERM)
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


if __name__ == "__main__":
    main()
