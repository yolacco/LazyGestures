import cv2
import time
import mediapipe as mp
import numpy as np
import hand_tracking_module as mht
import math
from pycaw.pycaw import AudioUtilities

wCam , hCam = 640, 480

cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
pTime = 0

detector = mht.handDetector(min_detection_confidence=0.75)
device = AudioUtilities.GetSpeakers()
volume = device.EndpointVolume
vol = volume.GetMasterVolumeLevelScalar()
volBar = 400
volp = 0
editMode = False
pinched = False

candVol = 0
freezeRatio = 0.6
minRatio = 0.20
maxRatio = 1.80
pinchOn = 0.30
pinchOff = 0.45
while True:
    success, img = cap.read()
    if not success:
        break
    img = cv2.flip(img, 1)
    detector.findHands(img, draw=False)
    lmList = detector.findPosition(img, draw=False) #we already drawin twin
    

    if len(lmList)!= 0:
        x1, y1 = lmList[4][1], lmList[4][2] 
        x2, y2 = lmList[8][1], lmList[8][2]
        cv2.line(img, (x1, y1), (x2, y2), (255, 255, 255), 1)
        cx, cy = (x1+x2)//2, (y1+y2)//2
        cv2.circle(img, (cx, cy), 2, (255, 0, 255))
        handSize = math.hypot(lmList[9][1]-lmList[0][1], lmList[9][2]-lmList[0][2])
        length = math.hypot(x2-x1, y2-y1)
        ratio = length / handSize
        print(ratio, handSize, length)
        xmiddle, ymiddle = lmList[12][1], lmList[12][2]
        middle_thumb = math.hypot(xmiddle-x1, ymiddle-y1)
        ratio_middle_thumb = (middle_thumb/handSize)

        if ratio < minRatio:
            cv2.circle(img, (cx, cy), 2, (0, 255, 0),cv2.FILLED)

        if pinched and ratio_middle_thumb > pinchOff:
            pinched = False
        if not pinched and ratio_middle_thumb < pinchOn:
            pinched = True
            if editMode:
                vol = candVol
                volume.SetMasterVolumeLevelScalar(vol, None)
                editMode = False
            else:
                candVol = vol
                editMode = True
        if editMode and ratio_middle_thumb > freezeRatio:
            candVol = np.interp(ratio, [minRatio, maxRatio], [0.0, 1.0])
    else:
        editMode = False
        pinched = False 
        
    shownVol = candVol if editMode else vol
    volBar = np.interp(shownVol, [0.0, 1.0], [400, 150])
    volp = np.interp(shownVol, [0.0, 1.0], [0, 100])

    cv2.rectangle(img, (50,150), (85, 400), (0, 255, 0), 2)
    cv2.rectangle(img, (50,int(volBar)), (85, 400), (0, 255, 0), cv2.FILLED)

    cv2.putText(img, f'vol: {int(volp)}%', (40, 450), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0), 3)
    cTime = time.time()
    fps = 1/(cTime-pTime)
    pTime = cTime


    cv2.putText(img, f'fps: {int(fps)}', (20, 70), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0), 3)
    cv2.imshow("Image", img)
    key = cv2.waitKey(1) & 0xFF
    if key == 27:
        break
detector.hands.close()
cap.release()
cv2.destroyAllWindows()


def main():


if __name__ == '__main__':
    main()