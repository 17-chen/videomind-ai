import json

import pytest

from scripts import check_preview_http as probe


SITE = 'https://site.example'
API = 'https://api.example'
CORS = {'Access-Control-Allow-Origin': SITE}
VIDEOS = '/api/v1/videos'


@pytest.fixture
def responses(monkeypatch):
    responses = {
        (SITE, 'GET', '/auth', None): (200, {'Content-Type': 'text/html; charset=utf-8'}, None),
        (API, 'GET', '/api/v1/health/ready', None): (200, {}, {'status': 'ready'}),
        (API, 'GET', VIDEOS, SITE): (401, CORS, None),
        (API, 'OPTIONS', VIDEOS, SITE): (
            200, {**CORS, 'Access-Control-Allow-Methods': 'GET, POST', 'Access-Control-Allow-Headers': 'Authorization, Content-Type'},
            None,
        ),
        (API, 'OPTIONS', VIDEOS, probe.OTHER_ORIGIN): (400, {}, None),
    }

    def request(origin, method, path, headers=None, *, read_json=False):
        if method == 'OPTIONS':
            assert headers['Access-Control-Request-Headers'] == 'authorization,content-type'
            assert headers['Access-Control-Request-Method'] == 'GET'
        assert read_json == path.endswith('/health/ready')
        return responses[(origin, method, path, (headers or {}).get('Origin'))]

    monkeypatch.setattr(probe, 'request', request)
    return responses


def test_preview_passes_and_prints_only_fixed_fields(responses, capsys):
    assert probe.main(['--site-origin', SITE, '--api-origin', API]) == 0
    output = capsys.readouterr().out
    assert all(json.loads(output)['checks'].values())
    assert SITE not in output and API not in output


def test_preview_accepts_valid_mixed_case_html_media_type(responses, capsys):
    responses[(SITE, 'GET', '/auth', None)] = (200, {'Content-Type': 'Text/Html ; charset=UTF-8'}, None)
    assert probe.main(['--site-origin', SITE, '--api-origin', API]) == 0
    assert json.loads(capsys.readouterr().out)['checks']['login_page_html'] is True


@pytest.mark.parametrize('status', [200, 204])
def test_preflight_without_cors_permission_is_denied_even_with_success_status(responses, capsys, status):
    responses[(API, 'OPTIONS', VIDEOS, probe.OTHER_ORIGIN)] = (status, {}, None)
    assert probe.main(['--site-origin', SITE, '--api-origin', API]) == 0
    assert json.loads(capsys.readouterr().out)['checks']['untrusted_preflight_denied'] is True


@pytest.mark.parametrize(('key', 'response', 'check'), [
    ((SITE, 'GET', '/auth', None), (302, {}, None), 'login_page_html'),
    ((API, 'GET', '/api/v1/health/ready', None), (200, {}, {'status': 'ok'}), 'api_readiness'),
    ((API, 'GET', VIDEOS, SITE), (200, CORS, None), 'anonymous_videos_denied'),
    ((API, 'GET', VIDEOS, SITE), (401, {}, None), 'anonymous_response_cors'),
    ((API, 'OPTIONS', VIDEOS, SITE), (200, {'Access-Control-Allow-Origin': '*'}, None),
     'frontend_preflight_allowed'),
    ((API, 'OPTIONS', VIDEOS, probe.OTHER_ORIGIN), (400, {'Access-Control-Allow-Origin': '*'}, None),
     'untrusted_preflight_denied'),
])
def test_preview_fails_with_fixed_diagnostic(responses, capsys, key, response, check):
    responses[key] = response
    assert probe.main(['--site-origin', SITE, '--api-origin', API]) == 1
    assert json.loads(capsys.readouterr().out)['checks'][check] is False


def test_invalid_origin_never_makes_a_request(monkeypatch, capsys):
    def request(*args, **kwargs):
        pytest.fail('invalid input reached the network')

    monkeypatch.setattr(probe, 'request', request)
    assert probe.main(['--site-origin', 'https://user:secret@site.example', '--api-origin', API]) == 2
    assert json.loads(capsys.readouterr().out) == {'status': 'invalid_origins'}


def test_full_api_base_routes_all_checks_through_custom_prefix(responses, capsys):
    prefix = '/gateway/video/v2'
    for key in list(responses):
        origin, method, path, caller = key
        if origin == API:
            responses[(origin, method, path.replace('/api/v1', prefix, 1), caller)] = responses.pop(key)
    assert probe.main(['--site-origin', SITE, '--api-base-url', API + prefix]) == 0
    report = capsys.readouterr().out
    assert all(json.loads(report)['checks'].values())
    assert prefix not in report


@pytest.mark.parametrize('base', [
    'http://api.example/gateway',
    'https://api.example',
    'https://api.example/gateway/',
    'https://api.example/gateway//v2',
    'https://api.example/gateway/../v2',
    'https://api.example/gateway/%2e%2e/v2',
    'https://api.example/gateway/v2?token=private-value',
    'https://api.example/gateway/v2#fragment',
    'https://api.example/gateway/\nv2',
    '\x00https://api.example/gateway/v2',
    'https://user:private-value@api.example/gateway',
])
def test_invalid_api_base_never_makes_a_request(monkeypatch, capsys, base):
    def request(*args, **kwargs):
        pytest.fail('invalid API base reached the network')

    monkeypatch.setattr(probe, 'request', request)
    assert probe.main(['--site-origin', SITE, '--api-base-url', base]) == 2
    assert json.loads(capsys.readouterr().out) == {'status': 'invalid_api_base_url'}


@pytest.mark.parametrize('failure', [None, 'login', 'redirect', 'data', 'ready', 'timeout'])
def test_compact_checks_verified_origin_without_writes(monkeypatch, capsys, failure):
    def request(origin, method, path, *, timeout):
        assert origin == SITE and method == 'GET'
        if path == '/auth':
            assert timeout == 90
            return (None if failure == 'timeout' else 200), {
                'Content-Type': 'application/json' if failure == 'login' else 'text/html',
            }, None
        assert timeout == 15
        if path.endswith('/health/ready'):
            return (200 if failure == 'ready' else 404), {}, None
        if path.startswith('/api/'):
            return (200 if failure == 'data' else 401), {}, None
        return 307, {'Location': (API if failure == 'redirect' else SITE) + '/auth'}, None

    monkeypatch.setattr(probe, 'request', request)
    assert probe.main(['--site-origin', SITE, '--compact']) == int(failure is not None)
    output = capsys.readouterr().out
    assert SITE not in output and API not in output
    assert len(json.loads(output)['checks']) == 8
