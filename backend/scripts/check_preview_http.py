"""Check the unauthenticated HTTP contract of a deployed VideoMind preview."""

import argparse
from http.client import HTTPException, HTTPSConnection
import json
from urllib.parse import urlsplit

from scripts.check_deployment import public_origin

OTHER_ORIGIN = 'https://untrusted.invalid'
VIDEOS = '/api/v1/videos'


def request(origin, method, path, headers=None, *, read_json=False):
    connection = HTTPSConnection(urlsplit(origin).hostname, timeout=5)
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


def check_preview(site, api):
    page, page_headers, _ = request(site, 'GET', '/auth')
    ready, _, body = request(api, 'GET', '/api/v1/health/ready', read_json=True)
    anonymous, anonymous_headers, _ = request(api, 'GET', VIDEOS, {'Origin': site})
    preflight_headers = {
        'Origin': site,
        'Access-Control-Request-Method': 'GET',
        'Access-Control-Request-Headers': 'authorization,content-type',
    }
    allowed, allowed_headers, _ = request(api, 'OPTIONS', VIDEOS, preflight_headers)
    rejected, rejected_headers, _ = request(
        api, 'OPTIONS', VIDEOS, {**preflight_headers, 'Origin': OTHER_ORIGIN}
    )
    allowed_methods = {value.strip() for value in allowed_headers.get('Access-Control-Allow-Methods', '').split(',')}
    allowed_fields = {
        value.strip().lower() for value in allowed_headers.get('Access-Control-Allow-Headers', '').split(',')
    }
    return {
        'login_page_html': page == 200 and page_headers.get('Content-Type', '').split(';')[0].lower() == 'text/html',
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
            rejected in (400, 403) and rejected_headers.get('Access-Control-Allow-Origin') is None
        ),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--site-origin', required=True)
    parser.add_argument('--api-origin', required=True)
    args = parser.parse_args(argv)
    site = public_origin(args.site_origin)
    api = public_origin(args.api_origin)
    if site is None or api is None:
        print(json.dumps({'status': 'invalid_origins'}))
        return 2
    checks = check_preview(site, api)
    passed = all(checks.values())
    print(json.dumps({'status': 'passed' if passed else 'failed', 'checks': checks}, sort_keys=True))
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
