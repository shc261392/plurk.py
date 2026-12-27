# plurk.py

[![PyPI version](https://badge.fury.io/py/plurk.py.svg)](https://badge.fury.io/py/plurk.py)
[![Python versions](https://img.shields.io/pypi/pyversions/plurk.py.svg)](https://pypi.org/project/plurk.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/shc261392/plurk.py/actions/workflows/ci.yml/badge.svg)](https://github.com/shc261392/plurk.py/actions/workflows/ci.yml)

A modern Python library for the Plurk API 2.0, providing an easy-to-use interface for both synchronous and asynchronous interactions.

## Features

- Effortless Plurk API access with OAuth. ([Code example](https://github.com/shc261392/plurk.py/blob/main/examples/quickstart.py))
- Full support for both synchronous and asynchronous API calls.
- Complete coverage of all API endpoints listed in the official documentation.
- A convenient helper function for subscribing to timeline updates. ([Code example](https://github.com/shc261392/plurk.py/blob/main/examples/subscribe_to_updates.py))

## Requirements

- Python 3.11, 3.12, 3.13, 3.14 or 3.15

plurk.py supports the CPython versions that still get [security fixes from the Python team](https://devguide.python.org/versions/). Support for a version is dropped in the first release after its end of life. On Python 3.8 to 3.10, pip installs plurk.py 0.0.5, the last release for them.

Upgrading from 0.0.5? Read the [migration notes](https://github.com/shc261392/plurk.py/blob/main/CHANGELOG.md).

## Installation

```shell
pip3 install plurk.py
```

## Quickstart

Follow these steps to get started with **plurk.py**.

### 1. Obtain Plurk API Credentials

If you don't have a Plurk app, create one on the [App Sign Up](https://www.plurk.com/PlurkApp/create) page to get your app key and secret.

### 2. Set Up Environment Variables

Create a `.env` file in your project's root directory and add your Plurk app's key and secret ([`.env.example`](https://github.com/shc261392/plurk.py/blob/main/.env.example) is a template):

```dotenv
PLURK_APP_KEY=<your-plurk-app-key>
PLURK_APP_SECRET=<your-plurk-app-secret>
```

Real environment variables work too, and win over the file. The unprefixed names `APP_KEY` and `APP_SECRET` are also accepted.

### 3. Run the Example

The following example demonstrates how to authenticate and access the Plurk API using **plurk.py**:

```python
from plurk import Client

with Client.from_env('.env') as client:
    # Get app user's access token
    request_token = client.get_request_token()
    print('Open this URL and authorize the app: ', client.get_auth_url(request_token))
    client.fetch_access_token(request_token, input('Authorization code: '))
    # Keep client.token and client.token_secret to skip this next time

    # Access Plurk API
    user_data = client.users.me()
    print('Display name: ', user_data.display_name)
    print('Plurks created: ', user_data.plurks_count)
```

Once you have an access token, add it to `.env` as `PLURK_TOKEN` and `PLURK_TOKEN_SECRET`, or pass it to the client:

```python
from plurk import Client, PlurkError

client = Client('app key', 'app secret', token='token', token_secret='token secret')
try:
    client.timeline.plurk_add('Hello from plurk.py')
except PlurkError as exc:
    print(exc.status_code, exc)
finally:
    client.close()
```

For an asynchronous example, check the [async example](https://github.com/shc261392/plurk.py/blob/main/examples/async_get_plurks.py).

## For Agents

[AGENTS.md](https://github.com/shc261392/plurk.py/blob/main/AGENTS.md) is a short guide to the whole API, and [examples/agent_cli.py](https://github.com/shc261392/plurk.py/blob/main/examples/agent_cli.py) runs without an account:

```shell
python examples/agent_cli.py --offline timeline --limit 2
```

## Development

```shell
git clone git@github.com:shc261392/plurk.py.git
cd plurk.py
make install
```

`make install` will create a virtual environment in the `.venv` folder.

The full check is run by hand, and a release is started by hand. CI only does a quick check that is limited to 120 seconds.

```shell
make test    # test suite with coverage
make check   # lint, tests and known vulnerabilities: run it before a release
make build   # build and verify dist/. Publishes nothing
```

To publish: update `__version__` and `CHANGELOG.md`, run `make check build`, merge, and create a [GitHub release](https://github.com/shc261392/plurk.py/releases/new) whose tag is the version, such as `0.1.0`. `python-publish.yml` then uploads it to PyPI with the secret `PYPI_API_TOKEN`.

The workflow also runs locally with [act](https://github.com/nektos/act), which needs Docker:

```shell
act workflow_dispatch -W .github/workflows/python-publish.yml       # builds and verifies, uploads nothing
act release -W .github/workflows/python-publish.yml -s PYPI_API_TOKEN   # uploads to PyPI, asks for the token
```

## Dependencies

**plurk.py** relies on these excellent libraries:

- [Authlib](https://github.com/lepture/authlib) for OAuth. The official release: the fork used before 0.1.0 is gone.
- [httpx2](https://github.com/pydantic/httpx2) for both synchronous and asynchronous HTTP requests.
- [pydantic](https://github.com/pydantic/pydantic) for data models with robust typing and validation.
- [python-dotenv](https://github.com/theskumar/python-dotenv) for reading `.env` files.
