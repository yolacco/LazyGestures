import hand_tracking_module as htm
import cv2 
import time
import math
import numpy as np
from pynput.mouse import Controller
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

detector = htm.handDetector(max_n_hands=1, min_detection_confidence=0.75)
maxTilt = 0.82
deadZone = 0.35
class Scroller():
    def __init__(self, maxStepsPerSec = 15, sign = 1, alpha = 0.2):
        self.mouse = Controller() ##--> this is the virtual mouse created by pynput and that we r gonna abuse lol, and this is the one receiving scrolls
        self.maxStepsPerSec = maxStepsPerSec #with speed at maximum speed (we set at 100(%)) this says that the scroll is 20 steps per second. It s the number with which we modify the max speed.
        self.sign = sign #(decides whether the scroll direction is inverted or not)
        self.pending = 0.0 #accumulated and not yet outputted steps, it is needed cause they are integers, while at each frame the scrolls are computed on floating , and without accumulating them, they would be like ignored  for low speeds. From previous i changed that now it is counted in ticks (1/120 of a notch). Only whole ticks can be sent, the fractions remainder waits here for the next frame
        self.lastTime = time.time() #the instant of last call
        self.alpha = alpha #0<alpha<1: the small it is the smoother it is but also the most delayed it is
        self.smoothSpeed = 0.0 #the real smoothened speed that we use in reality, this in reality chases speed instead of just copying it 
    
    def update(self, speed):
        now = time.time()
        dt = min(now - self.lastTime, 0.1) #is the fraction of time passed from the last frame, so that it doesnt depend on fps, the min function(suggested by claudethegoat) helps us to avoid that, after a pause , we d get an overload of scrollings
        self.lastTime = now 
        #smoothening filter: smoothspeed gets closer to speed by a fraction (alpha) for each frame
        #below 1 we consider it stopped: and this also ends the "tending to" behaviour
        self.smoothSpeed += (speed-self.smoothSpeed) * self.alpha
        if abs(self.smoothSpeed)<1: 
            self.smoothSpeed = 0.0
            self.pending = 0.0 
            return #this is the NONE ZONE so in this you just set the accumulator to 0, so that the are no residual scrolls when you change direction
        #ticks to add this frame: smoothspeed/100 goes from -1 to 1(sign = direction), times max notches in a second, times dt  and times 120 to convert notches -> ticks 
        self.pending += self.smoothSpeed / 100 * self.maxStepsPerSec * dt *120
        steps = int(self.pending) 
        if steps != 0: 
            #/120 turns tick back to notch  that is what pynput actually wants
            self.mouse.scroll(0, self.sign * steps/120) #sends the scroll, the first 0 is the horizontal, so none, and second is vertical (sign decides the absolute direction)
            self.pending -= steps #you just take off from the accumulator
scroller = Scroller()



while True:
    success, img = cap.read()
    if not success:
        break
    img = cv2.flip(img, 1)
    detector.findHands(img, draw=False)
    lmList = detector.findPosition(img , draw = False)

    label = "no hands"
    if len(lmList) != 0:
        x8, y8 = lmList[8][1], lmList[8][2] #index tip
        x5, y5 = lmList[5][1], lmList[5][2] #index base

        handSize = math.hypot(lmList[9][1]-lmList[0][1], lmList[9][2]-lmList[0][2])
        tilt = (y5-y8) / handSize
        strength = np.interp(abs(tilt), [-maxTilt, -deadZone, deadZone, maxTilt], [-100, 0, 0, 100])
        speed = strength if tilt>0 else -strength
        scroller.update(speed)
        if speed > 0:
            label = "up"
        elif speed < 0:
            label = "down"
        else:
            label = "none"

        cv2.line(img, (x5, y5), (x8, y8), (255,255,255), 2)
        cv2.putText(img, f'tilt: {tilt:.2f}', (20, 50), cv2.FONT_HERSHEY_PLAIN, 1, (0,0,255), 1)
    else:
        scroller.update(0)
    cv2.putText(img, label, (20, 120),cv2.FONT_HERSHEY_PLAIN, 1, (0,0,255), 1)
    #fps stuff will be in final project in the main no need to overload
    cv2.imshow("Image", img)
    key = cv2.waitKey(1) & 0xFF
    if key == 27:
        break
detector.hands.close()
cap.release()
cv2.destroyAllWindows()