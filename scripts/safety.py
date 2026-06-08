# -*- coding: utf-8 -*-

import time


def wait(seconds):
    if seconds < 0:
        seconds = 0
    if seconds > 10:
        seconds = 10
    time.sleep(seconds)


def clamp_angle(angle, limit):
    if angle > limit:
        return limit
    if angle < -limit:
        return -limit
    return angle


def safe_run(motion, callback):
    try:
        callback()
    finally:
        try:
            motion.rest()
        except Exception:
            pass


def bounded_poll(timeout, interval, check_fn):
    """Poll check_fn until it returns True or timeout expires."""
    if timeout < 0:
        timeout = 0
    if interval <= 0:
        interval = 0.1
    if interval > 10:
        interval = 10

    start = time.time()
    while time.time() - start < timeout:
        if check_fn():
            return True
        wait(interval)
    return False
