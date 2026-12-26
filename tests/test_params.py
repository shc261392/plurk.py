"""Request parameters: ids, limited_to, offset and filter
"""
import json
from datetime import datetime, timedelta, timezone

import pytest

from plurk import AsyncClient, Client, Filter
from plurk.models import GetPlurksResp, Plurk
from plurk.utils import format_ids, format_offset

EMPTY_PLURKS = {'plurks': [], 'plurk_users': {}}


@pytest.mark.parametrize('ids, expected', [
    (None, None), (1, '[1]'), ([1, 2], '[1, 2]'), ((1, 2), '[1, 2]'), (iter(['3']), '[3]'), ([], '[]'),
])
def test_format_ids(ids, expected):
    assert format_ids(ids) == expected


@pytest.mark.parametrize('offset, expected', [
    (None, None),
    ('2026-01-01T00:00:00', '2026-01-01T00:00:00'),
    (datetime(2026, 1, 1), '2026-01-01T00:00:00'),
    (datetime(2026, 1, 1, 8, tzinfo=timezone(timedelta(hours=8))), '2026-01-01T00:00:00'),
])
def test_format_offset(offset, expected):
    assert format_offset(offset) == expected


@pytest.mark.parametrize('kwargs, sent', [({}, None), ({'limited_to': 0}, '[0]'), ({'limited_to': [1, 2]}, '[1, 2]')])
def test_limited_to(httpx_mock, plurk_fixture: Plurk, kwargs, sent):
    httpx_mock.add_response(json=plurk_fixture.dict_original(), is_reusable=True)
    with Client('key', 'secret') as client:
        client.timeline.plurk_add('hi', **kwargs)
        client.timeline.plurk_edit(1, 'hi', **kwargs)
    for request in httpx_mock.get_requests():
        assert json.loads(request.content).get('limited_to') == sent


@pytest.mark.asyncio
async def test_async_params(httpx_mock, plurk_fixture: Plurk):
    httpx_mock.add_response(json=plurk_fixture.dict_original(), is_reusable=True)
    async with AsyncClient('key', 'secret') as client:
        await client.timeline.plurk_add('hi')
        await client.timeline.plurk_edit(1, 'hi')
    for request in httpx_mock.get_requests():
        assert 'limited_to' not in json.loads(request.content)


@pytest.mark.parametrize('method', [
    'mute_plurks', 'unmute_plurks', 'favorite_plurks', 'unfavorite_plurks', 'replurk', 'unreplurk', 'mark_as_read',
])
def test_single_id(httpx_mock, method):
    httpx_mock.add_response(json={'success_text': 'ok'})
    with Client('key', 'secret') as client:
        assert getattr(client.timeline, method)(1).is_successful() is True
    assert json.loads(httpx_mock.get_request().content) == {'ids': '[1]'}


def test_filter(httpx_mock):
    assert Filter.RESPONSED is Filter.RESPONDED  # the misspelled name keeps working
    httpx_mock.add_response(json=EMPTY_PLURKS)
    with Client('key', 'secret') as client:
        resp = client.timeline.get_plurks(filter=Filter.RESPONDED, offset=datetime(2026, 1, 1))
    assert isinstance(resp, GetPlurksResp)
    params = httpx_mock.get_request().url.params
    assert (params['filter'], params['offset']) == ('responded', '2026-01-01T00:00:00')
