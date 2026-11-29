"""The Live position read from item times when `current_item_time` is empty.

⛔⛔ 2026-11-29 at the venue: Live was running on the Message, the plan's Live
record was found, and `current_item_time` came back empty -- the strip said
"Live not running" for the whole service.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pco  # noqa: E402


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    pco.forget_last_sync()
    pco.forget_live_ids()
    pco._LIVE_CACHE.clear()
    pco.forget_running_order()
    pco.forget_plan_ends()
    pco._LAST_HTTP_ERROR = None
    monkeypatch.setattr(pco, 'get_pco_config', lambda: {
        'auth': {'token': 't', 'secret': 's'}, 'services': {}, 'mapping': {},
        'live_strip': True, 'live_timer_mode': 'count_up',
    })
    pco.record_sync('P1', '', '', service_type_id='162905')
    yield
    pco.forget_last_sync()
    pco.forget_live_ids()


def items_payload():
    def item(i, title, time_ids):
        return {'type': 'Item', 'id': i, 'attributes': {'title': title, 'item_type': 'item', 'length': 600},
                'relationships': {'item_times': {'data': [{'type': 'ItemTime', 'id': t} for t in time_ids]}}}
    return {
        'data': [item('1', 'Worship', ['a1', 'b1']), item('2', 'Message', ['a2', 'b2']),
                 item('3', 'Response', ['a3', 'b3'])],
        'included': [
            # The first service: all ended.
            {'type': 'ItemTime', 'id': 'a1', 'attributes': {'live_start_at': '2026-11-29T14:30:00Z', 'live_end_at': '2026-11-29T14:50:00Z'}},
            {'type': 'ItemTime', 'id': 'a2', 'attributes': {'live_start_at': '2026-11-29T14:50:00Z', 'live_end_at': '2026-11-29T15:20:00Z'}},
            {'type': 'ItemTime', 'id': 'a3', 'attributes': {'live_start_at': '2026-11-29T15:20:00Z', 'live_end_at': '2026-11-29T15:25:00Z'}},
            # The second: on the Message now.
            {'type': 'ItemTime', 'id': 'b1', 'attributes': {'live_start_at': '2026-11-29T16:30:00Z', 'live_end_at': '2026-11-29T16:50:00Z'}},
            {'type': 'ItemTime', 'id': 'b2', 'attributes': {'live_start_at': '2026-11-29T16:50:00Z', 'live_end_at': None}},
            {'type': 'ItemTime', 'id': 'b3', 'attributes': {'live_start_at': None, 'live_end_at': None}},
        ],
    }


def fake_get(asked, *, inside=True):
    def get(url, headers, params=None, **kwargs):
        asked.append(url)
        if url.endswith('/live'):
            return {'data': {'id': 'P1', 'type': 'Live'}}
        if url.endswith('/current_item_time'):
            return {'data': None}
        if url.endswith('/plan_times'):
            start = '2026-11-29T16:30:00Z' if inside else '2020-01-01T10:00:00Z'
            return {'data': [{'id': 't', 'attributes': {'starts_at': start, 'ends_at': start}}]}
        if url.endswith('/items'):
            return items_payload()
        raise AssertionError(url)
    return get


def test_it_reads_the_running_item_from_the_item_times(monkeypatch):
    asked = []
    monkeypatch.setattr(pco, '_http_get', fake_get(asked))
    monkeypatch.setattr(pco.time, 'time', lambda: 1795970000.0)  # 2026-11-29T16:33Z
    answer = pco.live_status()
    assert answer['state'] == 'running', answer
    assert answer['current']['title'] == 'Message'
    assert answer['next']['title'] == 'Response'


def test_outside_the_service_window_it_costs_nothing_extra(monkeypatch):
    asked = []
    monkeypatch.setattr(pco, '_http_get', fake_get(asked, inside=False))
    answer = pco.live_status()
    assert answer['state'] == 'not_running'
    assert not any(u.endswith('/items') for u in asked), asked


def test_an_earlier_time_ended_in_live_does_not_finish_the_plan(monkeypatch):
    pco.forget_plan_ends()
    monkeypatch.setattr(pco, '_http_get', lambda url, headers, params=None, **k: {'data': [
        {'id': '1', 'attributes': {'ends_at': '2026-11-29T15:45:00Z', 'live_ends_at': '2026-11-29T15:30:00Z'}},
        {'id': '2', 'attributes': {'ends_at': '2026-11-29T17:45:00Z', 'live_ends_at': None}},
    ]})
    assert pco.plan_end('PX', {}) == ('2026-11-29T17:45:00+00:00', False)
    pco.forget_plan_ends()


def test_live_reaching_the_item_hands_the_mic_off(monkeypatch):
    import pco_handoffs
    chains = pco_handoffs.resolve_chains(pco_handoffs.clean_chains([
        {'slot': 7, 'steps': [{'position': 'Closer', 'at_item': 'Response'}]}]),
        [{'name': 'Sam Lee', 'position': 'Closer'}])
    pco.record_sync('P1', '', '', service_type_id='162905', handoffs=chains)
    pco.forget_running_order()
    asked = []
    get = fake_get(asked)

    def with_item_three(url, headers, params=None, **kwargs):
        if url.endswith('/current_item_time'):
            return {'data': {'id': 'b3', 'attributes': {'live_start_at': '2026-11-29T17:00:00Z'},
                             'relationships': {'item': {'data': {'type': 'Item', 'id': '3'}}}}}
        if url.endswith('/next_item_time'):
            return {'data': None}
        return get(url, headers, params, **kwargs)
    monkeypatch.setattr(pco, '_http_get', with_item_three)
    try:
        answer = pco.live_status()
        assert answer['current']['title'] == 'Response', answer
        assert answer['handoffs'][0]['active']['name'] == 'Sam Lee'
        assert pco_handoffs.overlay_for(7)['name'] == 'Sam Lee'
    finally:
        pco_handoffs.forget_overlay()
