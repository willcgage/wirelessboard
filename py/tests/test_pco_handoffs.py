"""Mic handoffs driven by Live (#122).

The venue's first chain: HH7 is Welcome, then *One Last Thing* when Live
reaches the item of that name.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pco  # noqa: E402
import pco_handoffs as h  # noqa: E402


CHAIN = [{'slot': 7, 'profile': '', 'steps': [
    {'position': 'One Last Thing', 'at_item': 'One Last Thing'}]}]
PEOPLE = [
    {'name': 'Chad Balthrop', 'position': 'Welcome'},
    {'name': 'Sam Lee', 'position': 'One Last Thing'},
]
ORDER = [{'id': '1', 'title': 'Welcome'}, {'id': '2', 'title': 'Message'},
         {'id': '3', 'title': 'One Last Thing'}, {'id': '4', 'title': 'Outro'}]


@pytest.fixture(autouse=True)
def clean():
    h.forget_overlay()
    yield
    h.forget_overlay()


class TestChains:
    def test_unusable_entries_are_dropped(self):
        assert h.clean_chains([{'slot': 'x'}, {'slot': 7, 'steps': [{'position': 'A'}]}, 'junk']) == []

    def test_a_rule_sets_own_chain_replaces_the_shared_one_for_that_slot(self):
        raw = CHAIN + [{'slot': 7, 'profile': 'special', 'steps': [
            {'position': 'Drama 2', 'at_item': 'Drama'}]}]
        assert h.chains_for_profile(raw, 'special')[0]['steps'][0]['position'] == 'Drama 2'
        assert h.chains_for_profile(raw, 'sunday')[0]['steps'][0]['position'] == 'One Last Thing'

    def test_another_rule_sets_chain_is_ignored(self):
        raw = [{'slot': 8, 'profile': 'special', 'steps': [{'position': 'X', 'at_item': 'Y'}]}]
        assert h.chains_for_profile(raw, 'sunday') == []


class TestState:
    def resolved(self):
        return h.resolve_chains(h.clean_chains(CHAIN), PEOPLE)

    def test_before_the_item_nothing_is_handed_off_but_the_next_is_hinted(self):
        [entry] = h.state(self.resolved(), ORDER, '2')
        assert entry['active'] is None
        assert h.next_hint(entry) == 'next: Sam Lee at One Last Thing'

    def test_at_the_item_the_mic_has_changed_hands(self):
        [entry] = h.state(self.resolved(), ORDER, '3')
        assert entry['active']['name'] == 'Sam Lee'
        assert entry['next'] is None

    def test_after_the_item_it_stays_handed_off(self):
        [entry] = h.state(self.resolved(), ORDER, '4')
        assert entry['active']['name'] == 'Sam Lee'

    def test_with_live_not_running_only_the_hint_shows(self):
        [entry] = h.state(self.resolved(), ORDER, None)
        assert entry['active'] is None and entry['next']['name'] == 'Sam Lee'

    def test_a_step_nobody_is_scheduled_for_never_switches(self):
        resolved = h.resolve_chains(h.clean_chains(CHAIN), PEOPLE[:1])
        assert h.state(resolved, ORDER, '4') == []

    def test_item_titles_match_loosely(self):
        order = [{'id': '9', 'title': 'one last thing '}]
        [entry] = h.state(self.resolved(), order, '9')
        assert entry['active']['name'] == 'Sam Lee'


class TestOverlay:
    def test_only_changed_slots_are_reported(self):
        resolved = h.resolve_chains(h.clean_chains(CHAIN), PEOPLE)
        assert h.apply_overlay(h.state(resolved, ORDER, '3')) == [7]
        assert h.apply_overlay(h.state(resolved, ORDER, '4')) == []
        assert h.overlay_for(7)['name'] == 'Sam Lee'

    def test_clearing_reports_the_slot_again(self):
        resolved = h.resolve_chains(h.clean_chains(CHAIN), PEOPLE)
        h.apply_overlay(h.state(resolved, ORDER, '3'))
        assert h.apply_overlay([]) == [7]
        assert h.overlay_for(7) == {}


class TestTheCardShowsIt:
    def test_the_channel_name_follows_the_overlay_and_the_slot_is_untouched(self):
        import channel
        ch = channel.ChannelDevice.__new__(channel.ChannelDevice)
        ch.slot = 7
        ch.chan_name_raw = 'HH-7'
        ch.cfg = {'slot': 7, 'extended_id': 'Welcome', 'extended_name': 'Chad Balthrop'}
        assert ch.get_chan_name() == ('Welcome', 'Chad Balthrop')

        resolved = h.resolve_chains(h.clean_chains(CHAIN), PEOPLE)
        h.apply_overlay(h.state(resolved, ORDER, '3'))
        assert ch.get_chan_name() == ('One Last Thing', 'Sam Lee')
        assert ch.cfg['extended_name'] == 'Chad Balthrop'


class TestTheSyncCarriesChains:
    def test_resolution_fills_chains_and_takes_handed_people_off_unmatched(self, monkeypatch):
        people = PEOPLE + [{'name': 'Alex Kim', 'position': 'Drums'}]
        monkeypatch.setattr(pco, '_select_plan', lambda *a: ('162905', 'P1', None))
        monkeypatch.setattr(pco, '_fetch_plan_people', lambda *a: ({'data': []}, None))
        monkeypatch.setattr(pco, '_flatten_plan_people', lambda *a: people)
        monkeypatch.setattr(pco.config, 'config_tree', {
            'slots': [{'slot': 7, 'type': 'qlxd', 'extended_id': 'Welcome'}]}, raising=False)

        result = pco.resolve_sync({
            'auth': {'token': 't', 'secret': 's'}, 'mapping': {}, 'handoffs': CHAIN})

        assert [u['position'] for u in result['unmatched']] == ['Drums']
        assert result['handoffs'] == h.resolve_chains(h.clean_chains(CHAIN), people)

    def test_record_sync_keeps_the_chains_for_live(self):
        resolved = h.resolve_chains(h.clean_chains(CHAIN), PEOPLE)
        pco.record_sync('P1', '', 'sunday', '162905', resolved)
        try:
            assert pco.last_sync()['handoffs'] == resolved
        finally:
            pco.forget_last_sync()
