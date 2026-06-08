# -*- coding: utf-8 -*-

from __future__ import print_function

import logging
import random
import time

from config.robot_config import (
    INTERACTIVE_TIMEOUT_SEC,
    LOG_TOUCH_EVENTS,
    POLL_INTERVAL_SEC,
    PRESENTER_SECTION_PAUSE,
    QA_MAX_QUESTIONS,
    QA_TIMEOUT_SEC,
    TOUCH_LOG_INTERVAL_SEC,
)
from led_controller import LedController
from motion_controller import MotionController
from sensor_controller import SensorController
from speech_controller import SpeechController
import ml_classifier
import safety
import touch_input


ZONE_RESPONSES = {
    "head_front": [
        "Hola. Me alegra saludarte de frente.",
        "Buenos dias. Estoy listo para la practica de Machine Learning.",
    ],
    "head_middle": [
        "Detecto un toque en la parte media de mi cabeza.",
        "Interesante. Eso activa mi modo curioso.",
    ],
    "head_rear": [
        "Toque detectado. Estoy atento.",
        "Sigamos explorando sensores.",
    ],
    "left_hand": [
        "Mi mano izquierda registra tu contacto.",
        "Saludo izquierdo recibido. Activando gesto.",
    ],
    "right_hand": [
        "Mi mano derecha registra tu contacto.",
        "Saludo derecho recibido. Activando gesto.",
    ],
}


