"""Reading the live position out of Planning Center (#121).

⛔ Every failure here is reported as a *state*, never raised. A strip that
disappears when the network hiccups is one nobody trusts to mean anything when
it is absent — and the whole point of this strip is that its silence is
information.
"""

import datetime as dt
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pco  # noqa: E402


# The item in `item_time` below starts here. Derived rather than written out,
# because a hand-typed epoch is a silent off-by-an-hour waiting to happen.
STARTED_AT = '2026-10-11T15:00:00Z'
STARTED_EPOCH = dt.datetime.fromisoformat('2026-10-11T15:00:00+00:00').timestamp()


def item_time(item_id='5', title='Worship', started=STARTED_AT, length=900):
    return {
        'data': {
            'id': '1',
            'attributes': {'live_start_at': started, 'length': length},
            'relationships': {'item': {'data': {'type': 'Item', 'id': item_id}}},
        },
        'included': [{'type': 'Item', 'id': item_id,
                      'attributes': {'title': title, 'item_type': 'song'}}],
    }


@pytest.fixture(autouse=True)
def clean():
    pco.forget_last_sync()
    pco.forget_live_ids()
    pco._LAST_HTTP_ERROR = None
    yield
    pco.forget_last_sync()
    pco.forget_live_ids()
    pco._LAST_HTTP_ERROR = None


@pytest.fixture
def live_on(monkeypatch):
    monkeypatch.setattr(pco, 'get_pco_config', lambda: {
        'auth': {'token': 't', 'secret': 's'}, 'services': {}, 'mapping': {},
        'live_strip': True,
    })


class TestItIsOffUnlessAskedFor:
    def test_off_by_default(self, monkeypatch):
        # ⛔ Live is not running for most services here. A strip nobody asked
        # for, spending API calls to say "Live not running", is worse than no
        # strip at all.
        monkeypatch.setattr(pco, 'get_pco_config', lambda: {
            'auth': {'token': 't', 'secret': 's'}, 'services': {}, 'mapping': {}})

        def explode(*_a, **_k):
            raise AssertionError('a disabled strip must cost no API calls')

        monkeypatch.setattr(pco, '_http_get', explode)

        assert pco.live_status() == {'state': 'off'}

    def test_a_disabled_integration_is_simply_off(self, monkeypatch):
        def refuse():
            raise pco.PcoConfigError('PCO integration is disabled (pco.enabled=false)')

        monkeypatch.setattr(pco, 'get_pco_config', refuse)

        assert pco.live_status() == {'state': 'off'}

    def test_a_truthy_string_does_not_turn_it_on(self, monkeypatch):
        monkeypatch.setattr(pco, 'get_pco_config', lambda: {
            'auth': {'token': 't', 'secret': 's'}, 'services': {}, 'mapping': {},
            'live_strip': 'false'})

        assert pco.live_status()['state'] == 'off'


class TestNothingToFollow:
    def test_nothing_synced_is_not_an_error(self, live_on, monkeypatch):
        def explode(*_a, **_k):
            raise AssertionError('nothing to ask about')

        monkeypatch.setattr(pco, '_http_get', explode)

        result = pco.live_status()

        assert result['state'] == 'no_plan'
        assert result['label'] == 'No plan synced'


class TestLiveNotRunning:
    def test_an_empty_edge_means_live_was_never_started(self, live_on, monkeypatch):
        # ⭐ The only honest test available: the API has no "is it running"
        # flag, and the `can_*` fields are permissions.
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: {'data': None})

        result = pco.live_status()

        assert result['state'] == 'not_running'
        assert result['label'] == 'Live not running'

    def test_it_does_not_ask_for_the_next_item_when_nothing_is_running(self, live_on, monkeypatch):
        # ⚠️ Otherwise a plan nobody has started Live on pays for two requests
        # a tick, forever.
        pco.record_sync('77', 'stamp', None, '162905')
        asked = []
        monkeypatch.setattr(pco, '_http_get',
                            lambda url, *a, **k: asked.append(url) or {'data': None})

        pco.live_status()

        assert not any('next_item_time' in u for u in asked)

    def test_an_item_time_with_no_live_start_is_still_not_running(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time(started=None))

        assert pco.live_status()['state'] == 'not_running'


