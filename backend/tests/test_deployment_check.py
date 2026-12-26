import json
import os
import subprocess
import sys

from cryptography.fernet import Fernet
import pytest

from app.core.config import Settings
from scripts.check_deployment import (
    check_configuration,
    check_worker_configuration,
    load_worker_configuration,
    main,
    public_origin,
    public_supabase_key,
)


@pytest.fixture
def deployment_config():
    config = Settings(
        _env_file=None, app_env='production', auth_mode='supabase',
        supabase_url='https://project.example.com', supabase_anon_key='sb_publishable_synthetic_public_key',
        user_api_key_encryption_key=Fernet.generate_key().decode(), auto_create_database_tables=False,
        database_url='postgresql+psycopg://synthetic:synthetic@db.example.com/app?sslmode=require',
        backend_cors_origins='https://app.example.com',
    )
    frontend = {
        'NEXT_PUBLIC_APP_URL': 'https://app.example.com',
        'NEXT_PUBLIC_VERCEL_URL': 'synthetic-preview.vercel.app',
        'NEXT_PUBLIC_API_BASE_URL': 'https://api.example.com/api/v1',
        'NEXT_PUBLIC_SUPABASE_URL': 'https://project.example.com',
        'NEXT_PUBLIC_SUPABASE_ANON_KEY': 'sb_publishable_synthetic_public_key',
    }
    return config, frontend


def test_passing_configuration_never_claims_service_acceptance_or_outputs_values(deployment_config):
    config, frontend = deployment_config
    result = check_configuration(config, frontend)
    assert result['status'] == 'configuration_passed'
    assert result['ready_for_public_users'] is False
    assert result['network_checks_performed'] is False
    assert result['writes_performed'] is False
    assert 'api_worker_shared_durable_files_and_vectors' in result['manual_acceptance_required']
    assert all(result['checks'].values())
    for value in [config.database_url, config.supabase_anon_key, config.user_api_key_encryption_key, *frontend.values()]:
        assert value not in json.dumps(result)


@pytest.mark.parametrize(('field', 'value', 'failed_check'), [
    ('app_env', 'local', 'production_mode'),
    ('auth_mode', 'demo', 'supabase_auth_mode'),
    ('supabase_anon_key', 'sb_secret_do_not_expose', 'backend_supabase_public_key_shape'),
    ('supabase_anon_key', 'eyJhbGciOiJIUzI1NiJ9.eyJyb2xlIjoic2VydmljZV9yb2xlIn0.synthetic', 'backend_supabase_public_key_shape'),
    ('user_api_key_encryption_key', 'invalid-master-secret', 'encryption_key_format'),
    ('auto_create_database_tables', True, 'explicit_migrations'),
    ('database_url', 'sqlite:///local.db', 'postgresql_psycopg_connection'),
    ('database_url', 'invalid-private-url', 'postgresql_psycopg_connection'),
    ('database_url', 'postgresql+psycopg://test:private@db.example.com/app?sslmode=disable', 'database_tls_required'),
    ('backend_cors_origins', '*', 'cors_exact_https_origins'),
    ('backend_cors_origins', 'https://*.example.com', 'cors_exact_https_origins'),
    ('backend_cors_origins', 'https://other.example.com', 'cors_exact_https_origins'),
    ('backend_cors_origins', 'https://app.example.com/', 'cors_exact_https_origins'),
    ('video_storage_dir', 'relative/videos', 'absolute_storage_paths'),
])
def test_unsafe_backend_configuration_is_blocked(deployment_config, field, value, failed_check):
    config, frontend = deployment_config
    result = check_configuration(config.model_copy(update={field: value}), frontend)
    assert result['status'] == 'blocked'
    assert result['checks'][failed_check] is False
    if isinstance(value, str):
        assert value not in json.dumps(result)


