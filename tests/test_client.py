"""Creating a client, credentials, and the renamed methods
"""
import pytest

from plurk import AsyncClient, Client

NAMES = ('APP_KEY', 'APP_SECRET', 'TOKEN', 'TOKEN_SECRET')


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for name in NAMES:
        monkeypatch.delenv(name, raising=False)
        monkeypatch.delenv(f'PLURK_{name}', raising=False)


def test_works_without_with_block(httpx_mock):
    httpx_mock.add_response(json=['a'])
    client = Client('key', 'secret', token='t', token_secret='ts')
    assert client.cliques.get_cliques() == ['a']
    client.close()
    assert client.http_client.is_closed


@pytest.mark.asyncio
async def test_async_works_without_with_block(httpx_mock):
    httpx_mock.add_response(json=['a'])
    client = AsyncClient('key', 'secret', token='t', token_secret='ts')
    assert await client.cliques.get_cliques() == ['a']
    await client.aclose()
    assert client.http_client.is_closed


def test_client_can_be_reused_after_with_block(httpx_mock):
    httpx_mock.add_response(json=['a'], is_reusable=True)
    client = Client('key', 'secret')
    for _ in range(2):
        with client:
            assert client.cliques.get_cliques() == ['a']


def test_token_in_constructor_is_used(httpx_mock):
    httpx_mock.add_response(json=[])
    with Client('key', 'secret', token='my-token', token_secret='ts') as client:
        client.cliques.get_cliques()
    assert 'oauth_token="my-token"' in httpx_mock.get_request().headers['Authorization']


def test_set_access_token_still_works(httpx_mock):
    httpx_mock.add_response(json=[])
    with Client('key', 'secret') as client:
        client.set_access_token('my-token', 'ts')
        client.cliques.get_cliques()
    assert 'oauth_token="my-token"' in httpx_mock.get_request().headers['Authorization']


def test_half_a_token_is_rejected():
    with pytest.raises(ValueError, match='together'):
        Client('key', 'secret', token='t')


def test_http_options():
    client = Client('key', 'secret', http_options={'timeout': 42})
    assert client.http_client.timeout.read == 42
    client.close()


@pytest.mark.parametrize('cls', [Client, AsyncClient])
@pytest.mark.parametrize('prefix', ['', 'PLURK_'])
def test_from_env(monkeypatch, cls, prefix):
    for name in NAMES:
        monkeypatch.setenv(prefix + name, name.lower())
    client = cls.from_env()
    assert isinstance(client, cls)
    assert (client.app_key, client.app_secret) == ('app_key', 'app_secret')
    assert (client.token, client.token_secret) == ('token', 'token_secret')


def test_from_env_ignores_unrelated_token(monkeypatch):
    monkeypatch.setenv('PLURK_APP_KEY', 'k')
    monkeypatch.setenv('PLURK_APP_SECRET', 's')
    monkeypatch.setenv('TOKEN', 'of some other program')
    assert Client.from_env().token is None


def test_from_env_file(monkeypatch, tmp_path):
    env_file = tmp_path / '.env'
    env_file.write_text('PLURK_APP_KEY=file-key\nPLURK_APP_SECRET=file-secret\n')
    assert Client.from_env(str(env_file)).app_key == 'file-key'
    monkeypatch.setenv('PLURK_APP_KEY', 'real-key')
    client = Client.from_env(str(env_file), base_url='https://example.com')
    assert (client.app_key, client.base_url) == ('real-key', 'https://example.com')


def test_from_env_missing():
    with pytest.raises(ValueError, match='PLURK_APP_KEY'):
        Client.from_env()


RENAMED = [('checkToken', 'check_token'), ('expireToken', 'expire_token'), ('checkTime', 'check_time')]


@pytest.mark.parametrize('old, new', RENAMED)
def test_renamed_methods(httpx_mock, old, new):
    httpx_mock.add_response(url=f'https://www.plurk.com/APP/{old}', json={'ok': 1}, is_reusable=True)
    with Client('key', 'secret') as client:
        assert getattr(client, new)() == {'ok': 1}
        with pytest.warns(DeprecationWarning, match=new):
            assert getattr(client, old)() == {'ok': 1}


@pytest.mark.asyncio
@pytest.mark.parametrize('old, new', RENAMED)
async def test_async_renamed_methods(httpx_mock, old, new):
    httpx_mock.add_response(url=f'https://www.plurk.com/APP/{old}', json={'ok': 1}, is_reusable=True)
    async with AsyncClient('key', 'secret') as client:
        assert await getattr(client, new)() == {'ok': 1}
        with pytest.warns(DeprecationWarning, match=new):
            assert await getattr(client, old)() == {'ok': 1}
