"""A tiny local Plurk look-alike.

It speaks real HTTP and checks OAuth signatures with its own RFC 5849 implementation, so the tests
see what is really sent instead of trusting the library under test.
"""
import base64
import hashlib
import hmac
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, quote, unquote, urlsplit

APP_KEY, APP_SECRET = 'app-key', 'app-secret'
VERIFIER = '123456'
SECRETS = {None: '', 'request-token': 'request-secret', 'access-token': 'access-secret'}


def _quote(value):
    return quote(value, safe='~')


def signature_is_valid(method, url, headers, body):
    auth = {
        k: unquote(v) for k, v in re.findall(r'(\w+)="([^"]*)"', headers.get('Authorization', ''))
    }
    params = [(k, v) for k, v in auth.items() if k not in ('oauth_signature', 'realm')]
    parts = urlsplit(url)
    params += parse_qsl(parts.query, keep_blank_values=True)
    if headers.get('Content-Type') == 'application/x-www-form-urlencoded':
        params += parse_qsl(body.decode(), keep_blank_values=True)
    normalized = '&'.join(f'{k}={v}' for k, v in sorted((_quote(k), _quote(v)) for k, v in params))
    base = '&'.join([method, _quote(f'{parts.scheme}://{parts.netloc}{parts.path}'), _quote(normalized)])
    key = f"{_quote(APP_SECRET)}&{_quote(SECRETS.get(auth.get('oauth_token'), 'unknown'))}"
    digest = hmac.new(key.encode(), base.encode(), hashlib.sha1).digest()
    return auth.get('oauth_consumer_key') == APP_KEY and hmac.compare_digest(
        base64.b64encode(digest).decode(), auth.get('oauth_signature', '')), auth


class Handler(BaseHTTPRequestHandler):
    def _handle(self):
        body = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        url = f"http://{self.headers['Host']}{self.path}"
        valid, auth = signature_is_valid(self.command, url, self.headers, body)
        path = urlsplit(self.path).path
        self.server.requests.append(
            {'path': path, 'body': body, 'headers': self.headers, 'signed': valid, 'auth': auth})
        if not valid:
            return self._reply(401, '40106:invalid signature')
        if path == '/OAuth/request_token':
            return self._reply(200, 'oauth_token=request-token&oauth_token_secret=request-secret')
        if path == '/OAuth/access_token':
            if auth.get('oauth_verifier') != VERIFIER:
                return self._reply(400, 'bad verifier')
            return self._reply(200, 'oauth_token=access-token&oauth_token_secret=access-secret')
        if path == '/APP/Timeline/uploadPicture':
            return self._reply(200, json.dumps({'full': 'full', 'thumbnail': 'thumbnail'}))
        return self._reply(200, json.dumps({'success_text': 'ok'}))

    do_GET = do_POST = _handle

    def _reply(self, status, text):
        data = text.encode()
        self.send_response(status)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):  # pylint: disable=arguments-differ
        pass


class PlurkServer(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(('127.0.0.1', 0), Handler)
        self.requests = []
        self.url = f'http://127.0.0.1:{self.server_port}'

    def __enter__(self):
        threading.Thread(target=self.serve_forever, kwargs={'poll_interval': 0.01}, daemon=True).start()
        return self

    def __exit__(self, *args):
        self.shutdown()
        self.server_close()