@pytest.mark.parametrize(('field', 'value', 'failed_check'), [
    ('NEXT_PUBLIC_API_BASE_URL', 'http://localhost:8000/api/v1', 'frontend_api_https_and_prefix'),
    ('NEXT_PUBLIC_API_BASE_URL', 'https://private:password@api.example.com/api/v1', 'frontend_api_https_and_prefix'),
    ('NEXT_PUBLIC_SUPABASE_URL', 'https://other.example.com', 'same_supabase_project'),
    ('INTERNAL_API_BASE_URL', 'http://backend:8000/api/v1', 'server_api_matches_browser'),
    ('NEXT_PUBLIC_SUPABASE_ANON_KEY', 'sb_secret_private_key', 'frontend_supabase_public_key_shape'),
    ('NEXT_PUBLIC_OWNER_API_KEY', 'must-not-be-published', 'frontend_public_variables_allowlist'),
])
def test_cross_service_mismatch_or_private_frontend_key_is_blocked(deployment_config, field, value, failed_check):
    config, frontend = deployment_config
    result = check_configuration(config, {**frontend, field: value})
    assert result['status'] == 'blocked'
    assert result['checks'][failed_check] is False
    assert value not in json.dumps(result)


@pytest.mark.parametrize('origin', [
    'http://app.example.com', 'https://localhost', 'https://127.0.0.1', 'https://127.1',
    'https://app.example.com/path', 'https://app.example.com?private=secret',
    'https://name:password@app.example.com', 'https://app.example.com\n',
    'https://*.example.com', 'https://[bad', 'https://app.example.com:bad',
])
def test_public_origin_rejects_local_wildcard_credentials_and_invalid_urls(origin):
    assert public_origin(origin) is None


def test_legacy_anon_shape_is_accepted_but_not_a_signature_verification():
    assert public_supabase_key('eyJhbGciOiJIUzI1NiJ9.eyJyb2xlIjoiYW5vbiJ9.synthetic')
    assert not public_supabase_key('not-a-key')


def test_invalid_settings_cli_never_leaks_pydantic_input_values():
    env = {**os.environ, 'MAX_MEDIA_STAGE_MB': 'private-sentinel-value'}
    result = subprocess.run([sys.executable, '-m', 'scripts.check_deployment'], env=env, capture_output=True, text=True, timeout=15)
    assert result.returncode == 2
    assert json.loads(result.stdout)['reason'] == 'configuration_unreadable_or_invalid'
    assert not result.stderr
    assert 'private-sentinel-value' not in result.stdout


@pytest.mark.parametrize(('field', 'value', 'check'), [
    ('database_url', 'postgresql+psycopg://other.private/app', 'worker_database_dsn_matches'),
    ('user_api_key_encryption_key', 'another-private-key', 'worker_encryption_key_matches'),
    ('video_storage_dir', '/other/media', 'worker_file_configuration_matches'),
    ('chroma_collection', 'other-collection', 'worker_vector_configuration_matches'),
    ('embedding_dimensions', 768, 'worker_embedding_configuration_matches'),
])
def test_worker_drift_reports_only_failed_check(deployment_config, field, value, check):
    api, _ = deployment_config
    result = check_worker_configuration(api, api.model_copy(update={field: value}))
    assert {name for name, passed in result.items() if not passed} == {check}
    assert str(value) not in json.dumps(result)


def test_cloud_object_storage_allows_different_scratch_paths(deployment_config):
    api, _ = deployment_config
    api = api.model_copy(update={'file_storage_backend': 'supabase', 'vector_store_backend': 'pgvector'})
    worker = api.model_copy(update={'video_storage_dir': '/worker/media'})
    assert all(check_worker_configuration(api, worker).values())
    worker.supabase_storage_bucket = 'other-bucket'
    assert not check_worker_configuration(api, worker)['worker_file_configuration_matches']