class PresenterBehavior(object):

    def __init__(self, ip, port, logger=None):
        self.ip = ip
        self.port = port
        self.logger = logger or logging.getLogger("nao_presenter")
        self.speech = SpeechController(ip, port)
        self.motion = MotionController(ip, port)
        self.leds = LedController(ip, port)
        self.sensors = SensorController(ip, port, logger=self.logger)

    def _prepare(self):
        self.speech.set_language("Spanish")
        self.motion.set_safe_speed()

    def _pause(self):
        safety.wait(PRESENTER_SECTION_PAUSE)

    def _touch_wait_hint(self):
        if touch_input.is_simulate_touch_active():
            return touch_input.simulation_hint()
        return (
            "Toca frente, medio, trasera de la cabeza o las manos del robot."
        )

    def _log_waiting_touch(self, remaining_sec):
        message = "Esperando interaccion... ({0}s restantes)".format(
            remaining_sec
        )
        self.logger.info(message)
        print(message)

    def _run_touch_loop(self, on_touch):
        hint = self._touch_wait_hint()
        self.logger.info(hint)
        print(hint)

        start = time.time()
        last_log = start

        while time.time() - start < INTERACTIVE_TIMEOUT_SEC:
            zone = self.sensors.get_touch_zone()
            if zone:
                on_touch(zone)
                safety.wait(1.0)
            else:
                now = time.time()
                if LOG_TOUCH_EVENTS and now - last_log >= TOUCH_LOG_INTERVAL_SEC:
                    remaining = int(INTERACTIVE_TIMEOUT_SEC - (now - start))
                    if remaining > 0:
                        self._log_waiting_touch(remaining)
                    last_log = now
                safety.wait(POLL_INTERVAL_SEC)

    def _respond_ml_classification(self, question, result):
        category = result["category"]
        confidence = result["confidence"]
        scores = result["scores"]
        topic = ml_classifier.category_label(category)

        self.logger.info(
            "Clasificacion: {0} conf={1} scores=[{2}]".format(
                category,
                confidence,
                ml_classifier.format_scores(scores),
            )
        )
        print(
            "[ML] categoria={0} confianza={1}".format(category, confidence)
        )
        print("[ML] scores: {0}".format(ml_classifier.format_scores(scores)))

        self.leds.emotion_for_category(category)
        self.motion.think_pose()
        self.speech.say(
            "Tu pregunta fue: {0}".format(question)
        )
        self._pause()
        self.speech.say(
            "La clasifique en el tema: {0}, con confianza de {1}.".format(
                topic,
                confidence,
            )
        )
        self._pause()
        response = ml_classifier.pick_response(category)
        self.speech.say(response)
        self._pause()

        if confidence >= 0.5:
            self.motion.nod()
        else:
            self.motion.shrug()

        self.leds.reset()

    def run_presenter(self):
        """Presentacion academica."""
        self.logger.info("Iniciando modo Presentador")
        self._prepare()
        self.motion.wake_up()

        self.leds.excited()
        self.speech.say(
            "Hola. Soy Nao, el asistente robotico "
            "para el laboratorio de hoy."
        )
        self.motion.scan_audience()
        self._pause()

        self.leds.thinking()
        self.speech.say(
            "Este proyecto integra clasificacion de texto, sensores "
            "tactiles y control seguro de movimiento."
        )
        self.motion.think_pose()
        self._pause()

        self.leds.happy()
        self.speech.say(
            "Estos son los modos que puedes probar a continuacion."
        )
        self._pause()

        self.leds.excited()
        self.speech.say(
            "Modo dos, interactivo: toca distintas zonas tactiles "
            "y reacciono con gestos diferentes."
        )
        self.motion.wave()
        self._pause()

        self.leds.ml_topic()
        self.speech.say(
            "Modo tres, coreografia: una secuencia de movimientos "
            "sincronizados con voz y luces."
        )
        self.motion.look_left()
        self._pause()

        self.leds.thinking()
        self.speech.say(
            "Modo cuatro, preguntas: escribes una pregunta y yo la "
            "clasifico por tema."
        )
        self.motion.think_pose()
        self._pause()

        self.leds.calm()
        self.speech.say(
            "Modo cinco, diagnostico: verifica voz, movimiento, "
            "luces y sensores del robot."
        )
        self.motion.nod()
        self._pause()

        self.leds.happy()
        self.speech.say(
            "Elige un modo en el menu para comenzar. Gracias."
        )
        self.motion.bow()
        self.leds.reset()
        self.motion.reset_head()
        self.motion.reset_arms()

    def run_interactive(self):
        """Interaccion multi-zona con maquina de estados y gestos distintos."""
        self.logger.info("Iniciando modo Interactivo ampliado")
        self._prepare()
        self.motion.wake_up()
        self.leds.happy()

        self.speech.say(
            "Modo interactivo avanzado. Explora mis sensores tactiles."
        )
        self.motion.scan_audience()

        touch_counts = {}
        engagement_state = {"level": 0}

        def on_touch(zone):
            touch_counts[zone] = touch_counts.get(zone, 0) + 1
            total = sum(touch_counts.values())

            self.logger.info(
                "Interaccion zona={0} total={1}".format(zone, total)
            )
            print("Zona: {0} | Toques totales: {1}".format(zone, total))

            phrase = random.choice(ZONE_RESPONSES[zone])
            self.leds.excited()
            self.speech.say(phrase)
            self.motion.greet_by_zone(zone)

            if total % 3 == 0:
                engagement_state["level"] += 1
                self.leds.pulse_sequence(
                    [0x00FF00, 0x0000FF, 0xFFAA00],
                    pause=0.25,
                )
                self.speech.say(
                    "Nivel de interaccion {0}. Excelente participacion.".format(
                        engagement_state["level"]
                    )
                )
                self.motion.celebrate()
            else:
                self.leds.happy()

        self._run_touch_loop(on_touch)

        unique_zones = len(touch_counts)
        self.speech.say(
            "Sesion finalizada. Exploraste {0} zonas distintas.".format(
                unique_zones
            )
        )
        self.motion.bow()
        self.leds.reset()

    def run_mini_choreography(self):
        """Coreografia narrativa con sincronizacion voz-movimiento-LED."""
        self.logger.info("Iniciando coreografia")
        self._prepare()
        self.motion.wake_up()

        acts = [
            ("Acto uno. Inicio.", "happy", "scan_audience"),
            ("Acto dos. Analisis.", "thinking", "think_pose"),
            ("Acto tres. Decision.", "ml_topic", "look_left"),
            ("Acto cuatro. Accion.", "robotics_topic", "wave_both"),
            ("Acto cinco. Cierre.", "excited", "celebrate"),
        ]

        for line, led_name, motion_name in acts:
            getattr(self.leds, led_name)()
            self.speech.say(line)
            getattr(self.motion, motion_name)()
            self._pause()

        self.leds.pulse_sequence(
            [0x00FF00, 0x0000FF, 0xAA00FF, 0xFFFFFF],
            pause=0.3,
        )
        self.speech.say(
            "Coreografia completada. Gracias por su atencion."
        )
        self.motion.bow()
        self.motion.reset_arms()
        self.motion.reset_head()
        self.leds.reset()

    def run_qa_mode(self):
        """Modo preguntas con clasificador ML explicable (baseline)."""
        self.logger.info("Iniciando modo Preguntas con ML")
        self._prepare()
        self.motion.wake_up()
        self.leds.thinking()

        self.speech.say(
            "Modo preguntas inteligente. Escribe en la consola y "
            "clasificare tu pregunta por tema."
        )
        self.motion.think_pose()

        if touch_input.is_simulate_touch_active():
            print(
                "Escribe preguntas en la consola. Vacio + Enter usa "
                "un ejemplo. Escribe 'salir' para terminar antes."
            )
        else:
            print(
                "Escribe preguntas en la consola del PC. "
                "Tambien puedes tocar el robot entre preguntas."
            )

        start = time.time()
        answered = 0

        while (
            time.time() - start < QA_TIMEOUT_SEC
            and answered < QA_MAX_QUESTIONS
        ):
            remaining = int(QA_TIMEOUT_SEC - (time.time() - start))
            print(
                "\n--- Pregunta {0}/{1} ({2}s restantes) ---".format(
                    answered + 1,
                    QA_MAX_QUESTIONS,
                    remaining,
                )
            )

            try:
                question = raw_input("Tu pregunta: ").strip()
            except (EOFError, KeyboardInterrupt):
                break

            if question.lower() in ("salir", "exit", "q"):
                break

            if not question:
                question = random.choice(ml_classifier.EXAMPLE_QUESTIONS)
                print("Ejemplo: {0}".format(question))

            result = ml_classifier.classify(question)
            self._respond_ml_classification(question, result)
            answered += 1

            zone = self.sensors.get_touch_zone()
            if zone:
                self.speech.say(
                    "Toque en {0} registrado durante la sesion.".format(zone)
                )
                self.motion.greet_by_zone(zone)

        self.speech.say(
            "Respondi {0} preguntas. Fin del modo preguntas.".format(
                answered
            )
        )
        self.motion.bow()
        self.leds.reset()

    def run_connection_test(self):
        """Diagnostico de subsistemas NAOqi."""
        self.logger.info("Iniciando diagnostico de conexion")
        self.speech.set_language("Spanish")

        checks = []

        try:
            self.speech.say("Probando sintesis de voz.")
            checks.append(("TTS", True))
        except Exception as exc:
            checks.append(("TTS", False))
            self.logger.exception("Fallo TTS")

        try:
            self.motion.wake_up()
            self.motion.nod()
            checks.append(("Motion", True))
        except Exception as exc:
            checks.append(("Motion", False))
            self.logger.exception("Fallo Motion")

        try:
            self.leds.pulse_sequence([0x00FF00, 0x0000FF, 0xFFFFFF], 0.2)
            checks.append(("LEDs", True))
        except Exception as exc:
            checks.append(("LEDs", False))
            self.logger.exception("Fallo LEDs")

        try:
            zone = self.sensors.get_touch_zone()
            checks.append(("Memory", True))
            if zone:
                print("Sensor activo al diagnosticar: {0}".format(zone))
        except Exception as exc:
            checks.append(("Memory", False))
            self.logger.exception("Fallo Memory")

        ok_count = sum(1 for _, ok in checks if ok)
        total = len(checks)

        print("\n=== Diagnostico NAOqi ===")
        for name, ok in checks:
            status = "OK" if ok else "FALLO"
            print("{0}: {1}".format(name, status))
            self.logger.info("Diagnostico {0}: {1}".format(name, status))

        if ok_count == total:
            self.speech.say(
                "Diagnostico completo. {0} de {1} subsistemas operativos.".format(
                    ok_count, total
                )
            )
        else:
            self.speech.say(
                "Diagnostico parcial. {0} de {1} subsistemas operativos.".format(
                    ok_count, total
                )
            )

        self.motion.reset_head()
        self.motion.reset_arms()
        self.leds.reset()
