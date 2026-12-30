from backend.api.local_origin_guard import trusted_origin


def test_allowed_desktop_origins():
    assert trusted_origin('http://<scrubbed-url-domain>')
    assert trusted_origin('http://<scrubbed-url-domain>')
    assert trusted_origin('https://<scrubbed-url-domain>')
    assert trusted_origin('tauri://localhost')


def test_reject_external_and_deceptive_origins():
    for origin in ('https://<scrubbed-url-domain>', 'http://<scrubbed-url-domain>', 'null', 'file://', 'http://<scrubbed-url-domain>', 'https://<scrubbed-url-domain>', '<scrubbed-url-domain>', 'http://<scrubbed-url-domain>/path'):
        assert not trusted_origin(origin), origin


def test_guard_blocks_cross_site_requests():
    import asyncio
    from starlette.requests import Request
    from starlette.responses import Response
    from backend.api.local_origin_guard import LocalOriginGuard

    async def run(headers):
        async def endpoint(request):
            return Response('ok')
        async def app(scope, receive, send):
            await endpoint(Request(scope, receive)).__call__(scope, receive, send)
        middleware = LocalOriginGuard(app)
        scope = {'type': 'http', 'method': 'GET', 'path': '/', 'raw_path': b'/', 'query_string': b'', 'headers': [(k.lower().encode(), v.encode()) for k, v in headers.items()], 'scheme': 'http', 'server': ('127.0.0.1', 8000), 'client': ('127.0.0.1', 1234), 'http_version': '1.1', 'root_path': ''}
        async def receive():
            return {'type': 'http.request', 'body': b'', 'more_body': False}
        messages = []
        async def send(message):
            messages.append(message)
        await middleware(scope, receive, send)
        return next(m['status'] for m in messages if m['type'] == 'http.response.start')

    assert asyncio.run(run({'origin': 'https://<scrubbed-url-domain>'})) == 403
    assert asyncio.run(run({'sec-fetch-site': 'cross-site'})) == 403
