import time
import select
import queue
import atexit
import sys
import logging

from networkdevice import ShureNetworkDevice
from channel import chart_update_list, data_update_list
# from mic import WirelessMic
# from iem import IEM

NetworkDevices = []
DeviceMessageQueue = queue.Queue()

logger = logging.getLogger('micboard.discovery')


def get_network_device_by_ip(ip):
    return next((x for x in NetworkDevices if x.ip == ip), None)

def get_network_device_by_slot(slot):
    for networkdevice in NetworkDevices:
        for channel in networkdevice.channels:
            if channel.slot == slot:
                return channel

def check_add_network_device(ip, type):
    net = get_network_device_by_ip(ip)
    if net:
        return net

    net = ShureNetworkDevice(ip, type)
    NetworkDevices.append(net)
    return net

def watchdog_monitor():
    for rx in (rx for rx in NetworkDevices if rx.rx_com_status == 'CONNECTED'):
        if (int(time.perf_counter()) - rx.socket_watchdog) > 5:
            logger.debug('Disconnected from receiver', extra={'context': {'ip': rx.ip}})
            rx.socket_disconnect()

    for rx in (rx for rx in NetworkDevices if rx.rx_com_status == 'CONNECTING'):
        if (int(time.perf_counter()) - rx.socket_watchdog) > 2:
            rx.socket_disconnect()


    for rx in (rx for rx in NetworkDevices if rx.rx_com_status == 'DISCONNECTED'):
        if (int(time.perf_counter()) - rx.socket_watchdog) > 20:
            rx.socket_connect()

def WirelessQueryQueue():
    while True:
        for rx in (rx for rx in NetworkDevices if rx.rx_com_status == 'CONNECTED'):
            strings = rx.get_query_strings()
            for string in strings:
                rx.writeQueue.put(string)
        time.sleep(10)

def ProcessRXMessageQueue():
    while True:
        rx, msg = DeviceMessageQueue.get()
        rx.parse_raw_rx(msg)


def SocketService():
    for rx in NetworkDevices:
        rx.socket_connect()

    while True:
        watchdog_monitor()
        readrx = [rx for rx in NetworkDevices if rx.rx_com_status in ['CONNECTING', 'CONNECTED']]
        writerx = [rx for rx in readrx if not rx.writeQueue.empty()]

        # Windows raises on a select over nothing, which ended this thread for good.
        if not readrx:
            time.sleep(.2)
            continue

        read_socks, write_socks, error_socks = select.select(readrx, writerx, readrx, .2)

        for rx in read_socks:
            try:
                data = rx.f.recv(1024).decode('UTF-8')
            except Exception:
                logger.debug('Socket recv failed for %s', rx.ip, exc_info=True)
                rx.socket_disconnect()
                break

            # An empty TCP read is the receiver closing the connection.
            if not data and rx.adapter.transport(rx.type) == 'TCP':
                rx.socket_disconnect()
                break

            lines, rx.partial = rx.adapter.frame(rx.type, rx.partial + data)
            for line in lines:
                DeviceMessageQueue.put((rx, line))

            rx.socket_watchdog = int(time.perf_counter())
            rx.set_rx_com_status('CONNECTED')


        for rx in write_socks:
            if rx.f is None:  # disconnected by the reads above
                continue
            string = rx.writeQueue.get()
            logger.debug('TX write', extra={'context': {'ip': rx.ip, 'payload': string}})
            try:
                rx.adapter.send(rx.f, rx.type, rx.ip, string)
            except Exception:
                logger.warning('TX error', extra={'context': {'ip': rx.ip, 'payload': string}}, exc_info=True)


        for rx in error_socks:
            rx.set_rx_com_status('DISCONNECTED')



# @atexit.register
def on_exit():
    connected = [rx for rx in NetworkDevices if rx.rx_com_status == 'CONNECTED']
    for rx in connected:
        rx.disable_metering()
    time.sleep(50)
    sys.exit(0)

# atexit.register(on_exit)
# signal.signal(signal.SIGTERM, on_exit)
# signal.signal(signal.SIGINT, on_exit)
