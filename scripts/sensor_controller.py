# -*- coding: utf-8 -*-

from naoqi import ALProxy

from config.robot_config import LOG_TOUCH_EVENTS, POLL_INTERVAL_SEC
import safety
import touch_input


TOUCH_KEYS = {
    "head_front": "FrontTactilTouched",
    "head_middle": "MiddleTactilTouched",
    "head_rear": "RearTactilTouched",
    "left_hand": "LeftHandTouched",
    "right_hand": "RightHandTouched",
}


class SensorController(object):

    def __init__(self, ip, port, logger=None):
        self.memory = ALProxy("ALMemory", ip, port)
        self.logger = logger

    def _log_touch(self, message):
        if LOG_TOUCH_EVENTS and self.logger:
            self.logger.info(message)

    def _read_sensor(self, memory_key):
        try:
            value = self.memory.getData(memory_key)
            return value == 1.0
        except Exception:
            return False

    def get_touch_zone(self):
        simulated = touch_input.poll_simulated_touch()
        if simulated:
            self._log_touch(
                "Toque simulado ({0})".format(simulated)
            )
            return simulated

        for zone, key in TOUCH_KEYS.items():
            if self._read_sensor(key):
                self._log_touch(
                    "Toque detectado ({0} / {1})".format(zone, key)
                )
                return zone

        return None

    def head_touched(self):
        zone = self.get_touch_zone()
        return zone is not None

    def wait_for_head_touch(self, timeout):
        return safety.bounded_poll(
            timeout,
            POLL_INTERVAL_SEC,
            self.head_touched,
        )
