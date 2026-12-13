import cv2
import math
import time
import numpy as np
from pynput.mouse import Controller


class ScrollController():
    def __init__(self, maxTilt=0.82, deadZone=0.35, maxStepsPerSec=15, sign=1, alpha=0.2):
        # tilt -> speed parameters
        self.maxTilt = maxTilt  # |tilt| at which speed reaches 100
        self.deadZone = deadZone  # |tilt| below which speed is 0 (neutral zone)
        # speed -> scroll parameters
        self.maxStepsPerSec = maxStepsPerSec  # notches per second when speed is 100: knob for the max scroll speed
        self.sign = sign  # +1 or -1: flips the scroll direction if it comes out inverted
        self.alpha = alpha  # 0 < alpha < 1: small = smoother but slower to react

        # pynput virtual mouse: we only use it to send scroll events
        self.mouse = Controller()
        # state that must survive from one frame to the next
        self.pending = 0.0  # ticks (1/120 of a notch) owed but not sent yet
        self.lastTime = time.time()  # instant of the previous scroll() call
        self.smoothSpeed = 0.0  # the filtered speed we really scroll with

        # computed in update(), read by draw()
        self.tilt = 0.0
        self.label = "no hands"

    def update(self, lmList):
        # the old main loop part: from the landmarks to a target speed (-100..100)
        speed = 0
        self.label = "no hands"
        if len(lmList) != 0:
            x8, y8 = lmList[8][1], lmList[8][2]  # index tip
            x5, y5 = lmList[5][1], lmList[5][2]  # index base

            handSize = math.hypot(lmList[9][1]-lmList[0][1], lmList[9][2]-lmList[0][2])
            self.tilt = (y5-y8) / handSize
            strength = np.interp(abs(self.tilt), [-self.maxTilt, -self.deadZone, self.deadZone, self.maxTilt], [-100, 0, 0, 100])
            speed = strength if self.tilt > 0 else -strength
            if speed > 0:
                self.label = "up"
            elif speed < 0:
                self.label = "down"
            else:
                self.label = "none"
        # no hand = target speed 0: smoothSpeed decays towards 0 and stops
        self.scroll(speed)

    def scroll(self, speed):
        # the old Scroller.update(speed): from the target speed to the actual scroll
        now = time.time()
        dt = min(now - self.lastTime, 0.1)  # seconds since last frame, capped at 0.1 s to avoid a burst after a pause
        self.lastTime = now

        # smoothing filter: smoothSpeed moves a fraction alpha of the way towards speed at every frame
        self.smoothSpeed += (speed - self.smoothSpeed) * self.alpha
        if abs(self.smoothSpeed) < 1:
            self.smoothSpeed = 0.0
            self.pending = 0.0  # no residual scroll when you change direction
            return

        # ticks to add this frame: smoothSpeed/100 goes -1..1 (sign = direction), times notches per second, times dt, times 120 (notches -> ticks)
        self.pending += self.smoothSpeed / 100 * self.maxStepsPerSec * dt * 120
        steps = int(self.pending)  # whole ticks to send now (NB: ticks, not notches)
        if steps != 0:
            self.mouse.scroll(0, self.sign * steps / 120)  # /120: ticks -> notches, what pynput wants
            self.pending -= steps

    def draw(self, img, lmList):
        if len(lmList) != 0:
            x8, y8 = lmList[8][1], lmList[8][2]
            x5, y5 = lmList[5][1], lmList[5][2]
            cv2.line(img, (x5, y5), (x8, y8), (255, 255, 255), 2)
            cv2.putText(img, f'tilt: {self.tilt:.2f}', (20, 50), cv2.FONT_HERSHEY_PLAIN, 1, (0, 0, 255), 1)
        cv2.putText(img, self.label, (20, 120), cv2.FONT_HERSHEY_PLAIN, 1, (0, 0, 255), 1)
        return img