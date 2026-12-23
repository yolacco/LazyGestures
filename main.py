import cv2
import time
import hand_tracking_module as mht
from gestures.scroll_module import ScrollController
from gestures.multimedial_actions_module import MediaController
from gestures.volume_control_module import VolumeController
from gestures.mode_switcher import ModeSwitcher

#settings for our camera
wCam, hCam = 640, 480
cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
pTime = 0
#our hand tracking module
detector = mht.handDetector(max_n_hands=1, min_detection_confidence=0.75)


#our main modules
switcher = ModeSwitcher(modes = {(1,0,0,0):"scroll", (1,1,0,0) : "volume", (1,1,1,0): "media"})
scrollCtrl = ScrollController()
volCtrl = VolumeController()
mediaCtrl = MediaController()



while True:
    #getting the image
    success, img = cap.read()
    if not success:
        break
    #flipping it cause we want a mirror
    img = cv2.flip(img, 1)
    #detector for our landmarks of hand
    detector.findHands(img, draw=False)
    lmList = detector.findPosition(img, draw=False)


    #this looks at our fingers, updates its cronometre and returns the mode we are in
    mode = switcher.update(lmList)
    settling = time.time() - switcher.lastChange < switcher.cooldown
    leaving = switcher.candidate == 'home'
    
    #if settling is still not True, and cooldown is not over or we are in home(and so no gesture is allowed) or if we are trying to get back to home
    active = [] if (mode == 'home' or settling or leaving) else lmList

    #here we just feed everycycle the right module
    scrollCtrl.update(active if mode == 'scroll' else [])
    volCtrl.update(active if mode == 'volume' else [])
    mediaCtrl.update(active if mode == 'media' else [])

    #we draw only the active mode of course
    if mode == 'scroll':
        img = scrollCtrl.draw(img, lmList)
    elif mode == 'volume':
        img = volCtrl.draw(img, lmList)
    elif mode == 'media':
        img = mediaCtrl.draw(img, lmList)
    img = switcher.draw(img)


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