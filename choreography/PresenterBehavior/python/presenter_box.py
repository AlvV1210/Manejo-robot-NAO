# -*- coding: utf-8 -*-
# Python Box para Choregraphe.
# Pegar este codigo en una Python Box dentro de un proyecto .crg.
# Conectar: Start -> Python Box -> Stop


class MyClass(GeneratedClass):

    def __init__(self):
        GeneratedClass.__init__(self)

    def onInput_onStart(self):
        self.tts = ALProxy("ALTextToSpeech")
        self.tts.setLanguage("Spanish")
        self.tts.say("Behavior iniciado")
        self.onStopped()

    def onUnload(self):
        pass
