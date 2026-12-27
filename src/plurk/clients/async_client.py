import warnings
from typing import Any, Dict, TypeVar

from authlib.integrations.base_client import OAuthError

from plurk import async_apis
from plurk.clients.base import BaseClient
from plurk.clients.oauth import PlurkAsyncOAuth1Client
from plurk.exceptions import OAuthFlowError, validate_resp

T = TypeVar('T')


class AsyncClient(BaseClient):
    """Asynchronous client for Plurk API
    """
    http_client_class = PlurkAsyncOAuth1Client

    async def __aenter__(self):
        await self.setup_client()
        return self

    async def __aexit__(self, exc_type, exc_value, exc_traceback):
        await self.aclose()

    async def setup_client(self):
        """(Re)create the HTTP client with the current credentials
        """
        await self.aclose()
        self._http_client = self._create_http_client()

    async def aclose(self):
        """Close the HTTP client. Not needed when the client is used in a `async with` block.
        """
        if self._http_client is not None:
            await self._http_client.aclose()

    async def get_request_token(self) -> Dict[str, Any]:
        """Start the OAuth flow. Pass the result to `get_auth_url` and `fetch_access_token`.
        """
        try:
            return await self.http_client.fetch_request_token(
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

    async def fetch_access_token(self, request_token: Dict, oauth_verifier: str) -> Dict[str, Any]:
        """Fetch access token using request token and oauth verifier

        Args:
            request_token (Dict): The request token obtained during authorization
            oauth_verifier (str): The oauth verifier returned by Plurk after user authorization

        Returns:
            Dict: The access token information
        """
        self.token = request_token['oauth_token']
        self.token_secret = request_token['oauth_token_secret']
        await self.setup_client()
        try:
            access_token = await self.http_client.fetch_access_token(
                url=f'{self.base_url}/OAuth/access_token',
                verifier=oauth_verifier,
            )
        except OAuthError as exc:
            raise OAuthFlowError(exc.error, exc.description) from exc
        self.token = access_token['oauth_token']
        self.token_secret = access_token['oauth_token_secret']
        await self.setup_client()
        return access_token

    async def set_access_token(self, token: str, token_secret: str):
        """Set the access token and token secret for the client

        Args:
            token (str): The access token
            token_secret (str): The access token secret
        """
        self.token = token
        self.token_secret = token_secret
        await self.setup_client()

    async def check_token(self) -> Dict[str, Any]:
        """Return info about the current access token
        """
        endpoint = f'{self.base_url}/APP/checkToken'
        resp = await self.http_client.post(endpoint)
        validate_resp(resp)
        return resp.json()

    async def expire_token(self) -> Dict[str, Any]:
        """Revoke the current access token
        """
        endpoint = f'{self.base_url}/APP/expireToken'
        resp = await self.http_client.post(endpoint)
        validate_resp(resp)
        return resp.json()

    async def check_time(self) -> Dict[str, Any]:
        """Return the server's time
        """
        endpoint = f'{self.base_url}/APP/checkTime'
        resp = await self.http_client.post(endpoint)
        validate_resp(resp)
        return resp.json()

    async def echo(self, data: Dict[str, T]) -> Dict[str, T]:
        endpoint = f'{self.base_url}/APP/echo'
        resp = await self.http_client.post(endpoint, data=data)
        validate_resp(resp)
        return resp.json()

    async def checkToken(self) -> Dict[str, Any]:
        """Deprecated: use `check_token`
        """
        warnings.warn('checkToken is deprecated, use check_token', DeprecationWarning, stacklevel=2)
        return await self.check_token()

    async def expireToken(self) -> Dict[str, Any]:
        """Deprecated: use `expire_token`
        """
        warnings.warn('expireToken is deprecated, use expire_token', DeprecationWarning, stacklevel=2)
        return await self.expire_token()

    async def checkTime(self) -> Dict[str, Any]:
        """Deprecated: use `check_time`
        """
        warnings.warn('checkTime is deprecated, use check_time', DeprecationWarning, stacklevel=2)
        return await self.check_time()

    @property
    def users(self) -> async_apis.Users:
        return async_apis.Users(self)

    @property
    def profile(self) -> async_apis.Profile:
        return async_apis.Profile(self)

    @property
    def realtime(self) -> async_apis.Realtime:
        return async_apis.Realtime(self)

    @property
    def timeline(self) -> async_apis.Timeline:
        return async_apis.Timeline(self)

    @property
    def responses(self) -> async_apis.Responses:
        return async_apis.Responses(self)

    @property
    def friends_fans(self) -> async_apis.FriendsFans:
        return async_apis.FriendsFans(self)

    @property
    def alerts(self) -> async_apis.Alerts:
        return async_apis.Alerts(self)

    @property
    def plurk_search(self) -> async_apis.PlurkSearch:
        return async_apis.PlurkSearch(self)

    @property
    def user_search(self) -> async_apis.UserSearch:
        return async_apis.UserSearch(self)

    @property
    def emoticons(self) -> async_apis.Emoticons:
        return async_apis.Emoticons(self)

    @property
    def blocks(self) -> async_apis.Blocks:
        return async_apis.Blocks(self)

    @property
    def cliques(self) -> async_apis.Cliques:
        return async_apis.Cliques(self)

    @property
    def helpers(self) -> async_apis.Helper:
        return async_apis.Helper(self)
