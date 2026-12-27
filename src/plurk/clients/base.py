import os
from abc import ABC
from typing import Any, Dict, Mapping, Optional

from dotenv import dotenv_values


def read_credentials(env: Mapping[str, Optional[str]]) -> Dict[str, Optional[str]]:
    """Pick Plurk credentials out of environment variables.

    The `PLURK_` prefixed names win. App and token credentials are each taken as a pair, so that a
    stray unprefixed `TOKEN` variable is never combined with something else.
    """
    creds: Dict[str, Optional[str]] = {}
    for key, secret in (('APP_KEY', 'APP_SECRET'), ('TOKEN', 'TOKEN_SECRET')):
        for prefix in ('PLURK_', ''):
            if env.get(prefix + key) and env.get(prefix + secret):
                creds[key.lower()] = env[prefix + key]
                creds[secret.lower()] = env[prefix + secret]
                break
    return creds


class BaseClient(ABC):
    """Base class for clients
    """
    http_client_class: Any = None

    def __init__(
        self,
        app_key: str,
        app_secret: str,
        base_url: str = 'https://www.plurk.com',
        token: Optional[str] = None,
        token_secret: Optional[str] = None,
        http_options: Optional[Dict[str, Any]] = None,
    ):
        """
        Args:
            app_key: the Plurk app key.
            app_secret: the Plurk app secret.
            base_url: the site to send requests to.
            token: the user's access token. Leave out to obtain one with the OAuth flow.
            token_secret: the user's access token secret.
            http_options: extra arguments for the underlying httpx2 client, ex. `{'timeout': 30}`.
        """
        if bool(token) != bool(token_secret):
            raise ValueError('token and token_secret must be provided together')
        self._http_client: Any = None
        self.app_key = app_key
        self.app_secret = app_secret
        self.base_url = base_url
        self.token = token
        self.token_secret = token_secret
        self.http_options = dict(http_options or {})

    @classmethod
    def from_env(cls, env_file: Optional[str] = None, **kwargs):
        """Create a client from environment variables.

        Reads `PLURK_APP_KEY` and `PLURK_APP_SECRET`, plus `PLURK_TOKEN` and `PLURK_TOKEN_SECRET` if
        present. The names without the `PLURK_` prefix work too.

        Args:
            env_file: path of a `.env` file to read as well. Real environment variables win over it.
            kwargs: other arguments of the client, ex. `http_options`.
        """
        env = {**(dotenv_values(env_file) if env_file else {}), **os.environ}
        creds = read_credentials(env)
        if 'app_key' not in creds:
            raise ValueError('PLURK_APP_KEY and PLURK_APP_SECRET must be set')
        return cls(**{**creds, **kwargs})

    @property
    def http_client(self) -> Any:
        """The underlying HTTP client, created on first use
        """
        if self._http_client is None:
            self._http_client = self._create_http_client()
        return self._http_client

    @http_client.setter
    def http_client(self, value: Any):
        self._http_client = value

    def _create_http_client(self):
        return self.http_client_class(  # pylint: disable=not-callable
            self.app_key,
            self.app_secret,
            self.token,
            self.token_secret,
            **self.http_options,
        )
