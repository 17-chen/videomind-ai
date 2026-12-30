"""Check the unauthenticated HTTP contract of a deployed VideoMind preview."""

import argparse
from http.client import HTTPException, HTTPSConnection
import json
import re
from urllib.parse import urlsplit

from scripts.check_deployment import public_origin

OTHER_ORIGIN = 'https://untrusted.invalid'
DEFAULT_API_PREFIX = '/api/v1'


def request(origin, method, path, headers=None, *, read_json=False, timeout=5):
    connection = HTTPSConnection(urlsplit(origin).hostname, timeout=timeout)
    try:
        # Direct requests use verified TLS and never follow redirects.
        connection.request(method, path, headers=headers or {})
        with connection.getresponse() as response:
            body = None
            if read_json and response.status == 200:
                data = response.read(4097)
                if len(data) <= 4096:
                    body = json.loads(data)
            return response.status, response.headers, body
    except (HTTPException, OSError, ValueError):
        return None, {}, None
    finally:
        connection.close()


def parse_api_base(value):
    if any(char.isspace() or ord(char) < 32 or char in '?#' for char in value):
        return None
    try:
        parsed = urlsplit(value)
        origin = public_origin(f'{parsed.scheme}://{parsed.netloc}')
    except ValueError:
        return None
    # Permit plain route segments only, with no normalization by an ingress.
    segments = parsed.path.split('/')[1:]
    if origin is None or not segments or any(
        part in ('.', '..') or not re.fullmatch(r'[A-Za-z0-9_.~-]+', part) for part in segments
    ):
        return None
    return origin, parsed.path


def check_preview(site, api, api_prefix=DEFAULT_API_PREFIX):
    videos_path = f'{api_prefix}/videos'
    page, page_headers, _ = request(site, 'GET', '/auth')
    ready, _, body = request(api, 'GET', f'{api_prefix}/health/ready', read_json=True)
    anonymous, anonymous_headers, _ = request(api, 'GET', videos_path, {'Origin': site})
    preflight_headers = {
        'Origin': site,
        'Access-Control-Request-Method': 'GET',
        'Access-Control-Request-Headers': 'authorization,content-type',
    }
    allowed, allowed_headers, _ = request(api, 'OPTIONS', videos_path, preflight_headers)
    rejected, rejected_headers, _ = request(
        api, 'OPTIONS', videos_path, {**preflight_headers, 'Origin': OTHER_ORIGIN}
    )
    allowed_methods = {value.strip() for value in allowed_headers.get('Access-Control-Allow-Methods', '').split(',')}
    allowed_fields = {
        value.strip().lower() for value in allowed_headers.get('Access-Control-Allow-Headers', '').split(',')
    }
    return {
        'login_page_html': page == 200 and page_headers.get('Content-Type', '').split(';')[0].strip().lower() == 'text/html',
        'api_readiness': ready == 200 and isinstance(body, dict) and body.get('status') == 'ready',
        'anonymous_videos_denied': anonymous == 401,
        'anonymous_response_cors': anonymous_headers.get('Access-Control-Allow-Origin') == site,
        'frontend_preflight_allowed': (
            allowed in (200, 204)
            and allowed_headers.get('Access-Control-Allow-Origin') == site
            and 'GET' in allowed_methods
            and {'authorization', 'content-type'} <= allowed_fields
        ),
        'untrusted_preflight_denied': (
            rejected in (200, 204, 400, 403) and rejected_headers.get('Access-Control-Allow-Origin') is None
        ),
    }


def check_compact(site):
    # Wake once without following redirects. Never send secrets or trigger writes.
    code, headers, _ = request(site, 'GET', '/auth', timeout=90)
    checks = {
        'login_page_html': code == 200 and headers.get('Content-Type', '').split(';')[0].strip().lower() == 'text/html',
    }
    for page in ('dashboard', 'library', 'chat', 'settings'):
        code, headers, _ = request(site, 'GET', '/' + page, timeout=15)
        checks[page + '_requires_login'] = code in (302, 303, 307) and headers.get('Location') == site + '/auth'
    for path, name in (('videos', 'videos'), ('settings/ai', 'settings')):
        code, headers, _ = request(site, 'GET', DEFAULT_API_PREFIX + '/' + path, timeout=15)
        checks['anonymous_' + name + '_denied'] = code == 401
    code, _, _ = request(site, 'GET', DEFAULT_API_PREFIX + '/health/ready', timeout=15)
    checks['internal_health_private'] = code == 404
    return checks


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site-origin', required=True)
    api_arguments = parser.add_mutually_exclusive_group(required=True)
    api_arguments.add_argument('--compact', action='store_true', help='Check the same-origin invite-only container')
    api_arguments.add_argument('--api-origin', help='API HTTPS origin using the default /api/v1 prefix')
    api_arguments.add_argument('--api-base-url', help='Full API HTTPS base URL including its route prefix')
    args = parser.parse_args(argv)
    site = public_origin(args.site_origin)
    api = public_origin(args.api_origin) if args.api_origin is not None else None
    if site is None or (args.api_origin is not None and api is None):
        print(json.dumps({'status': 'invalid_origins'}))
        return 2
    api_prefix = DEFAULT_API_PREFIX
    if args.api_base_url is not None:
        base = parse_api_base(args.api_base_url)
        if base is None:
            print(json.dumps({'status': 'invalid_api_base_url'}))
            return 2
        api, api_prefix = base
    checks = check_compact(site) if args.compact else check_preview(site, api, api_prefix)
    passed = all(checks.values())
    print(json.dumps({'status': 'passed' if passed else 'failed', 'checks': checks}, sort_keys=True))
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
