# -*- coding: utf-8 -*-

import sys

from config.robot_config import SIMULATE_TOUCH, USE_VIRTUAL_ROBOT

SIMULATED_ZONES = {
    "\r": "head_front",
    "\n": "head_front",
    "1": "head_front",
    "2": "head_middle",
    "3": "head_rear",
    "4": "left_hand",
    "5": "right_hand",
}


def is_simulate_touch_active():
    """Simulacion de toque solo en robot virtual; nunca en robot real."""
    return USE_VIRTUAL_ROBOT and SIMULATE_TOUCH


def poll_simulated_touch():
    """
    Lee teclas sin bloquear (Windows).
    Enter/1=frente, 2=medio, 3=trasera, 4=mano izq, 5=mano der.
    """
    if not is_simulate_touch_active():
        return None

    if sys.platform != "win32":
        return None

    import msvcrt

    zone = None
    while msvcrt.kbhit():
        key = msvcrt.getch()
        zone = SIMULATED_ZONES.get(key)
    return zone


def simulation_hint():
    return (
        "Simulacion virtual: Enter/1=frente, 2=medio, 3=trasera, "
        "4=mano izquierda, 5=mano derecha."
    )
