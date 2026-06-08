# -*- coding: utf-8 -*-

from naoqi import ALProxy

import safety


class LedController(object):

    def __init__(self, ip, port):
        self.leds = ALProxy("ALLeds", ip, port)

    def _fade(self, color, duration=0.5):
        self.leds.fadeRGB("FaceLeds", color, duration)

    def happy(self):
        self._fade(0x00FF00)

    def thinking(self):
        self._fade(0x0000FF)

    def warning(self):
        self._fade(0xFFAA00)

    def excited(self):
        self._fade(0x00FFAA)

    def calm(self):
        self._fade(0x4488FF)

    def ml_topic(self):
        self._fade(0xAA00FF)

    def robotics_topic(self):
        self._fade(0xFF6600)

    def career_topic(self):
        self._fade(0xFFFF00)

    def reset(self):
        self._fade(0xFFFFFF)

    def pulse_sequence(self, colors, pause=0.35):
        for color in colors:
            self._fade(color, duration=0.3)
            safety.wait(pause)

    def emotion_for_category(self, category):
        mapping = {
            "machine_learning": self.ml_topic,
            "robotics": self.robotics_topic,
            "career": self.career_topic,
            "general": self.calm,
        }
        mapping.get(category, self.calm)()
