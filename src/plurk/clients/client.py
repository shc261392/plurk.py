import warnings
from typing import Any, Dict, TypeVar

from authlib.integrations.base_client import OAuthError

from plurk import apis
from plurk.clients.base import BaseClient
from plurk.clients.oauth import PlurkOAuth1Client
from plurk.exceptions import OAuthFlowError, validate_resp

T = TypeVar('T')


class Client(BaseClient):
    """Synchronous client for Plurk API
    """
    http_client_class = PlurkOAuth1Client

    def __enter__(self):
        self.setup_client()
        return self

    def __exit__(self, exc_type, exc_value, exc_traceback):
        self.close()

    def setup_client(self):
        """(Re)create the HTTP client with the current credentials
        """
        self.close()
        self._http_client = self._create_http_client()

    def close(self):
        """Close the HTTP client. Not needed when the client is used in a `with` block.
        """
        if self._http_client is not None:
            self._http_client.close()

    def get_request_token(self) -> Dict[str, Any]:
        """Start the OAuth flow. Pass the result to `get_auth_url` and `fetch_access_token`.
        """
        try:
            return self.http_client.fetch_request_token(
                url=f'{self.base_url}/OAuth/request_token',
            )
        except OAuthError as exc:
            raise OAuthFlowError(exc.error, exc.description) from exc

    def get_auth_url(self, request_token: Dict) -> str:
        """Return the URL where the user authorizes the app and gets the verifier code
        """
        return self.http_client.create_authorization_url(
            f'{self.base_url}/OAuth/authorize',
            request_token['oauth_token'],
        )

    def fetch_access_token(self, request_token: Dict, oauth_verifier: str) -> Dict[str, Any]:
        """Fetch access token using request token and oauth verifier

        Args:
            request_token (Dict): The request token obtained during authorization
            oauth_verifier (str): The oauth verifier returned by Plurk after user authorization

        Returns:
            Dict: The access token information
        """
        self.token = request_token['oauth_token']
        self.token_secret = request_token['oauth_token_secret']
        self.setup_client()
        try:
            access_token = self.http_client.fetch_access_token(
                url=f'{self.base_url}/OAuth/access_token',
                verifier=oauth_verifier,
            )
        except OAuthError as exc:
            raise OAuthFlowError(exc.error, exc.description) from exc
        self.token = access_token['oauth_token']
        self.token_secret = access_token['oauth_token_secret']
        self.setup_client()
        return access_token

    def set_access_token(self, token: str, token_secret: str):
        """Set the access token and token secret for the client

        Args:
            token (str): The access token
            token_secret (str): The access token secret
        """
        self.token = token
        self.token_secret = token_secret
        self.setup_client()

    def check_token(self) -> Dict[str, Any]:
        """Return info about the current access token
        """
        endpoint = f'{self.base_url}/APP/checkToken'
        resp = self.http_client.post(endpoint)
        validate_resp(resp)
        return resp.json()

    def expire_token(self) -> Dict[str, Any]:
        """Revoke the current access token
        """
        endpoint = f'{self.base_url}/APP/expireToken'
        resp = self.http_client.post(endpoint)
        validate_resp(resp)
        return resp.json()

    def check_time(self) -> Dict[str, Any]:
        """Return the server's time
        """
        endpoint = f'{self.base_url}/APP/checkTime'
        resp = self.http_client.post(endpoint)
        validate_resp(resp)
        return resp.json()

    def echo(self, data: Dict[str, T]) -> Dict[str, T]:
        endpoint = f'{self.base_url}/APP/echo'
        resp = self.http_client.post(endpoint, data=data)
        validate_resp(resp)
        return resp.json()

    def checkToken(self) -> Dict[str, Any]:
        """Deprecated: use `check_token`
        """
        warnings.warn('checkToken is deprecated, use check_token', DeprecationWarning, stacklevel=2)
        return self.check_token()

    def expireToken(self) -> Dict[str, Any]:
        """Deprecated: use `expire_token`
        """
        warnings.warn('expireToken is deprecated, use expire_token', DeprecationWarning, stacklevel=2)
        return self.expire_token()

    def checkTime(self) -> Dict[str, Any]:
        """Deprecated: use `check_time`
        """
        warnings.warn('checkTime is deprecated, use check_time', DeprecationWarning, stacklevel=2)
        return self.check_time()

    @property
    def users(self) -> apis.Users:
        return apis.Users(self)

    @property
    def profile(self) -> apis.Profile:
        return apis.Profile(self)

    @property
    def realtime(self) -> apis.Realtime:
        return apis.Realtime(self)

    @property
    def timeline(self) -> apis.Timeline:
        return apis.Timeline(self)

    @property
    def responses(self) -> apis.Responses:
        return apis.Responses(self)

    @property
    def friends_fans(self) -> apis.FriendsFans:
        return apis.FriendsFans(self)

    @property
    def alerts(self) -> apis.Alerts:
        return apis.Alerts(self)

    @property
    def plurk_search(self) -> apis.PlurkSearch:
        return apis.PlurkSearch(self)

    @property
    def user_search(self) -> apis.UserSearch:
        return apis.UserSearch(self)

    @property
    def emoticons(self) -> apis.Emoticons:
        return apis.Emoticons(self)

    @property
    def blocks(self) -> apis.Blocks:
        return apis.Blocks(self)

    @property
    def cliques(self) -> apis.Cliques:
        return apis.Cliques(self)

    @property
    def helpers(self) -> apis.Helper:
        return apis.Helper(self)