class TestLiveRunning:
    def test_the_current_item_is_reported(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda url, *a, **k: (
            item_time(title='Next thing') if 'next_item_time' in url else item_time()))

        result = pco.live_status()

        assert result['state'] == 'running'
        assert result['current']['title'] == 'Worship'
        assert result['current']['length'] == 900
        assert result['next']['title'] == 'Next thing'

    def test_elapsed_is_measured_from_the_live_start(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time())
        # 15:10Z, ten minutes after the item started.
        monkeypatch.setattr(pco.time, 'time', lambda: STARTED_EPOCH + 600)

        assert pco.live_status()['elapsed'] == 600

    def test_running_over_is_reported_only_once_it_is_true(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time(length=300))
        monkeypatch.setattr(pco.time, 'time', lambda: STARTED_EPOCH + 600)  # ten minutes in

        assert pco.live_status()['over_by'] == 300

    def test_an_item_inside_its_length_is_not_over(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time(length=1800))
        monkeypatch.setattr(pco.time, 'time', lambda: STARTED_EPOCH + 600)

        assert pco.live_status()['over_by'] is None

    def test_it_follows_the_plan_that_was_synced(self, live_on, monkeypatch):
        # ⚠️ Not the next upcoming one. The strip is about what is on screen.
        pco.record_sync('77', 'stamp', None, '162905')
        asked = []
        monkeypatch.setattr(pco, '_http_get',
                            lambda url, *a, **k: asked.append(url) or item_time())

        pco.live_status()

        assert all('/plans/77/' in u for u in asked)


class TestFailuresAreStatesNotExceptions:
    def test_an_unreachable_api_is_an_error_state(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: None)

        result = pco.live_status()

        assert result['state'] == 'error'
        assert result['label'] == 'Cannot reach Planning Center'

    def test_an_error_is_never_reported_as_not_running(self, live_on, monkeypatch):
        # ⛔ The two are different facts, and a board showing the second as the
        # first teaches its operator the strip is decorative.
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: None)

        assert pco.live_status()['label'] != 'Live not running'

    def test_a_failed_next_item_lookup_does_not_lose_the_current_one(self, live_on, monkeypatch):
        # The position is the point; what comes after it is a nicety.
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda url, *a, **k: (
            None if 'next_item_time' in url else item_time()))

        result = pco.live_status()

        assert result['state'] == 'running'
        assert result['current']['title'] == 'Worship'
        assert result['next'] is None

    def test_an_unparseable_start_time_does_not_crash_the_strip(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time(started='half past'))

        result = pco.live_status()

        assert result['state'] == 'running'
        assert result['elapsed'] is None

    def test_it_never_writes(self, live_on, monkeypatch):
        import config
        writes = []
        monkeypatch.setattr(config, 'save_current_config', lambda: writes.append(1))
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time())

        pco.live_status()

        assert writes == []


class TestTheTimerReachesTheStrip:
    def test_the_default_mode_counts_the_item_down(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time(length=900))
        monkeypatch.setattr(pco.time, 'time', lambda: STARTED_EPOCH + 600)

        result = pco.live_status()

        assert result['timer'] == {
            'seconds': 300, 'over': False, 'mode': 'full_item_length', 'known': True}
        assert result['clock'] == '5:00'

    def test_an_overrunning_item_counts_up(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time(length=300))
        monkeypatch.setattr(pco.time, 'time', lambda: STARTED_EPOCH + 600)

        result = pco.live_status()

        assert result['timer']['over'] is True
        assert result['clock'] == '5:00'

    def test_end_service_on_time_asks_for_the_service_end(self, monkeypatch):
        monkeypatch.setattr(pco, 'get_pco_config', lambda: {
            'auth': {'token': 't', 'secret': 's'}, 'services': {}, 'mapping': {},
            'live_strip': True, 'live_timer_mode': 'end_service_on_time'})
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time())
        monkeypatch.setattr(pco, 'plan_end', lambda *a, **k: ('2026-10-11T16:00:00+00:00', False))
        monkeypatch.setattr(pco.time, 'time', lambda: STARTED_EPOCH + 600)

        result = pco.live_status()

        # An hour of service, ten minutes in.
        assert result['timer']['mode'] == 'end_service_on_time'
        assert result['clock'] == '50:00'

    def test_the_other_modes_never_ask_for_the_service_end(self, live_on, monkeypatch):
        # ⚠️ Full item length does not need it, and paying for it every tick
        # would be the same mistake the watcher made before #140 was gated.
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time())

        def explode(*_a, **_k):
            raise AssertionError('full item length must not look up the service end')

        monkeypatch.setattr(pco, 'plan_end', explode)

        assert pco.live_status()['timer']['mode'] == 'full_item_length'

    def test_a_mode_that_cannot_be_computed_says_so(self, monkeypatch):
        # ⛔ End item on time needs the running order and the service start.
        # When either is unavailable -- here the plan has no scheduled times --
        # it must report "cannot tell" rather than quietly showing the item
        # length, which is a different mode wearing this one's label.
        monkeypatch.setattr(pco, 'get_pco_config', lambda: {
            'auth': {'token': 't', 'secret': 's'}, 'services': {}, 'mapping': {},
            'live_strip': True, 'live_timer_mode': 'end_item_on_time'})
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time(length=900))
        monkeypatch.setattr(pco.time, 'time', lambda: STARTED_EPOCH + 600)

        result = pco.live_status()

        assert result['timer']['known'] is False
        assert result['clock'] == '--:--'

    def test_the_mode_is_named_for_the_strip_to_show(self, live_on, monkeypatch):
        pco.record_sync('77', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: item_time())

        assert pco.live_status()['timer_label'] == 'Full item length'


