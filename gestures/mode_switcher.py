import cv2
import time
from fingers_modess import fingersExtended


class ModeSwitcher():
    def __init__(self, holdHome=0.7, holdSelect=0.6, cooldown=0.5, modes=None):
        self.holdHome = holdHome
        self.holdSelect = holdSelect
        self.cooldown = cooldown

        self.homePose = (1, 0, 0, 1)
        self.modes = modes if modes is not None else {
            (1, 0, 0, 0): "mode 1",
            (1, 1, 0, 0): "mode 2",
            (1, 1, 1, 0): "mode 3",
        }

        self.mode = "home"
        self.candidate = None
        self.candidateStart = 0.0
        self.lastChange = 0.0

    def update(self, lmList):
        now = time.time()

        if len(lmList) == 0 or now - self.lastChange < self.cooldown:
            self.candidate = None
            return self.mode

        fingers = tuple(fingersExtended(lmList))

        if fingers == self.homePose:
            target = "home"
        elif self.mode == "home" and fingers in self.modes:
            target = self.modes[fingers]
        else:
            target = None

        if target == self.mode:
            target = None

        if target != self.candidate:
            self.candidate = target
            self.candidateStart = now
        elif target is not None:
            holdNeeded = self.holdHome if target == "home" else self.holdSelect
            if now - self.candidateStart >= holdNeeded:
                self.mode = target
                self.lastChange = now
                self.candidate = None

        return self.mode

    def draw(self, img):
        now = time.time()
        cv2.putText(img, f'mode: {self.mode}', (20, 50), cv2.FONT_HERSHEY_PLAIN, 1, (0, 0, 255), 1)

        if self.candidate is not None:
            holdNeeded = self.holdHome if self.candidate == "home" else self.holdSelect
            progress = min((now - self.candidateStart) / holdNeeded, 1.0)
            h, w = img.shape[:2]
            center = (w // 2, h // 2)
            radius = 60
            cv2.circle(img, center, radius, (255, 255, 255), 2)
            if progress > 0:
                cv2.ellipse(img, center, (radius, radius), -90, 0, int(360 * progress), (255, 0, 0), 8)
            name = self.candidate
            (tw, th), _ = cv2.getTextSize(name, cv2.FONT_HERSHEY_PLAIN, 1.5, 2)
            cv2.putText(img, name, (center[0] - tw // 2, center[1] + radius + 30), cv2.FONT_HERSHEY_PLAIN, 1.5, (255, 0, 0), 2)

        return img