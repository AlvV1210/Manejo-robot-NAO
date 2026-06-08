# -*- coding: utf-8 -*-

from __future__ import print_function

import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from config.robot_config import ROBOT_IP, ROBOT_PORT
from behaviors import PresenterBehavior
from logging_setup import setup_logging
import safety


MODES = {
    "1": ("Modo presentador", "run_presenter"),
    "2": ("Modo interactivo multizona", "run_interactive"),
    "3": ("Modo coreografía", "run_mini_choreography"),
    "4": ("Modo clasificar preguntas", "run_qa_mode"),
    "5": ("Modo diagnostico NAOqi completo", "run_connection_test"),
}


def print_menu():
    print("")
    print("=== NAO Presenter ===")
    print("Robot: {0}:{1}".format(ROBOT_IP, ROBOT_PORT))
    print("")
    for key in sorted(MODES.keys()):
        label, _ = MODES[key]
        print("{0}) {1}".format(key, label))
    print("0) Salir")
    print("")


def run_mode(behavior, mode_key):
    _, method_name = MODES[mode_key]
    method = getattr(behavior, method_name)

    if mode_key == "5":
        method()
        return

    safety.safe_run(behavior.motion, method)


def main():
    logger = setup_logging(PROJECT_ROOT)
    logger.info("NAO Presenter iniciado")

    behavior = PresenterBehavior(ROBOT_IP, ROBOT_PORT, logger)

    while True:
        print_menu()
        try:
            choice = raw_input("Selecciona un modo: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("")
            break

        if choice == "0":
            break

        if choice not in MODES:
            print("Opcion no valida.")
            continue

        label, _ = MODES[choice]
        logger.info("Modo seleccionado: {0}".format(label))
        print("Ejecutando: {0}...".format(label))

        try:
            run_mode(behavior, choice)
            print("Modo completado.")
            logger.info("Modo completado: {0}".format(label))
        except Exception as exc:
            print("Error: {0}".format(exc))
            logger.exception("Error en modo {0}".format(label))

    logger.info("NAO Presenter finalizado")


if __name__ == "__main__":
    main()