class TestA404IsNotAnError:
    """⛔⛔ Read off the venue board, which was showing this on the wall:

        state:  error
        label:  "Cannot reach Planning Center"
        detail: "Unable to read the live position (Planning Center returned 404)"

    The board could reach Planning Center perfectly well. A 404 on
    `live/current_item_time` means nobody has started Live on that plan, which
    is most plans most of the time — and `pco_live.state` has always had a
    state for exactly that. `live_status` short-circuited to `error` before
    ever consulting it.

    ⚠️ It polls every 15 seconds **per open board**, so this was on screen
    continuously and put 129 WARNING lines in the log in 18 minutes.
    """

    def _answer_404(self, pco_mod, monkeypatch, calls):
        def fake_get(url, headers, params=None, *, probe=False, expected=()):
            calls.append({'url': url, 'expected': expected})
            pco_mod._LAST_HTTP_ERROR = 404
            return None
        monkeypatch.setattr(pco_mod, '_http_get', fake_get)

    def test_a_404_reads_as_live_not_running(self, live_on, monkeypatch):
        pco.record_sync('91062752', 'stamp', None, '162905')
        calls = []
        self._answer_404(pco, monkeypatch, calls)

        out = pco.live_status()

        assert out['state'] == 'not_running', out
        assert out['label'] == 'Live not running'
        # ⛔ The words that were on the wall. They must not come back.
        assert 'Cannot reach' not in out.get('label', '')
        assert 'detail' not in out or '404' not in str(out.get('detail'))

    def test_the_404_is_declared_expected_so_it_does_not_warn(self, live_on, monkeypatch):
        # ⛔ The log storm, not the label. 404 has to be passed as an expected
        # status or `_http_get` warns on every single poll.
        pco.record_sync('91062752', 'stamp', None, '162905')
        calls = []
        self._answer_404(pco, monkeypatch, calls)

        pco.live_status()

        assert calls, 'it asked for the live position'
        assert 404 in calls[0]['expected'], calls[0]

    def test_a_real_failure_is_still_an_error(self, live_on, monkeypatch):
        # ⚠️ The other half. A rejected token or a network that is down must
        # still say so — the strip's value is that its states mean something.
        pco.record_sync('91062752', 'stamp', None, '162905')

        def fake_get(url, headers, params=None, *, probe=False, expected=()):
            pco._LAST_HTTP_ERROR = 401
            return None
        monkeypatch.setattr(pco, '_http_get', fake_get)

        out = pco.live_status()

        assert out['state'] == 'error'
        assert out['label'] == 'Cannot reach Planning Center'

    def test_a_connection_error_is_still_an_error(self, live_on, monkeypatch):
        # `_LAST_HTTP_ERROR` is None for an exception rather than a status, so
        # "not 404" has to cover that too.
        pco.record_sync('91062752', 'stamp', None, '162905')

        def fake_get(url, headers, params=None, *, probe=False, expected=()):
            pco._LAST_HTTP_ERROR = None
            return None
        monkeypatch.setattr(pco, '_http_get', fake_get)

        assert pco.live_status()['state'] == 'error'

    def test_it_does_not_ask_for_the_next_item_when_live_is_not_running(self, live_on, monkeypatch):
        # One request per poll, not two. The second was already guarded; this
        # pins that the 404 path does not undo that.
        pco.record_sync('91062752', 'stamp', None, '162905')
        calls = []
        self._answer_404(pco, monkeypatch, calls)

        pco.live_status()

        assert len(calls) == 1, [c['url'] for c in calls]
        assert 'next_item_time' not in calls[0]['url']