def test_worker_file_never_inherits_api_environment(tmp_path, monkeypatch):
    monkeypatch.setenv('DATABASE_URL', 'api-database')
    monkeypatch.setenv('USER_API_KEY_ENCRYPTION_KEY', 'api-key')
    monkeypatch.setenv('VECTOR_STORE_BACKEND', 'pgvector')
    env_file = tmp_path / 'worker.env'
    env_file.write_text('DATABASE_URL=worker-database\nUSER_API_KEY_ENCRYPTION_KEY=worker-key\n')
    config = load_worker_configuration(env_file)
    assert config.database_url == 'worker-database'
    assert config.vector_store_backend == 'chroma'
    env_file.write_text('DATABASE_URL=worker-database\n')
    with pytest.raises(ValueError):
        load_worker_configuration(env_file)


def test_cli_blocks_different_worker_database(deployment_config, tmp_path, monkeypatch, capsys):
    api, frontend = deployment_config
    monkeypatch.setattr('app.core.config.settings', api)
    for name, value in frontend.items():
        monkeypatch.setenv(name, value)
    env_file = tmp_path / 'worker.env'
    env_file.write_text(
        'APP_ENV=production\nAUTO_CREATE_DATABASE_TABLES=false\n'
        'DATABASE_URL=other-private-dsn\n'
        f'USER_API_KEY_ENCRYPTION_KEY={api.user_api_key_encryption_key}\n'
    )
    assert main(['--worker-env-file', str(env_file)]) == 2
    output = capsys.readouterr().out
    report = json.loads(output)
    assert report['status'] == 'blocked'
    assert {name for name, passed in report['checks'].items() if not passed} == {'worker_database_dsn_matches'}
    assert 'other-private-dsn' not in output
    assert api.user_api_key_encryption_key not in output


@pytest.mark.parametrize('path', ['relative/registry', '/', '/media/../registry', '//media/registry', '/media/\x00registry'])
def test_deployment_blocks_invalid_reservation_path(deployment_config, path):
    api, frontend = deployment_config
    result = check_configuration(api.model_copy(update={'media_reservation_dir': path}), frontend)
    assert result['status'] == 'blocked'
    assert result['checks']['reservation_path_valid'] is False
    assert path not in json.dumps(result)


@pytest.mark.parametrize(('api_path', 'worker_path', 'matches'), [
    ('', '', True),
    ('/media/registry', '/media/registry/', True),
    ('', '/media/registry', False),
    ('/media/registry', '', False),
    ('/media/registry', '/media/other-registry', False),
])
def test_shared_local_media_requires_one_reservation_registry(deployment_config, api_path, worker_path, matches):
    api, _ = deployment_config
    worker = api.model_copy(update={'media_reservation_dir': worker_path})
    api.media_reservation_dir = api_path
    assert check_worker_configuration(api, worker)['shared_local_reservation_configuration_matches'] is matches


def test_separate_cloud_scratch_allows_distinct_valid_registries(deployment_config):
    api, _ = deployment_config
    api = api.model_copy(update={'file_storage_backend': 'supabase', 'media_reservation_dir': '/api/registry'})
    worker = api.model_copy(update={'media_reservation_dir': '/worker/registry'})
    assert all(check_worker_configuration(api, worker).values())
    worker.media_reservation_dir = 'relative/registry'
    worker.min_media_free_space_mb = 0
    assert {name for name, passed in check_worker_configuration(api, worker).items() if not passed} == {
        'worker_reservation_path_valid',
        'worker_disk_free_space_floor_enabled',
    }


def test_preview_requires_matching_invitation_settings(deployment_config):
    config, frontend = deployment_config
    frontend["PREVIEW_LOGIN_ONLY"] = "true"
    assert check_configuration(config, frontend)["status"] == "blocked"
    config.invite_only = True
    assert check_configuration(config, frontend)["status"] == "blocked"
    config.invited_user_ids = "synthetic-id"
    report = check_configuration(config, frontend)
    assert report["status"] == "configuration_passed"
    assert "synthetic-id" not in json.dumps(report)
    frontend.clear()
    assert not check_configuration(config, frontend)["checks"]["invitation_policy_matches"]
