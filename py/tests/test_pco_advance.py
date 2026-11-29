"""Moving the board onto the next plan once a service is over (2026-11-29).

⛔⛔ The venue board was still on last Sunday's plan the next Sunday morning,
and the next service was a Wednesday youth night on another service type.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pco  # noqa: E402


@pytest.fixture(autouse=True)
def clean():
    pco.forget_plan_watch()
    pco.forget_last_sync()
    pco._ADVANCE_SKIPPED.clear()
    yield
    pco.forget_plan_watch()
    pco.forget_last_sync()
    pco._ADVANCE_SKIPPED.clear()


def plans_by_type(url, headers, params=None, **kwargs):
    if url.endswith('/service_types/162905/plans'):
        return {'data': [
            {'id': '92179142', 'attributes': {'sort_date': '2026-11-29T09:30:00Z', 'title': 'Today'}},
            {'id': '92179143', 'attributes': {'sort_date': '2026-12-06T09:30:00Z', 'title': 'Sunday'}},
        ]}
    if url.endswith('/service_types/1079291/plans'):
        return {'data': [
            {'id': '92100345', 'attributes': {'sort_date': '2026-12-02T18:30:00Z', 'title': 'Youth'}},
        ]}
    raise AssertionError(url)


CFG = {'services': {'service_type_id': '162905', 'follow_service_type_ids': ['162905', '1079291']}}


def test_without_a_list_it_follows_the_one_service_type():
    assert pco.followed_service_types({'services': {'service_type_id': '162905'}}) == ['162905']


def test_the_next_plan_is_the_soonest_across_followed_types(monkeypatch):
    monkeypatch.setattr(pco, '_http_get', plans_by_type)
    target = pco._plan_advance_target(CFG, {}, '92179142')
    assert target['plan_id'] == '92100345'
    assert target['service_type_id'] == '1079291'


def test_a_plan_with_nobody_scheduled_is_passed_over(monkeypatch):
    monkeypatch.setattr(pco, '_http_get', plans_by_type)
    pco.note_advance_skipped('92100345')
    assert pco._plan_advance_target(CFG, {}, '92179142')['plan_id'] == '92179143'


def test_the_finished_plan_names_the_next_one(monkeypatch):
    monkeypatch.setattr(pco, 'get_pco_config', lambda: {
        **CFG, 'auth': {'token': 't', 'secret': 's'}, 'watch_active_plan': True, 'mapping': {}})
    monkeypatch.setattr(pco, 'watch_has_finished', lambda *a, **k: 'the service has ended')
    monkeypatch.setattr(pco, '_http_get', plans_by_type)
    pco.record_sync('92179142', 'x', 'sunday', '162905')

    status = pco.run_plan_watch()

    assert status['advance']['plan_id'] == '92100345'


def test_it_moves_only_when_automatic_sync_is_on(monkeypatch):
    pco._PLAN_WATCH['advance'] = {'plan_id': '92100345'}
    monkeypatch.setattr(pco, 'auto_sync_mapping', lambda: {'auto_sync': False})
    assert pco.advance_decision()['go'] is False
    monkeypatch.setattr(pco, 'auto_sync_mapping', lambda: {'auto_sync': True})
    decision = pco.advance_decision()
    assert decision['go'] is True and decision['plan_id'] == '92100345'


def test_it_tries_each_plan_once(monkeypatch):
    pco._PLAN_WATCH['advance'] = {'plan_id': '92100345'}
    monkeypatch.setattr(pco, 'auto_sync_mapping', lambda: {'auto_sync': True})
    pco.note_auto_sync_attempt(pco.advance_decision()['key'])
    assert pco.advance_decision()['go'] is False
