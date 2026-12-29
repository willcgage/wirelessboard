"""The one loop that reads every receiver, over real sockets."""

import socket

import pytest

import networkdevice
import shure


class Done(Exception):
    pass


def run(monkeypatch, devices, passes):
    """Run the loop for a few passes; `passes` are called one before each."""
    steps = iter(passes)

    def step():
        action = next(steps, None)
        if action is None:
            raise Done
        action()

    monkeypatch.setattr(shure, 'NetworkDevices', devices)
    monkeypatch.setattr(shure, 'watchdog_monitor', step)
    with pytest.raises(Done):
        shure.SocketService()


@pytest.fixture
def link(monkeypatch):
    ours, theirs = socket.socketpair()
    rx = networkdevice.ShureNetworkDevice('10.0.0.51', 'qlxd')

    def connect():
        rx.f = ours
        rx.set_rx_com_status('CONNECTING')

    monkeypatch.setattr(rx, 'socket_connect', connect)
    monkeypatch.setattr(shure, 'DeviceMessageQueue', shure.queue.Queue())
    yield rx, theirs
    ours.close()
    theirs.close()


def test_having_no_receivers_does_not_end_the_loop(monkeypatch):
    # ⛔ On Windows an empty select raises, and nothing restarts the thread.
    run(monkeypatch, [], [lambda: None, lambda: None])


def test_a_message_split_across_two_reads_arrives_whole(monkeypatch, link):
    rx, far = link
    run(monkeypatch, [rx], [
        lambda: far.sendall(b'< REP 1 CHAN_NAME {HH-1 Da'),
        lambda: far.sendall(b've} >\r\n< REP 1 '),
    ])
    assert shure.DeviceMessageQueue.get_nowait() == (rx, '< REP 1 CHAN_NAME {HH-1 Dave} >')
    assert shure.DeviceMessageQueue.empty()
    assert rx.partial == '< REP 1 '


def test_a_receiver_that_hangs_up_is_not_left_connected(monkeypatch, link):
    rx, far = link
    run(monkeypatch, [rx], [far.close])
    assert rx.rx_com_status == 'DISCONNECTED'
