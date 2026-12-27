"""Keep the settings and the documents of the repository in line with each other
"""
import re
import tomllib
from pathlib import Path

import pytest
import yaml

import plurk

ROOT = Path(__file__).parent.parent
SUPPORTED = ['3.11', '3.12', '3.13', '3.14', '3.15']
PROJECT = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))['project']
README = (ROOT / 'README.md').read_text(encoding='utf-8')
WORKFLOWS = ROOT / '.github' / 'workflows'


def test_python_versions_agree():
    prefix = 'Programming Language :: Python :: 3.'
    assert [c.split(' :: ')[-1] for c in PROJECT['classifiers'] if c.startswith(prefix)] == SUPPORTED
    assert PROJECT['requires-python'] == f'>={SUPPORTED[0]}'
    requirement = re.search(r'^- Python (.*)$', README, re.M).group(1)
    assert re.findall(r'3\.\d+', requirement) == SUPPORTED


def test_ci_is_one_quick_check():
    assert sorted(path.name for path in WORKFLOWS.iterdir()) == ['ci.yml', 'python-publish.yml']
    text = (WORKFLOWS / 'ci.yml').read_text(encoding='utf-8')
    jobs = yaml.safe_load(text)['jobs']
    for job in jobs.values():
        assert job['timeout-minutes'] <= 2
        assert job['strategy']['matrix']['python-version'] == [SUPPORTED[0], SUPPORTED[-1]]
    assert 'secrets.' not in text


def test_only_a_release_publishes():
    workflow = yaml.safe_load((WORKFLOWS / 'python-publish.yml').read_text(encoding='utf-8'))
    triggers = workflow[True]  # YAML 1.1 reads the key `on` as a boolean
    assert triggers == {'release': {'types': ['published']}, 'workflow_dispatch': None}
    assert workflow['permissions'] == {'contents': 'read'}
    job = workflow['jobs']['deploy']
    assert job['timeout-minutes'] <= 2
    uploads = [step for step in job['steps'] if 'twine upload' in step.get('run', '')]
    assert [step['if'] for step in uploads] == ["github.event_name == 'release'"]
    assert [step for step in job['steps'] if 'secrets.' in str(step)] == uploads


def test_dependabot():
    config = yaml.safe_load((ROOT / '.github' / 'dependabot.yml').read_text(encoding='utf-8'))
    assert config['version'] == 2
    assert {update['package-ecosystem'] for update in config['updates']} == {'pip', 'github-actions'}
    assert all(update['groups'] and update['directory'] == '/' for update in config['updates'])


def test_no_dependency_comes_from_a_fork():
    requirements = PROJECT['dependencies'] + (ROOT / 'requirements.txt').read_text(encoding='utf-8').splitlines()
    assert not [r for r in requirements if 'git+' in r or ' @ ' in r]


def test_every_dependency_has_a_lower_bound():
    assert all('>=' in r for r in PROJECT['dependencies'])


def test_public_names():
    assert all(hasattr(plurk, name) for name in plurk.__all__)
    assert (Path(plurk.__file__).parent / 'py.typed').exists()
    assert f'## {plurk.__version__}' in (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8')


@pytest.mark.parametrize('sync_module', sorted(p.name for p in (ROOT / 'src/plurk/apis').glob('[!_]*.py')))
def test_sync_and_async_apis_match(sync_module):
    def signatures(package):
        source = (ROOT / 'src/plurk' / package / sync_module).read_text(encoding='utf-8')
        found = re.findall(r'def (\w+)\((.*?)\)(?: -> (.*?))?:\n', source, re.S)
        return [(name, args.replace('Async', ''), (ret or '').replace('Async', '')) for name, args, ret in found]
    assert signatures('apis') == signatures('async_apis')
