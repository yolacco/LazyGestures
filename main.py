import cv2
import time
import hand_tracking_module as mht
from gestures.scroll_module import ScrollController

wCam, hCam = 640, 480
cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
pTime = 0

detector = mht.handDetector(min_detection_confidence=0.75)
scrollCtrl = ScrollController()

while True:
    success, img = cap.read()
    if not success:
        break
    img = cv2.flip(img, 1)
    detector.findHands(img, draw=False)
    lmList = detector.findPosition(img, draw=False)

    scrollCtrl.update(lmList)
    img = scrollCtrl.draw(img, lmList)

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