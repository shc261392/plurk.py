"""OAuth 1.0a HTTP clients, built on the official Authlib release.
"""
from authlib.integrations.httpx_client import (AsyncOAuth1Client, OAuth1Auth,
                                               OAuth1Client)


class PlurkOAuth1Auth(OAuth1Auth):
    """Sign the request in place, leaving its body alone.

    Authlib's `OAuth1Auth.auth_flow` rebuilds the request after signing it, and the rebuilt request has an
    empty body unless the body is form-encoded. That drops every JSON payload and every file upload.
    plurk.py used to depend on a fork of Authlib because of this. The fix was sent upstream
    (https://github.com/lepture/authlib/pull/779), merged, and rolled back before it was released.

    The signature goes in the `Authorization` header, so there is no need to rebuild the request at all.
    """

    def auth_flow(self, request):
        _, headers, _ = self.prepare(
            request.method, str(request.url), request.headers.copy(), request.content
        )
        request.headers['Authorization'] = headers['Authorization']
        yield request


class PlurkOAuth1Client(OAuth1Client):
    auth_class = PlurkOAuth1Auth


class PlurkAsyncOAuth1Client(AsyncOAuth1Client):
    auth_class = PlurkOAuth1Auth
