import time
import logging
from math import ceil
from datetime import timedelta

from device_config import BASE_CONST
import runtime_estimate
from channel import ChannelDevice, data_update_list, chart_update_list


# ⛔⛔ How long a switched-off transmitter keeps its last known state.
#
# Only a real battery level (1-5) moves `timestamp`, so when a pack is switched
# off the clock stops and `tx_state` holds `PREV_GOOD` / `PREV_REPLACE` /
# `PREV_CRITICAL` until this expires. That hold is deliberate -- somebody who
# switches off between segments should not have their name and status vanish
# off the wall -- but it was **thirty minutes**.
#
# Reported from the venue: "the status and other information stays on the board
# even after a mic is switched off. HH-7 for example right now seems stuck."
# It was not stuck. HH-7 and HH-8 had been off for under half an hour while
# every other idle channel had been off for longer, which is why only those two
# were still blue.
#
# ⭐ Two minutes, chosen by the maintainer: long enough to cover a segment
# break, short enough that a board left alone tells the truth about what is on.
BATTERY_TIMEOUT = 2*60
PEAK_TIMEOUT = 10


PEAK_LEVEL = {
    'qlxd': 80,
    'ulxd': 80
}


# https://stackoverflow.com/questions/17027878/algorithm-to-find-the-most-significant-bit
def MSB(audio_level):
    bitpos = 0
    while audio_level != 0:
        bitpos = bitpos + 1
        audio_level = audio_level >> 1
    return bitpos

