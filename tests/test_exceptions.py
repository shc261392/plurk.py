import httpx2
import pytest

import plurk
from plurk import Client, PlurkError
from plurk.models import ActionResp, UserChannel
from plurk.utils import parse_resp_as


@pytest.mark.parametrize('status, name', [
    (400, 'BadRequestError'), (401, 'AuthenticationError'), (403, 'AuthenticationError'),
    (404, 'UnknownError'), (500, 'ServerError'), (503, 'ServerError'),
])
def test_http_errors(httpx_mock, status, name):
    httpx_mock.add_response(status_code=status, json={'error_text': 'reason'})
    with Client('key', 'secret') as client, pytest.raises(PlurkError, match='^reason$') as exc_info:
        client.blocks.get()
    exc = exc_info.value
    assert type(exc) is getattr(plurk, name)
    assert (exc.status_code, exc.response.json()) == (status, {'error_text': 'reason'})
    assert isinstance(exc.__cause__, httpx2.HTTPStatusError)


def test_error_without_message(httpx_mock):
    httpx_mock.add_response(status_code=502, text='')
    with Client('key', 'secret') as client, pytest.raises(plurk.ServerError, match='HTTP 502'):
        client.blocks.get()


def test_validation_error_names_the_field_but_not_the_value():
    with pytest.raises(plurk.RespValidationError, match='UserChannel: comet_server: Field required') as exc_info:
        UserChannel(channel_name='private')
    assert 'private' not in str(exc_info.value)
    assert exc_info.value.status_code is None


def test_list_validation_error(httpx_mock):
    httpx_mock.add_response(json=[{'type': 'unheard_of'}])
    with Client('key', 'secret') as client, pytest.raises(PlurkError):
        client.alerts.get_active()
    with pytest.raises(plurk.RespValidationError):
        parse_resp_as(int, 'x')


def test_models_tolerate_numbers_for_strings():
    assert ActionResp(success_text=1).success_text == '1'
