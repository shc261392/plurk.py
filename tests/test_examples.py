"""Run the examples and the code in AGENTS.md
"""
import json
import re
import runpy
import subprocess
import sys
from pathlib import Path

import httpx2
import pytest

from plurk import AsyncClient, Client

ROOT = Path(__file__).parent.parent
EXAMPLES = ROOT / 'examples'
CLI = runpy.run_path(str(EXAMPLES / 'agent_cli.py'))


def cli(capsys, *args):
    code = CLI['main'](list(args))
    captured = capsys.readouterr()
    return code, captured.out, captured.err


@pytest.fixture()
def offline(monkeypatch):
    """Real clients, but every request is answered by the fake Plurk of agent_cli.py"""
    options = {'transport': httpx2.MockTransport(CLI['fake_plurk'])}
    for cls in (Client, AsyncClient):
        monkeypatch.setattr(cls, 'from_env', classmethod(
            lambda cls, env_file=None: cls('key', 'secret', token='t', token_secret='ts', http_options=options)))


def test_cli_runs_as_a_script():
    command = [sys.executable, str(EXAMPLES / 'agent_cli.py'), '--offline', 'timeline', '--limit', '2']
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    assert [p['plurk_id'] for p in json.loads(result.stdout)] == [3, 2]


@pytest.mark.parametrize('args, expected', [
    (['me'], {'nick_name': 'demo'}),
    (['post', 'hi'], {'dry_run': True}),
    (['post', 'hi', '--send'], {'content_raw': 'hi'}),
    (['reply', '1', 'hey', '--send'], {'content_raw': 'hey'}),
])
def test_cli(capsys, args, expected):
    code, out, _ = cli(capsys, '--offline', *args)
    assert code == 0
    assert expected.items() <= json.loads(out).items()


def test_cli_responses(capsys):
    assert json.loads(cli(capsys, '--offline', 'responses', '1')[1])[0]['content_raw'] == 'Hi'


def test_cli_errors(capsys, httpx_mock, monkeypatch, tmp_path):
    for name in ('APP_KEY', 'APP_SECRET', 'TOKEN', 'TOKEN_SECRET'):
        monkeypatch.delenv(name, raising=False)
        monkeypatch.delenv(f'PLURK_{name}', raising=False)
    env_file = ('--env-file', str(tmp_path / '.env'))
    assert cli(capsys, *env_file, 'me')[0] == 2
    monkeypatch.setenv('PLURK_APP_KEY', 'k')
    monkeypatch.setenv('PLURK_APP_SECRET', 's')
    assert cli(capsys, *env_file, 'me')[0] == 2
    monkeypatch.setenv('PLURK_TOKEN', 't')
    monkeypatch.setenv('PLURK_TOKEN_SECRET', 'ts')
    httpx_mock.add_response(status_code=400, json={'error_text': 'nope'})
    assert cli(capsys, *env_file, 'me') == (1, '', 'BadRequestError (HTTP 400): nope\n')


@pytest.mark.parametrize('name', ['quickstart.py', 'bot_basic.py', 'async_get_plurks.py'])
def test_other_examples(offline, capsys, name):
    runpy.run_path(str(EXAMPLES / name), run_name='__main__')
    assert capsys.readouterr().out


def test_subscribe_example(offline, monkeypatch, capsys, plurk_fixture):
    from plurk.apis import Helper
    from plurk.models import NewPlurk
    entry = NewPlurk(**{**plurk_fixture.dict_original(), 'type': 'new_plurk'})
    monkeypatch.setattr(Helper, 'iter_updates', lambda self: iter([entry]))
    runpy.run_path(str(EXAMPLES / 'subscribe_to_updates.py'), run_name='__main__')
    assert f'New plurk detected. plurk_id: {entry.plurk_id}' in capsys.readouterr().out


AGENTS = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')


@pytest.mark.parametrize('code', re.findall(r'```python\n(.*?)```', AGENTS, re.S))
def test_code_in_agents_md(offline, capsys, code):
    exec(compile(code, 'AGENTS.md', 'exec'), {'__name__': '__main__'})  # pylint: disable=exec-used
    assert 'demo' in capsys.readouterr().out


def test_calls_in_agents_md_exist():
    client = Client('key', 'secret')
    for line in AGENTS.splitlines():
        if line.startswith('| '):
            api = None
            for owner, method in re.findall(r'(client(?:\.\w+)?|)\.(\w+)\(', line):
                api = owner or api
                target = getattr(client, api.split('.')[1]) if '.' in api else client
                assert callable(getattr(target, method)), line