class TestOneAnswerSharedByEveryBoard:
    """⛔⛔ The strip polls every 15 seconds FROM EACH OPEN BOARD, and each poll
    used to make its own Planning Center request.

    Measured at the venue: 7.3 requests a minute with two or three boards open,
    ~10k a day against one account's allowance, for a strip that mostly says
    "not running". The cost scaled with the number of boards, which is the
    wrong thing for it to scale with.
    """

    @pytest.fixture(autouse=True)
    def drop_cache(self):
        pco.forget_live_status()
        yield
        pco.forget_live_status()

    def counting_get(self, monkeypatch, calls):
        def fake_get(url, headers, params=None, *, probe=False, expected=()):
            calls.append(url)
            pco._LAST_HTTP_ERROR = 404
            return None
        monkeypatch.setattr(pco, '_http_get', fake_get)

    def test_a_second_board_inside_the_window_costs_nothing(self, live_on, monkeypatch):
        pco.record_sync('91062752', 'stamp', None, '162905')
        calls = []
        self.counting_get(monkeypatch, calls)

        first = pco.live_status()
        second = pco.live_status()
        third = pco.live_status()

        assert len(calls) == 1, f'three boards asked, {len(calls)} requests were made'
        assert first == second == third

    def test_it_asks_again_once_the_window_passes(self, live_on, monkeypatch):
        pco.record_sync('91062752', 'stamp', None, '162905')
        calls = []
        self.counting_get(monkeypatch, calls)

        pco.live_status()
        # ⚠️ Age the entry rather than patching the clock: `time.time` is read
        # all over this module and moving it would change more than the cache.
        pco._LIVE_CACHE['at'] -= pco._LIVE_TTL_SECONDS + 1
        pco.live_status()

        assert len(calls) == 2

    def test_the_window_is_shorter_than_the_board_poll(self):
        # ⛔ The strip polls every 15s. A window at or above that would show a
        # position more than one tick stale, which is a timer that visibly
        # freezes during a service.
        assert pco._LIVE_TTL_SECONDS < 15

    def test_a_sync_drops_it(self, live_on, monkeypatch):
        # ⛔⛔ A sync makes a DIFFERENT plan active. Serving the old plan's
        # position for another ten seconds says the wrong service is on screen.
        pco.record_sync('91062752', 'stamp', None, '162905')
        calls = []
        self.counting_get(monkeypatch, calls)

        pco.live_status()
        pco.record_sync('91062999', 'stamp', None, '162905')
        pco.live_status()

        assert len(calls) == 2, 'the new plan must be asked about'
        assert '/plans/91062999/' in calls[1]

    def test_turning_the_strip_off_is_not_served_from_the_cache(self, monkeypatch):
        # ⚠️ The switch is checked BEFORE the cache, so an operator who turns
        # the strip off does not keep seeing it for another ten seconds.
        monkeypatch.setattr(pco, 'get_pco_config', lambda: {
            'auth': {'token': 't', 'secret': 's'}, 'services': {}, 'mapping': {},
            'live_strip': True})
        pco.record_sync('91062752', 'stamp', None, '162905')
        monkeypatch.setattr(pco, '_http_get', lambda *a, **k: None)
        pco.live_status()

        monkeypatch.setattr(pco, 'get_pco_config', lambda: {
            'auth': {'token': 't', 'secret': 's'}, 'services': {}, 'mapping': {},
            'live_strip': False})

        assert pco.live_status() == {'state': 'off'}

    def test_a_caller_cannot_poison_the_cache(self, live_on, monkeypatch):
        # The answer is handed out as a copy. A caller that mutates what it got
        # must not change what the next board is told.
        pco.record_sync('91062752', 'stamp', None, '162905')
        self.counting_get(monkeypatch, [])

        first = pco.live_status()
        first['state'] = 'tampered'

        assert pco.live_status()['state'] != 'tampered'


