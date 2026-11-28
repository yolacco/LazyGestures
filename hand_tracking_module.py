import cv2
import mediapipe as mp
import time #this is to check the frame rate 
import os  # NUOVO: serve per trovare il file del modello accanto allo script

#lets create our video object, the process below is  the standard way to create our stream and run
#our webcam


class handDetector():
    # NUOVO: connessioni tra i 21 punti (mp.solutions.hands.HAND_CONNECTIONS non esiste piu')
    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),
        (0, 5), (5, 6), (6, 7), (7, 8),
        (5, 9), (9, 10), (10, 11), (11, 12),
        (9, 13), (13, 14), (14, 15), (15, 16),
        (13, 17), (17, 18), (18, 19), (19, 20),
        (0, 17)
    ]

    def __init__(self, mode = False, max_n_hands = 2, min_detection_confidence = 0.5, min_tracking_confidence = 0.5):
        self.mode = mode
        self.max_n_hands = max_n_hands
        self.min_detection_confidence = min_detection_confidence
        self.min_tracking_confidence = min_tracking_confidence

        # MODIFICATO: API Tasks al posto di mp.solutions.hands
        BaseOptions = mp.tasks.BaseOptions
        HandLandmarker = mp.tasks.vision.HandLandmarker
        HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
        VisionRunningMode = mp.tasks.vision.RunningMode

        modelPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task")
        # il vecchio "mode" (static_image_mode) diventa la scelta tra IMAGE e VIDEO
        runningMode = VisionRunningMode.IMAGE if self.mode else VisionRunningMode.VIDEO
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=modelPath),
            running_mode=runningMode,
            num_hands=self.max_n_hands,
            min_hand_detection_confidence=self.min_detection_confidence,
            min_tracking_confidence=self.min_tracking_confidence)
        self.hands = HandLandmarker.create_from_options(options)
        # NUOVO: lo ricordiamo per sapere quale metodo di detection chiamare
        self.lastTimestamp = 0
        # (rimosso mpDraw: disegniamo con OpenCV)

    def findHands(self, img, draw = True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        # NUOVO: conversione in mp.Image
        mpImage = mp.Image(image_format=mp.ImageFormat.SRGB, data=imgRGB)
        # MODIFICATO: process() -> detect() oppure detect_for_video()
        if self.mode:
            self.results = self.hands.detect(mpImage)
        else:
            timestamp_ms = int(time.time() * 1000)
            # il timestamp deve essere strettamente crescente
            if timestamp_ms <= self.lastTimestamp:
                timestamp_ms = self.lastTimestamp + 1
            self.lastTimestamp = timestamp_ms
            self.results = self.hands.detect_for_video(mpImage, timestamp_ms)
            #we need to know if sth is detected
        # MODIFICATO: multi_hand_landmarks -> hand_landmarks
        if self.results.hand_landmarks:
           for handLandmarks in self.results.hand_landmarks:
                if draw:
                    # MODIFICATO: disegno a mano al posto di mpDraw.draw_landmarks
                    height, width, channels = img.shape
                    points = [(int(lm.x*width), int(lm.y*height)) for lm in handLandmarks]
                    for start, end in self.HAND_CONNECTIONS:
                        cv2.line(img, points[start], points[end], (0, 255, 0), 2)
                    for p in points:
                        cv2.circle(img, p, 4, (0, 0, 255), cv2.FILLED)
        return img

    def findPosition(self, img, handNum=0, draw = True):
        #we are gonna return a list that has all the landmark positions
        landmarkList = []
        # MODIFICATO: multi_hand_landmarks -> hand_landmarks
        if self.results.hand_landmarks:
            #lets say i want infos just about one hand in particular
            myHand = self.results.hand_landmarks[handNum]
            # MODIFICATO: myHand e' gia' la lista dei punti (prima era myHand.landmark)
            for id, landmark in enumerate(myHand):
            #for each index i have a specific part of the landmark
            # print(id, landmark) #and you would see that each id has the coordinate of its own landmark point
            # but the position is in decimal places, so they are giving the ratio of the image, so we need to get the pixels
                height, width, channels = img.shape
                cx, cy = int(landmark.x*width) , int(landmark.y*height)
                # print(id, cx, cy)
                landmarkList.append([id, cx, cy])
                if draw:
                    cv2.circle(img, (cx, cy), 25, (255, 0, 255), cv2.FILLED)
        return landmarkList
    
def main():
    pTime = 0
    cTime = 0
    cap = cv2.VideoCapture(0)

    detector = handDetector()

    while True:
        success, img = cap.read()
        img = detector.findHands(img)

        lmlist = detector.findPosition(img)
        if len(lmlist) != 0:
            print(lmlist[0]) #gives us the list of only idx 0
        
        cTime = time.time()
        fps = 1/(cTime-pTime)
        pTime = cTime


        cv2.putText(img, str(int(fps)), (10,70), cv2.FONT_HERSHEY_PLAIN, 3,  (255, 0, 255), 3)

        cv2.imshow("Image", img)
        #in this case i configured as esc to exit webcam
        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
    # NUOVO: pulizia finale
    detector.hands.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
