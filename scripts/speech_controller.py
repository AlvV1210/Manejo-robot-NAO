# -*- coding: utf-8 -*-

from naoqi import ALProxy


class SpeechController(object):

    def __init__(self, ip, port):
        self.tts = ALProxy("ALTextToSpeech", ip, port)

    def set_language(self, language="Spanish"):
        self.tts.setLanguage(language)

    def say(self, text):
        self.tts.say(str(text))
