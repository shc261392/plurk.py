import json
import re
from typing import Optional

from authlib.integrations.base_client import OAuthError
from httpx2 import HTTPStatusError, Response
from pydantic import ValidationError


class PlurkError(Exception):
    """Base class of every error raised by plurk.py

    Network failures (timeout, DNS...) are not wrapped: they are raised as `httpx2.TransportError`.
    """

    def __init__(self, *args, response: Optional[Response] = None):
        super().__init__(*args)
        self.response = response

    @property
    def status_code(self) -> Optional[int]:
        """HTTP status code of the API response, or None if the error has no response
        """
        return self.response.status_code if self.response is not None else None


class AuthenticationError(PlurkError):
    """API response with 401 or 403 status code"""


class BadRequestError(PlurkError):
    """API response with 400 status code"""


class ServerError(PlurkError):
    """API response with 50x status code"""


class RespValidationError(PlurkError):
    """API Response is not in the expected format
    """


class UnknownError(PlurkError):
    """API response with another non-succesfful status code"""


class OAuthFlowError(PlurkError, OAuthError):
    """Obtaining a request token or an access token failed (wrong app key, wrong verifier...)

    It is also an authlib `OAuthError`, which is what older versions let through.
    """

    def __init__(self, error=None, description=None):
        super().__init__(f'{error}: {description}')
        self.error = error
        self.description = description


def describe_validation_error(exc: ValidationError) -> str:
    """List the offending fields, without the values because they can be personal data
    """
    fields = '; '.join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors(include_input=False))
    return f'{exc.title}: {fields}'


def extract_error_message(r: Response):
    """Normally the API returns a dict with 'error_text' key
    for detailed error message. However, under some circumstances
    (ex. the server fails to parse the request body)
    """
    try:
        msg = r.json()['error_text']
    except KeyError:
        # Response is JSON, but error_text key missing
        msg = r.text
    except json.decoder.JSONDecodeError:
        # Response is not JSON. Usually it's HTML body
        msg_match = re.search('<\\s*p[^>]*>(.*?)<\\s*/\\s*p>', r.text)  # look for <p>msg</p>
        if msg_match:
            msg = msg_match.group(0)
        else:
            msg = ''
    except Exception:
        msg = r.text
    return msg


def validate_resp(r: Response):
    try:
        r.raise_for_status()
    except HTTPStatusError as exc:
        if r.status_code in [401, 403]:
            exception_class = AuthenticationError
        elif r.status_code == 400:
            exception_class = BadRequestError
        elif r.status_code >= 500:
            exception_class = ServerError
        else:
            exception_class = UnknownError
        msg = extract_error_message(r) or f'HTTP {r.status_code}'
        raise exception_class(msg, response=r) from exc
    return r
