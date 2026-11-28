import cv2
import math
import numpy as np
from pycaw.pycaw import AudioUtilities


class VolumeController():
    def __init__(self, minRatio=0.20, maxRatio=1.80, pinchOn=0.30, pinchOff=0.45, freezeRatio=0.6):
        # le soglie diventano attributi: li useremo negli altri metodi
        self.minRatio = minRatio
        self.maxRatio = maxRatio
        self.pinchOn = pinchOn
        self.pinchOff = pinchOff
        self.freezeRatio = freezeRatio

        # pycaw: stesso setup di prima
        device = AudioUtilities.GetSpeakers()
        self.volume = device.EndpointVolume

        # lo stato: tutto quello che deve sopravvivere da un frame al successivo
        self.vol = self.volume.GetMasterVolumeLevelScalar()
        self.candVol = self.vol
        self.editMode = False
        self.pinched = False
    def update(self, lmList):
        # niente mano: annulla la modifica e basta
        if len(lmList) == 0:
            self.editMode = False
            self.pinched = False
            return

        x1, y1 = lmList[4][1], lmList[4][2]      # pollice
        x2, y2 = lmList[8][1], lmList[8][2]      # indice
        x3, y3 = lmList[12][1], lmList[12][2]    # medio

        handSize = math.hypot(lmList[9][1]-lmList[0][1], lmList[9][2]-lmList[0][2])
        ratio = math.hypot(x2-x1, y2-y1) / handSize
        ratio_middle_thumb = math.hypot(x3-x1, y3-y1) / handSize

        if self.pinched and ratio_middle_thumb > self.pinchOff:
            self.pinched = False
        if not self.pinched and ratio_middle_thumb < self.pinchOn:
            self.pinched = True
            if self.editMode:
                self.vol = self.candVol
                self.volume.SetMasterVolumeLevelScalar(self.vol, None)
                self.editMode = False
            else:
                self.candVol = self.vol
                self.editMode = True
        if self.editMode and ratio_middle_thumb > self.freezeRatio:
            self.candVol = np.interp(ratio, [self.minRatio, self.maxRatio], [0.0, 1.0])
    def draw(self, img, lmList):
        if len(lmList)!=0: 
            x1, y1 = lmList[4][1], lmList[4][2]      # pollice
            x2, y2 = lmList[8][1], lmList[8][2]
            cv2.line(img, (x1,y1), (x2,y2), (255,255,255), 1)
        shownVol = self.candVol if self.editMode else self.vol
        volBar = np.interp(shownVol, [0.0, 1.0], [400, 150])
        volp = np.interp(shownVol, [0.0, 1.0], [0, 100])
        cv2.rectangle(img, (50, 150), (85, 400), (0, 255, 0), 2)
        cv2.rectangle(img, (50, int(volBar)), (85, 400), (0, 255, 0), cv2.FILLED)
        cv2.putText(img, f'vol: {int(volp)}%', (40, 450), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0), 3)
        return img