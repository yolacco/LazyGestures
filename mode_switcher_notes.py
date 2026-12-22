import cv2
import time
import hand_tracking_module as htm
from gestures.fingers_modess import fingersExtended

holdHome = 0.7 
holdSelect = 0.6 
cooldown = 0.5 

homePose = (1, 0, 0, 1)     #our home pose will be indx and pinkie
modes = {
    (1, 0, 0, 0): "mode 1",     #js index would be our mod 1
    (1, 1, 0, 0): "mode 2",     # idx + midlle = mod 2
    (1, 1, 1, 0): "mode 3",     # idx + middle + annular = mod 3
}

mode = "home" ##where do we start
candidate = None   #our next mode
candidateStart = 0.0 #since when we are doing the switch gesture
lastChange = 0.0 #istant of our last change, needed for the cooldown (but i added the cooldown just in case, you can easily avoid that)


def update(lmList, now):
    global mode, candidate, candidateStart, lastChange #we define global cause we modify this variables in this function

    if len(lmList) == 0 or now - lastChange < cooldown: #if no hands, or cooldown is not over: do nothing
        candidate = None
        return

    fingers = tuple(fingersExtended(lmList)) #we get our beautiful module tuple with our extensions landmarks information
    #we figure out what we are trying to do with our hand
    if fingers == homePose: 
        target = "home"
    elif mode == "home" and fingers in modes:
        target = modes[fingers]
    else:
        target = None
    #if i just do a gesture that would get me to the point where i already am, simple: do nothing!
    if target == mode:
        target = None
    #otherwise if you are doing a different pose, we need to store it in the variable
    if target != candidate:
        #we change our mode
        candidate = target
        #the cronometre starts
        candidateStart = now
    #now, if you are keeping the same pose, it means you want to take the action correspondant to it, so we start our measurements, and we look if we can confirm that  change
    elif target is not None:
        #this is just because i wanted to keep home slightly longer , but you could put a constant for everything
        holdNeeded = holdHome if target == "home" else holdSelect
        #if we actually are above the treshold, comm is confirmed and we take action
        if now - candidateStart >= holdNeeded:
            mode = target
            lastChange = now
            candidate = None


def main():
    cap = cv2.VideoCapture(0)
    detector = htm.handDetector(max_n_hands=1, min_detection_confidence=0.75)

    while True:
        success, img = cap.read()
        if not success:
            break
        img = cv2.flip(img, 1) #make sure to always flip, unless you want your actions mirrored
        detector.findHands(img, draw=False)
        lmList = detector.findPosition(img, draw=False) #you can check this more in depth on the linked video in the readme

        now = time.time() 
        update(lmList, now)
        #we write our mode for each from each frame, according to the update function
        cv2.putText(img, f'mode: {mode}', (20, 50), cv2.FONT_HERSHEY_PLAIN, 1, (0, 0, 255), 1)
        
        #this is only done for the loading circle, new thing i wanted to add just to make it more fun and gameish. But as i will say in the readme, everything that is interface or text, or loading stuff, everything visual is totally done by claude cause i am not a front end engineer and i am LAZY. 
        if candidate is not None:
            holdNeeded = holdHome if candidate == "home" else holdSelect
            progress = min((now - candidateStart) / holdNeeded, 1.0)
            h, w = img.shape[:2]
            center = (w // 2, h // 2)
            radius = 60
            cv2.circle(img, center, radius, (255, 255, 255), 2)
            if progress > 0:
                cv2.ellipse(img, center, (radius, radius), -90, 0, int(360 * progress), (255, 0, 0), 8)
            name = candidate
            (tw, th), _ = cv2.getTextSize(name, cv2.FONT_HERSHEY_PLAIN, 1.5, 2)
            cv2.putText(img, name, (center[0] - tw // 2, center[1] + radius + 30), cv2.FONT_HERSHEY_PLAIN, 1.5, (255, 0, 0), 2)

        cv2.imshow("Image", img)
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break

    detector.hands.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()