# -*- coding: utf-8 -*-

from naoqi import ALProxy

from config.robot_config import (
    ARM_PITCH_LIMIT,
    HEAD_PITCH_LIMIT,
    HEAD_YAW_LIMIT,
    MOTION_DURATION_SEC,
)
import safety


class MotionController(object):

    def __init__(self, ip, port):
        self.motion = ALProxy("ALMotion", ip, port)
        self._duration = MOTION_DURATION_SEC

    def wake_up(self):
        self.motion.wakeUp()

    def rest(self):
        self.motion.rest()

    def _angle_interpolation(self, names, angles, duration=None):
        if duration is None:
            duration = self._duration
        self.motion.setStiffnesses(names, 1.0)
        self.motion.angleInterpolation(names, angles, duration, True)

    def nod(self):
        pitch = safety.clamp_angle(0.20, HEAD_PITCH_LIMIT)
        down = safety.clamp_angle(-0.10, HEAD_PITCH_LIMIT)
        self._angle_interpolation(["HeadPitch"], [pitch])
        self._angle_interpolation(["HeadPitch"], [down])
        self._angle_interpolation(["HeadPitch"], [0.0])

    def double_nod(self):
        self.nod()
        safety.wait(0.2)
        self.nod()

    def wave(self):
        angle = safety.clamp_angle(0.8, ARM_PITCH_LIMIT)
        self._angle_interpolation(["RShoulderPitch"], [angle])
        self._angle_interpolation(["RShoulderPitch"], [0.0])

    def wave_left(self):
        angle = safety.clamp_angle(0.8, ARM_PITCH_LIMIT)
        self._angle_interpolation(["LShoulderPitch"], [angle])
        self._angle_interpolation(["LShoulderPitch"], [0.0])

    def wave_both(self):
        angle = safety.clamp_angle(0.7, ARM_PITCH_LIMIT)
        self._angle_interpolation(
            ["RShoulderPitch", "LShoulderPitch"],
            [angle, angle],
            duration=0.8,
        )
        self._angle_interpolation(
            ["RShoulderPitch", "LShoulderPitch"],
            [0.0, 0.0],
        )

    def look_left(self):
        angle = safety.clamp_angle(0.4, HEAD_YAW_LIMIT)
        self._angle_interpolation(["HeadYaw"], [angle])

    def look_right(self):
        angle = safety.clamp_angle(-0.4, HEAD_YAW_LIMIT)
        self._angle_interpolation(["HeadYaw"], [angle])

    def look_center(self):
        self._angle_interpolation(["HeadYaw"], [0.0])

    def scan_audience(self):
        self.look_left()
        safety.wait(0.4)
        self.look_center()
        safety.wait(0.3)
        self.look_right()
        safety.wait(0.4)
        self.look_center()

    def shake_head(self):
        left = safety.clamp_angle(0.25, HEAD_YAW_LIMIT)
        right = safety.clamp_angle(-0.25, HEAD_YAW_LIMIT)
        self._angle_interpolation(["HeadYaw"], [left], duration=0.5)
        self._angle_interpolation(["HeadYaw"], [right], duration=0.5)
        self._angle_interpolation(["HeadYaw"], [0.0], duration=0.5)

    def bow(self):
        down = safety.clamp_angle(-0.15, HEAD_PITCH_LIMIT)
        self._angle_interpolation(["HeadPitch"], [down], duration=0.8)
        self._angle_interpolation(["HeadPitch"], [0.0], duration=0.8)

    def think_pose(self):
        pitch = safety.clamp_angle(0.12, HEAD_PITCH_LIMIT)
        arm = safety.clamp_angle(0.5, ARM_PITCH_LIMIT)
        self._angle_interpolation(["HeadPitch"], [pitch], duration=0.8)
        self._angle_interpolation(["LShoulderPitch"], [arm], duration=0.8)
        safety.wait(0.5)
        self._angle_interpolation(["LShoulderPitch"], [0.0], duration=0.8)
        self._angle_interpolation(["HeadPitch"], [0.0], duration=0.8)

    def celebrate(self):
        self.wave()
        safety.wait(0.2)
        self.wave_left()
        safety.wait(0.2)
        self.double_nod()

    def shrug(self):
        angle = safety.clamp_angle(0.35, ARM_PITCH_LIMIT)
        self._angle_interpolation(
            ["RShoulderPitch", "LShoulderPitch"],
            [angle, angle],
            duration=0.6,
        )
        self._angle_interpolation(
            ["RShoulderPitch", "LShoulderPitch"],
            [0.0, 0.0],
            duration=0.6,
        )

    def greet_by_zone(self, zone):
        if zone == "head_front":
            self.nod()
        elif zone == "head_middle":
            self.bow()
        elif zone == "head_rear":
            self.shake_head()
        elif zone == "left_hand":
            self.wave_left()
        elif zone == "right_hand":
            self.wave()
        else:
            self.nod()

    def reset_arms(self):
        self._angle_interpolation(
            ["RShoulderPitch", "LShoulderPitch"],
            [0.0, 0.0],
        )

    def reset_head(self):
        self._angle_interpolation(["HeadPitch", "HeadYaw"], [0.0, 0.0])

    def set_safe_speed(self):
        try:
            self.motion.setMoveArmsEnabled(False, False)
            self.motion.setMotionConfig(
                [["ENABLE_DEACTIVATION_OF_FALL_MANAGER", True]]
            )
        except Exception:
            pass
