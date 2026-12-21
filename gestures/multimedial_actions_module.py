import cv2
import math
import time
import ctypes
from pynput.keyboard import Controller, Key
from fingers_modess import fingersExtended


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class MediaController():
    def __init__(self, holdTime=0.4, cooldown=1.0, pointThr=0.6):
        self.holdTime = holdTime
        self.cooldown = cooldown
        self.pointThr = pointThr

        self.keyboard = Controller()
        self.keys = {"play_pause": Key.media_play_pause,
                     "next": Key.media_next,
                     "previous": Key.media_previous}

        self.user32 = ctypes.windll.user32 if hasattr(ctypes, "windll") else None

        self.siteKeys = {
            "youtube": {"play_pause": "k", "next": ("shift", "n"), "previous": ("alt", "left")},
        }
        self.modifiers = {"shift": Key.shift, "alt": Key.alt, "ctrl": Key.ctrl, "left": Key.left, "right": Key.right}

        self.candidate = None
        self.candidateStart = 0.0
        self.armed = True
        self.lastFired = 0.0
        self.lastAction = ""
        self.lastActionTime = 0.0
        self.pose = None
        self.progress = 0.0

    def windowUnderCursor(self):
        if self.user32 is None:
            return None, ""
        pt = POINT()
        self.user32.GetCursorPos(ctypes.byref(pt))
        hwnd = self.user32.WindowFromPoint(pt)
        hwnd = self.user32.GetAncestor(hwnd, 2)
        length = self.user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        self.user32.GetWindowTextW(hwnd, buf, length + 1)
        return hwnd, buf.value

    def sendCommand(self, pose):
        hwnd, title = self.windowUnderCursor()
        for site, mapping in self.siteKeys.items():
            if site in title.lower():
                self.user32.SetForegroundWindow(hwnd)
                time.sleep(0.05)
                combo = mapping[pose]
                if isinstance(combo, tuple):
                    mod, last = self.modifiers[combo[0]], self.modifiers.get(combo[1], combo[1])
                    with self.keyboard.pressed(mod):
                        self.keyboard.tap(last)
                else:
                    self.keyboard.tap(combo)
                return f"{pose} -> {site}"
        self.keyboard.tap(self.keys[pose])
        return f"{pose} -> system"

    def detectPose(self, lmList):
        fingers = fingersExtended(lmList)
        if sum(fingers) == 4:
            return "play_pause"

        if fingers == [1, 0, 0, 0]:
            handSize = math.hypot(lmList[9][1] - lmList[0][1], lmList[9][2] - lmList[0][2])
            dx = (lmList[8][1] - lmList[5][1]) / handSize
            if dx > self.pointThr:
                return "next"
            if dx < -self.pointThr:
                return "previous"

        return None

    def update(self, lmList):
        now = time.time()
        pose = self.detectPose(lmList) if len(lmList) != 0 else None
        self.pose = pose

        if pose != self.candidate:
            self.candidate = pose
            self.candidateStart = now
            self.armed = True
        elif pose is not None and self.armed and now - self.candidateStart >= self.holdTime and now - self.lastFired >= self.cooldown:
            self.lastAction = self.sendCommand(pose)
            self.armed = False
            self.lastFired = now
            self.lastActionTime = now

        if pose is not None and self.armed:
            self.progress = min((now - self.candidateStart) / self.holdTime, 1.0)
        else:
            self.progress = 0.0

    def draw(self, img, lmList):
        now = time.time()
        cv2.putText(img, f'pose: {self.pose}', (20, 50), cv2.FONT_HERSHEY_PLAIN, 1, (0, 0, 255), 1)
        if self.pose is not None and self.armed:
            cv2.rectangle(img, (20, 70), (20 + int(200 * self.progress), 90), (255, 0, 0), cv2.FILLED)
            cv2.rectangle(img, (20, 70), (220, 90), (255, 0, 0), 2)
        if now - self.lastActionTime < 1.5 and self.lastAction != "":
            cv2.putText(img, f'sent: {self.lastAction}', (20, 140), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0), 1)
        return img