class WirelessMic(ChannelDevice):
    def __init__(self, rx, cfg):
        super().__init__(rx, cfg)
        self.battery = 255
        self.prev_battery = 255
        self.prev_battery_uhfr_raw = 255
        self.audio_level = 0
        self.rf_level = 0
        self.antenna = 'XX'
        self.tx_offset = 255
        self.peakstamp = time.time() - 60
        self.quality = 255
        self.runtime = ''
        # ⛔ Driven by whether a runtime actually arrives, not by a table of
        # which receiver should have one (#109). Shure sends 65533/4/5 for
        # warning/calculating/unknown, so even a receiver that has the field
        # spends part of its life not answering it.
        self.runtime_estimator = runtime_estimate.RuntimeEstimator()
        self.power_lock = ''

    def set_antenna(self, antenna):
        self.antenna = antenna

    def set_peak_flag(self):
        self.peakstamp = time.time()
        if self not in data_update_list:
            data_update_list.append(self)


    def set_audio_level(self, audio_level):
        audio_level = int(audio_level)
        if self.rx.type in ['qlxd', 'ulxd']:
            audio_level = 2 * audio_level

        if self.rx.type == 'axtd':
            audio_level = audio_level - 20

        # SLX-D reports dBFS as 000-120, where the real value is the reported
        # number minus 120. The board's meter is a 0-100 bar, so the useful
        # conversion is the reported number as a percentage of full scale.
        if self.rx.type in ['slxd', 'slxdplus']:
            audio_level = int(audio_level * (100. / 120))

        if self.rx.type == 'uhfr':
            audio_level = int(ceil(MSB(audio_level) * (100./8)))

        if self.rx.type in ['qlxd', 'ulxd']:
            if audio_level >= PEAK_LEVEL[self.rx.type]:
                self.set_peak_flag()

        self.audio_level = audio_level

    def process_audio_bitmap(self, bitmap):
        bitmap = int(bitmap)
        if bitmap >> 7:
            self.set_peak_flag()

    def set_rf_level(self, rf_level):
        rf_level = float(rf_level)
        if self.rx.type in ['qlxd', 'ulxd']:
            rf_level = 100 * (rf_level / 115)

        if self.rx.type == 'axtd':
            rf_level = 100 * (rf_level / 115)

        if self.rx.type == 'uhfr':
            rf_level = 100 * ((100 - rf_level) / 80)

        # Same encoding as its audio: dBm reported as 000-120, real value is
        # reported minus 120.
        if self.rx.type in ['slxd', 'slxdplus']:
            rf_level = rf_level * (100. / 120)

        self.rf_level = int(rf_level)

    def set_battery(self, level):
        if level == 'U':
            level = 255
        level = int(level)
        self.battery = level
        self.runtime_estimator.record(level)

        if 1 <= level <= 5:
            self.prev_battery = level
            self.timestamp = time.time()

    # https://stackoverflow.com/questions/1784952/how-get-hoursminutes
    def set_runtime(self, runtime):
        runtime = int(runtime)
        if 0 <= runtime <= 65532:
            self.runtime = str(timedelta(minutes=runtime))[:-3]
        else:
            self.runtime = ''

    def set_tx_offset(self, tx_offset):
        if tx_offset != '255':
            if self.rx.type in ['qlxd', 'ulxd']:
                self.tx_offset = int(tx_offset)

            if self.rx.type == 'axtd':
                self.tx_offset = int(tx_offset) - 12

    def set_tx_quality(self, quality):
        self.quality = int(quality)

    def set_power_lock(self, power_lock):
        if power_lock in ['OFF', 'UNKN', 'UNKNOWN', 'NONE']:
            self.power_lock = 'OFF'
        elif power_lock in ['ON', 'ALL', 'POWER']:
            self.power_lock = 'ON'

    def tx_state(self):
        # WCCC Specific State for unassigned microphones
        if self.rx.rx_com_status in ['DISCONNECTED', 'CONNECTING']:
            return 'RX_COM_ERROR'

        if (time.time() - self.peakstamp) < PEAK_TIMEOUT:
            return 'AUDIO_PEAK'
        # uncomment to ignore mic status of unassigned microphones
        # if not self.get_chan_name()[1]:
        #     return 'UNASSIGNED'

        if (time.time() - self.timestamp) < BATTERY_TIMEOUT:
            if 4 <= self.battery <= 5:
                return 'GOOD'
            elif self.battery == 255 and 4 <= self.prev_battery <= 5:
                return 'PREV_GOOD'
            elif self.battery == 3:
                return 'REPLACE'
            elif self.battery == 255 and self.prev_battery == 3:
                return 'PREV_REPLACE'
                # return 'UNASSIGNED'
            elif 0 <= self.battery <= 2:
                return 'CRITICAL'
            elif self.battery == 255 and 0 <= self.prev_battery <= 2:
                return 'PREV_CRITICAL'

        return 'TX_COM_ERROR'

    def ch_json(self):
        name = self.get_chan_name()
        return {
            'id': name[0], 'name': name[1], 'channel': self.channel,
            'antenna':self.antenna, 'audio_level': self.audio_level,
            'rf_level': self.rf_level, 'frequency': self.frequency,
            'battery':self.battery, 'tx_offset': self.tx_offset, 'quality': self.quality,
            'status': self.tx_state(), 'slot': self.slot, 'raw': self.raw,
            'type': self.rx.type, 'name_raw' : self.chan_name_raw,
            'device_id': self.device_id(),
            'power_lock': self.power_lock,
            'handoff_next': self.handoff_hint(),
            # ⚠️ `runtime_source` says where the number came from. An estimate
            # presented as a measurement is worse than no estimate, so the card
            # shows the two differently.
            **runtime_estimate.describe(
                self.runtime, self.runtime_estimator.minutes_remaining()),
        }

    def ch_json_mini(self):
        data = self.ch_json()
        data['timestamp'] = time.time()
        del data['raw']
        return data

    def chart_json(self):
        return {
            'audio_level': self.audio_level,
            'rf_level': self.rf_level,
            'slot': self.slot,
            'type': self.rx.type,
            'timestamp': time.time()
        }

    def parse_sample(self, split):
        # ⛔ SLX-D first: its SAMPLE is `< SAMPLE ch ALL audPeak audRms rfRssi >`,
        # so positions 3/4/5 mean something completely different from ULX-D's
        # antenna/rf/audio. Reading it with the ULX-D branch would put an audio
        # level in the antenna field and RF where audio belongs -- wrong in a way
        # that still renders, which is the worst kind.
        #
        # audPeak is deliberately unused: it would drive the AUDIO_PEAK card
        # colour, and the threshold for "peaking" in dBFS is a judgement nobody
        # has made against real hardware yet. Better no peak flag than a wrong one.
        if self.rx.type in ['slxd', 'slxdplus']:
            self.set_audio_level(split[4])
            self.set_rf_level(split[5])

        elif self.rx.type in ['qlxd', 'ulxd']:
            self.set_antenna(split[3])
            self.set_rf_level(split[4])
            self.set_audio_level(split[5])

        elif self.rx.type == 'uhfr':
            self.set_antenna(split[3])
            self.set_rf_level(split[4])
            self.set_battery(split[6])
            self.set_audio_level(split[7])
            # TO TEST
            self.process_audio_bitmap(split[7])

        elif self.rx.type == 'axtd':
            self.set_antenna(split[7])
            self.set_rf_level(split[9])
            self.set_audio_level(split[6])
            self.set_tx_quality(split[3])
            # TO TEST
            self.process_audio_bitmap(split[4])

    def parse_report(self, split):
        if split[2] == self.CHCONST['battery']:
            self.set_battery(split[3])
        elif split[2] == self.CHCONST['runtime']:
            self.set_runtime(split[3])
        elif split[2] == self.CHCONST['name']:
            self.set_chan_name_raw(' '.join(split[3:]))
        elif split[2] == self.CHCONST['quality']:
            self.set_tx_quality(split[3])
        elif split[2] == self.CHCONST['frequency']:
            self.set_frequency(split[3])
        elif split[2] == self.CHCONST['tx_offset']:
            self.set_tx_offset(split[3])
        elif split[2] == self.CHCONST['power_lock']:
            self.set_power_lock(split[3])
