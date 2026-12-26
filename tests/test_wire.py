"""What really goes over the wire: bodies, signatures and the OAuth flow.

These tests are the guard for using the official Authlib instead of the fork.
"""
import io
import json

import pytest
from authlib.integrations.base_client import OAuthError

from plurk import AsyncClient, Client, OAuthFlowError, PlurkError

from .plurk_server import APP_KEY, APP_SECRET, VERIFIER, PlurkServer

IMAGE = b'\x89PNG\r\n\x1a\n\x00\xff\xfe'
LOCAL = {'trust_env': False}
TOKEN = {'token': 'access-token', 'token_secret': 'access-secret'}


@pytest.fixture()
def server():
    with PlurkServer() as plurk_server:
        yield plurk_server


def last(server):
    assert server.requests[-1]['signed']
    return server.requests[-1]


def test_json_body_is_sent_and_signed(server):
    with Client(APP_KEY, APP_SECRET, server.url, http_options=LOCAL, **TOKEN) as client:
        client.timeline.mute_plurks([1, 2])
    request = last(server)
    assert json.loads(request['body']) == {'ids': '[1, 2]'}
    assert request['headers']['Content-Type'] == 'application/json'


@pytest.mark.asyncio
async def test_async_json_body_is_sent_and_signed(server):
    async with AsyncClient(APP_KEY, APP_SECRET, server.url, http_options=LOCAL, **TOKEN) as client:
        await client.timeline.mute_plurks([1, 2])
    assert json.loads(last(server)['body']) == {'ids': '[1, 2]'}


def test_form_body_and_query_are_signed(server):
    with Client(APP_KEY, APP_SECRET, server.url, http_options=LOCAL, **TOKEN) as client:
        client.echo({'data': '噗浪 & more=1'})
        assert last(server)['body']
        client.cliques.get_cliques()
        client.http_client.get(f'{server.url}/APP/PlurkSearch/search', params={'query': '噗浪 & more=1'})
    last(server)


def test_binary_upload_is_sent(server, tmp_path):
    path = tmp_path / 'image.png'
    path.write_bytes(IMAGE)
    with Client(APP_KEY, APP_SECRET, server.url, http_options=LOCAL, **TOKEN) as client:
        for image in (path, str(path), io.BytesIO(IMAGE)):
            assert client.timeline.upload_picture(image).full == 'full'
            assert IMAGE in last(server)['body']


@pytest.mark.asyncio
async def test_async_binary_upload_is_sent(server, tmp_path):
    path = tmp_path / 'image.png'
    path.write_bytes(IMAGE)
    async with AsyncClient(APP_KEY, APP_SECRET, server.url, http_options=LOCAL, **TOKEN) as client:
        for image in (path, str(path), io.BytesIO(IMAGE)):
            await client.timeline.upload_picture(image)
            assert IMAGE in last(server)['body']


def test_oauth_flow(server):
    with Client(APP_KEY, APP_SECRET, server.url, http_options=LOCAL) as client:
        request_token = client.get_request_token()
        assert client.get_auth_url(request_token) == f'{server.url}/OAuth/authorize?oauth_token=request-token'
        access_token = client.fetch_access_token(request_token, VERIFIER)
        assert access_token['oauth_token'] == client.token == 'access-token'
        client.timeline.mute_plurks([1])
    assert last(server)['auth']['oauth_token'] == 'access-token'


@pytest.mark.asyncio
async def test_async_oauth_flow(server):
    async with AsyncClient(APP_KEY, APP_SECRET, server.url, http_options=LOCAL) as client:
        request_token = await client.get_request_token()
        await client.fetch_access_token(request_token, VERIFIER)
        await client.timeline.mute_plurks([1])
    assert last(server)['auth']['oauth_token'] == 'access-token'


def test_oauth_errors(server):
    with Client(APP_KEY, 'wrong', server.url, http_options=LOCAL) as client:
        with pytest.raises(OAuthFlowError):
            client.get_request_token()
    with Client(APP_KEY, APP_SECRET, server.url, http_options=LOCAL) as client:
        request_token = client.get_request_token()
        with pytest.raises(PlurkError):
            client.fetch_access_token(request_token, 'wrong')
        # code written for older versions catches authlib's error
        with pytest.raises(OAuthError):
            client.fetch_access_token(request_token, 'wrong')


@pytest.mark.asyncio
async def test_async_oauth_errors(server):
    async with AsyncClient(APP_KEY, 'wrong', server.url, http_options=LOCAL) as client:
        with pytest.raises(OAuthFlowError):
            await client.get_request_token()
        with pytest.raises(OAuthFlowError):
            await client.fetch_access_token({'oauth_token': 'x', 'oauth_token_secret': 'y'}, 'wrong')