class TestTheDocumentedLivePath:
    """⛔⛔ Verified on the venue's account, 2026-11-29, Live running on the
    Message: `.../live/{live_id}/current_item_time` is a 404, and the Live
    record's own `links.current_item_time` is `.../live/current_item_time`, no
    id. beta.25 had moved the strip onto the 404 path from a reading of the
    docs. The strip now follows the link Planning Center hands back."""

    def _api(self, monkeypatch, asked, live=None):
        live = live if live is not None else {'data': {'type': 'Live', 'id': 'L9'}}

        def fake_get(url, headers, params=None, *, probe=False, expected=()):
            asked.append(url)
            if url.endswith('/live'):
                return live
            if url.endswith('/live/current_item_time'):
                return item_time()
            if url.endswith('/live/next_item_time'):
                return item_time(item_id='6', title='Message')
            pco._LAST_HTTP_ERROR = 404
            return None
        monkeypatch.setattr(pco, '_http_get', fake_get)

    def test_it_reads_the_position_under_the_live_record(self, live_on, monkeypatch):
        pco.record_sync('92179141', 'stamp', None, '162905')
        asked = []
        self._api(monkeypatch, asked)

        out = pco.live_status()

        assert out['state'] == 'running', out
        assert out['current']['title'] == 'Worship'
        assert out['next']['title'] == 'Message'
        base = 'https://api.planningcenteronline.com/services/v2/service_types/162905/plans/92179141'
        assert asked[0] == base + '/live'
        assert asked[1] == base + '/live/current_item_time'

    def test_the_path_with_a_live_id_is_never_asked(self, live_on, monkeypatch):
        # ⛔ The 404 path beta.25 used.
        pco.record_sync('92179141', 'stamp', None, '162905')
        asked = []
        self._api(monkeypatch, asked)

        pco.live_status()

        assert not any('/live/L9/' in u for u in asked), asked

    def test_it_follows_the_link_planning_center_hands_back(self, live_on, monkeypatch):
        pco.record_sync('92179141', 'stamp', None, '162905')
        asked = []
        self._api(monkeypatch, asked, live={'data': {'type': 'Live', 'id': 'L9', 'links': {
            'current_item_time': 'https://example.test/x/live/current_item_time'}}})

        pco.live_status()

        assert 'https://example.test/x/live/current_item_time' in asked, asked

    def test_an_item_with_no_included_title_takes_it_from_the_running_order(self, live_on, monkeypatch):
        # The venue's answer: `include=item` came back with no `included`.
        pco.record_sync('92179141', 'stamp', None, '162905')
        bare = item_time(item_id='77')
        bare['included'] = []
        monkeypatch.setattr(pco, '_http_get', lambda url, headers, params=None, **k: (
            {'data': {'type': 'Live', 'id': 'L9'}} if url.endswith('/live') else
            bare if url.endswith('/current_item_time') else
            {'data': [{'id': '77', 'attributes': {'title': 'Message', 'length': 1800}}]} if url.endswith('/items') else
            None))
        pco.forget_running_order()

        out = pco.live_status()

        assert out['current']['title'] == 'Message', out
        pco.forget_running_order()

    def test_the_live_id_is_looked_up_once_per_plan(self, live_on, monkeypatch):
        pco.record_sync('92179141', 'stamp', None, '162905')
        asked = []
        self._api(monkeypatch, asked)

        pco.live_status()
        pco.forget_live_status()
        pco.live_status()

        assert sum(1 for u in asked if u.endswith('/live')) == 1

    def test_the_path_that_answered_is_logged_once(self, live_on, monkeypatch, caplog):
        import logging
        pco.record_sync('92179141', 'stamp', None, '162905')
        self._api(monkeypatch, [])

        with caplog.at_level(logging.INFO, logger=pco.logger.name):
            pco.live_status()
            pco.forget_live_status()
            pco.live_status()

        lines = [r for r in caplog.records if 'reads its position from' in r.getMessage()]
        assert len(lines) == 1
        assert lines[0].getMessage().endswith('/plans/92179141/live')

    def test_without_a_known_service_type_it_looks_once_then_remembers(self, live_on, monkeypatch):
        pco.record_sync('92179141', 'stamp', None)
        asked = []
        self._api(monkeypatch, asked)
        looked = []
        monkeypatch.setattr(pco, '_get_plan_service_type_id',
                            lambda plan_id, headers: looked.append(plan_id) or 162905)

        pco.live_status()
        pco.forget_live_status()
        pco.live_status()

        assert looked == ['92179141']
        assert '/service_types/162905/plans/92179141/live' in asked[0]

    def test_no_live_record_is_not_running_not_an_error(self, live_on, monkeypatch):
        pco.record_sync('92179141', 'stamp', None, '162905')
        asked = []
        self._api(monkeypatch, asked, live={'data': []})

        out = pco.live_status()

        assert out['state'] == 'not_running'
        assert not any('current_item_time' in u for u in asked)
