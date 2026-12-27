import json
import logging

import pytest

from plurk import AsyncClient, Client, ServerError
from plurk.models import NewPlurk

CHANNEL = {'channel_name': 'c', 'comet_server': 'https://comet.example.com/comet?channel=c&new_offset=0'}


def jsonp(data):
    return f'CometChannel.scriptCallback({json.dumps(data)});'


@pytest.fixture()
def entries(plurk_fixture):
    plurk = {**plurk_fixture.dict_original(), 'type': 'new_plurk'}
    return [{**plurk, 'plurk_id': 1}, {**plurk, 'plurk_id': 2}]


@pytest.fixture()
def channel(httpx_mock, entries):
    """getUserChannel, then a failure, no data, and data"""
    httpx_mock.add_response(json=CHANNEL)
    httpx_mock.add_response(status_code=502)
    httpx_mock.add_response(text=jsonp({'new_offset': 7}))
    httpx_mock.add_response(text=jsonp({'new_offset': 8, 'data': entries}))


def test_iter_updates(httpx_mock, mocker, channel):
    sleep = mocker.patch('plurk.apis.helper.time.sleep')
    with Client('key', 'secret') as client:
        updates = client.helpers.iter_updates()
        first, second = next(updates), next(updates)
    assert isinstance(first, NewPlurk)
    assert (first.plurk_id, second.plurk_id) == (1, 2)
    sleep.assert_called_once_with(1)
    assert httpx_mock.get_requests()[-1].url.params['new_offset'] == '7'


@pytest.mark.asyncio
async def test_async_iter_updates(mocker, channel):
    sleep = mocker.patch('plurk.async_apis.helper.asyncio.sleep', new_callable=mocker.AsyncMock)
    async with AsyncClient('key', 'secret') as client:
        updates = client.helpers.iter_updates()
        first = await anext(updates)
        await updates.aclose()
    assert first.plurk_id == 1
    sleep.assert_awaited_once_with(1)


def test_retries_back_off_and_give_up(httpx_mock, mocker):
    sleep = mocker.patch('plurk.apis.helper.time.sleep')
    httpx_mock.add_response(json=CHANNEL)
    httpx_mock.add_response(status_code=502, is_reusable=True)
    with Client('key', 'secret') as client, pytest.raises(ServerError):
        next(client.helpers.subscribe_to_user_channel(max_retries=8))
    assert [call.args[0] for call in sleep.call_args_list] == [1, 2, 4, 8, 16, 32, 60, 60]


@pytest.mark.asyncio
async def test_async_gives_up(httpx_mock, mocker):
    mocker.patch('plurk.async_apis.helper.asyncio.sleep', new_callable=mocker.AsyncMock)
    httpx_mock.add_response(json=CHANNEL)
    httpx_mock.add_response(status_code=502, is_reusable=True)
    async with AsyncClient('key', 'secret') as client:
        with pytest.raises(ServerError):
            await anext(client.helpers.subscribe_to_user_channel(max_retries=1))


def test_dropped_data_is_logged(httpx_mock, caplog):
    httpx_mock.add_response(text=jsonp({'new_offset': 1, 'data': [{'type': 'unheard_of'}]}))
    with Client('key', 'secret') as client, caplog.at_level(logging.WARNING):
        client.realtime.get_channel_response(CHANNEL['comet_server'])
    assert 'Channel data dropped' in caplog.text
