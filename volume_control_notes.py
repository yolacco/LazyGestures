import cv2
import time
import mediapipe as mp
import numpy as np
import hand_tracking_module as mht
import math
from pycaw.pycaw import AudioUtilities
###############################################
#we set here our parameters
wCam , hCam = 640, 480


###############################################

cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
pTime = 0

detector = mht.handDetector(min_detection_confidence=0.75)





#pycaw


device = AudioUtilities.GetSpeakers()
volume = device.EndpointVolume
#print(f"Audio output: {device.FriendlyName}")
#we actually dont need mute
#print(f"- Muted: {bool(volume.GetMute())}")
#we dont need either this
#print(f"- Volume level: {volume.GetMasterVolumeLevel()} dB")
#we def need the volume range
#minVol = volume.GetVolumeRange()[0]
#maxVol = volume.GetVolumeRange()[1]
#volume.SetMasterVolumeLevel(-20.0, None)
# or work with the 0-100 scale the Windows volume mixer uses:
#print(f"- Volume: {device.volume_percent:.0f}%")
#device.volume_percent = 50
vol = volume.GetMasterVolumeLevelScalar()
volBar = 400
volp = 0
editMode = False
pinched = False

candVol = 0
#when thumb gets closer to middle to confirm, you are moving and so does the thumb index distance, so the freeze 
#says: the proposed value: candvol is updating only if the thumb is far from the middle. Whenever thumb stays under 
#0.6 it is getting closer to confirm, so the prev value is freezed to no get error. 
freezeRatio = 0.6
minRatio = 0.20
maxRatio = 1.80
pinchOn = 0.30
pinchOff = 0.45




while True:
    success, img = cap.read()
    # NUOVO: se la webcam non restituisce un frame, usciamo
    if not success:
        break
    img = cv2.flip(img, 1)
    #lets find the hand: (we want to draw it so we leave the draw flag as default)
    detector.findHands(img, draw=False)

    #to get the postition of each landmark of the hand we need to get the landmark list from the class module:
    lmList = detector.findPosition(img, draw=False) #we already drawin twin
    

    if len(lmList)!= 0:
        #idx 4 is  thumb and idx 8 is index
    #to focus just on these lets draw circles around them:
        x1, y1 = lmList[4][1], lmList[4][2] #because remember that in lmlist the first thing is the index of the landmark
        x2, y2 = lmList[8][1], lmList[8][2]

        
        
        # CORRETTO: cv2.circle vuole (immagine, centro, RAGGIO, colore, spessore): mancava il raggio (15)
        #cv2.circle(img, (x1,y1), 15, (255,0,255), cv2.FILLED)
        #cv2.circle(img, (x2,y2), 15, (255,0,255), cv2.FILLED)
        #now lets draw a line between these two points
        cv2.line(img, (x1, y1), (x2, y2), (255, 255, 255), 1)
        #now, we need to get the center of this line, and we can do that with these:
        cx, cy = (x1+x2)//2, (y1+y2)//2
        #lets draw a circle also for the center of the line:
        # CORRETTO: raggio mancante
        cv2.circle(img, (cx, cy), 2, (255, 0, 255))
        #now we need to know the length between these two points(the line) and we can adjust the volume with it
        #to do so we just use the math library:
        handSize = math.hypot(lmList[9][1]-lmList[0][1], lmList[9][2]-lmList[0][2])
        length = math.hypot(x2-x1, y2-y1)
        ratio = length / handSize
        print(ratio, handSize, length)

        #lets add our new feature with thumb and middle
        xmiddle, ymiddle = lmList[12][1], lmList[12][2]
        middle_thumb = math.hypot(xmiddle-x1, ymiddle-y1)
        ratio_middle_thumb = (middle_thumb/handSize)
        #automatically compute the distance based off the position of our landmark, the closer they are, the lower it is
        #we should get a maximum and a minimum that is not particularly precise but by testing we can set a standard for max and min
        #the hand range lets say has a max of 300 to a min of 50. Now we need to convert it to the volume range of our system that should be -96 as min and 0 for max
        #to do that we have a very simple function in numpy


        if ratio < minRatio:
            #just a stupid proof to see that when the length enter that treshold there is a button effect that recognizes the minimum we've 'set'
            # CORRETTO: raggio mancante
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


    #how do we change the volume tho? we use librarys, in this case the library pycaw by AndreMiras under the MIT License which i just copied above

    #lets also create a graphic dynamic with our volume
    cv2.rectangle(img, (50,150), (85, 400), (0, 255, 0), 2)
    #the idea is to create a static rectangle that is the border, and then another rectangle, with fill, whose height depends on vol
    #we need to convert the range again cause it needs to be adapted to the pixel (see VolBar)
    # CORRETTO: usava vol (in dB, da -96 a 0) invece di volBar (in pixel, da 400 a 150)
    cv2.rectangle(img, (50,int(volBar)), (85, 400), (0, 255, 0), cv2.FILLED)
    #we can also add the percentage of the volume at the bottom: (see volp)

    cv2.putText(img, f'vol: {int(volp)}%', (40, 450), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0), 3)
    cTime = time.time()
    fps = 1/(cTime-pTime)
    pTime = cTime


    cv2.putText(img, f'fps: {int(fps)}', (20, 70), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0), 3)
    cv2.imshow("Image", img)
    # MODIFICATO: ora ESC chiude la finestra (prima il ciclo non si fermava mai)
    key = cv2.waitKey(1) & 0xFF
    if key == 27:
        break

# NUOVO: pulizia finale
detector.hands.close()
cap.release()
cv2.destroyAllWindows()