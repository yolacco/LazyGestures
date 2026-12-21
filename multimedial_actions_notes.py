import cv2
import math
import time
import ctypes
from pynput.keyboard import Controller, Key
import hand_tracking_module as htm
from fingers_modess import fingersExtended
#this is customizable but i think this is a good balance
holdTime = 0.4      #amount of time to confirm
cooldown = 1.0      #how much time need to be waited between two consecutive comms
pointThr = 0.6      #how much the tip of the finger(index) needs to be rotated horizontally to actually start counting


#just a dict to get comms way easier than calling each time. Remember we are lazy
keyboard = Controller()

keys = {"play_pause": Key.media_play_pause,
        "next": Key.media_next,
        "previous": Key.media_previous}


#this is one of the crucial steps, this is smth that i didnt know how to do but claude find this default pre built method and 
#is actually the things that gets us where the cursor is. And this is useful when maybe you want to stop on youtube but you have lets
#say spotify open in the background. Windows and this program would give right first to spotify rather than youtube. But you wanted to 
#start/stop/skip YOUTUBE!!!! how to solve? lets just see where the cursor is pointing. If its pointing to something that we know can reproduce
#videos/audios lets give first the right to it. Otherwise let windows decide
user32 = ctypes.windll.user32 if hasattr(ctypes, "windll") else None
class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
def windowUnderCursor():
    if user32 is None:
        return None, ""
    pt = POINT()
    user32.GetCursorPos(ctypes.byref(pt))#this writees in pt where the mouse is located on the screen
    hwnd = user32.WindowFromPoint(pt)#this just gets which windows is located at that point. It could also be an inner sub-window (a chrome page for example is composed by little windows(departments) under it)
    hwnd = user32.GetAncestor(hwnd, 2)#we get simply the root of all these sub windows. So the main page. The index 2 is the one used in this comm to get the GA ROOT
    length = user32.GetWindowTextLengthW(hwnd)#tells how long is the title
    buf = ctypes.create_unicode_buffer(length + 1)#creates and allocates a memory space for the length (+1)
    user32.GetWindowTextW(hwnd, buf, length + 1)#copies the title in the buffer
    return hwnd, buf.value #buf.value transforms it into simple string

#so know we are just adapting each music or content reproducer with its shortcut, windows automatically searches for music so no need to add
#a key value for spotify, and for now we just want to add snippets in case youtube is open
#obviously for each key we also connect a value for its actually comm
siteKeys = {
    "youtube": {"play_pause": "k", "next": ("shift", "n"), "previous": ("alt", "left")},
}
modifiers = {"shift": Key.shift, "alt": Key.alt, "ctrl": Key.ctrl, "left": Key.left, "right": Key.right}

#this is the function that receives the key and sends the command associated with the value
def sendCommand(pose):
    hwnd, title = windowUnderCursor() # as we said this gets the title and the window of the cursor
    for site, mapping in siteKeys.items(): #obviously for now there is only youtube
        if site in title.lower():#if the title of the site has the key word "youtube" in it we know that we should operate on that
            user32.SetForegroundWindow(hwnd) #gives priority to that window if recognized
            time.sleep(0.05) #claude added this in order to give time to windows to actually give the window priority and adapt to the change ig
            combo = mapping[pose] #this just gets the actual command associated with the pose
            if isinstance(combo, tuple):# if its a combination,  that we set as a tuple, we just say that we need to press both at the same time
                mod, last = modifiers[combo[0]], modifiers.get(combo[1], combo[1]) #this is a line that we actually use just for keys that are general. For yt for example we need k as a shortcut that is no important or usual snippet, so here we just say: hey is this a well known snippet? if so we get its key, otherwise we just mantain it as it is trusting that it is a normal key on the keyboard
                with keyboard.pressed(mod): #actually press both
                    keyboard.tap(last)
            else:
                keyboard.tap(combo) #if its not a "combo" we just press the single button. And we could also do a check here, but in this case is useless. Above i just added it because of one snippet that required alt left. But yeah we could also add a check here. I just dont want to do it because I AM LAZYYYYY
            return f"{pose} -> {site}" #this is useless interface info
    #if the site that we recognize is not well know we just let windows decide
    keyboard.tap(keys[pose])                               
    return f"{pose} -> system"

#this actually gets the list of how many fingers are up and based on that we decide what to do
def detectPose(lmList):
    fingers = fingersExtended(lmList)#gets the list of how many fingers are up
    if sum(fingers) == 4:#open hand
        return "play_pause"

    if fingers == [1, 0, 0, 0]:#this just looks at the index, if it is up: then we compute the calculations below.This is fully customizable tho, if you want to select another finger, just change the index that goes to 1 and set others to 0 or if you want more than one index to count just add 1s and so on.
        #similar to always this is the distance between the wrist and the bottom of the middle finger. It is our reference unit for measurements
        handSize = math.hypot(lmList[9][1] - lmList[0][1], lmList[9][2] - lmList[0][2])
        dx = (lmList[8][1] - lmList[5][1]) / handSize #horizontal difference between the base of the index and its tip, easy peasy, if it is positive we mean right, otherwise left. The minimum distance to take the action is set to the constants above
        if dx > pointThr:
            return "next"
        if dx < -pointThr:
            return "previous"

    return None


def main():
    #as always its the cam and the module for hand tracking as always, if you need to recheck and understand that go to yt video linked on the readme i think
    cap = cv2.VideoCapture(0)
    detector = htm.handDetector(min_detection_confidence=0.75)
#now we set the variables that the loop must remember between two frames
    candidate = None #the pose we are mantaining
    candidateStart = 0.0 #how much time is passing since we have put that pose
    armed = True #whenever we change pose, whatever movement it is we need a variable to reset the status,if it is True is like it says: hey i am waiting for a gesture
    lastFired = 0.0 #when the last command was sent, i added this just for the cooldown, so that between two consecutive gestures we need to wait at least 1 sec
    lastAction = "" #just for typing, but imma remove this shit
    lastActionTime = 0.0 #same 

    while True:
        success, img = cap.read() #getting img as always
        if not success:
            break
        img = cv2.flip(img, 1)  #we need to flip so that the img is mirrored and it actually does what we do with our hands.
        img = detector.findHands(img)
        lmList = detector.findPosition(img, draw=False) #for landmarks list

        now = time.time() #the actual instant of time
        pose = detectPose(lmList) if len(lmList) != 0 else None#if there is no hand then there is no pose: genius!
    #crucial part
        if pose != candidate:#means we are actually doing a pose and its different from the previous
            candidate = pose #saves in the variable that will do the check for next cycle
            candidateStart = now #measurement start from 0
            armed = True #only changing pose or not having a hand showing is the only way to change the gesture and actually send a signal
        
        #if the pose remains the same as before, so you are maintaining the same pose. And you are doing a recognized gesture, means that you already shot your signal, and now-candidateStart is compared to the holdTime to see if the treshold is being overtaken. And lastly if the now-lastFired is at least above the cooldown (arbitary)
        elif pose is not None and armed and now - candidateStart >= holdTime and now - lastFired >= cooldown:
            lastAction = sendCommand(pose) #we can confrm the comm  
            armed = False #we shot our signal so we put to False the "armed" variable
            lastFired = now #counting for cooldown
            lastActionTime = now #useless, just to show in the interface

        #drawing part and interface
        cv2.putText(img, f'pose: {pose}', (20, 50), cv2.FONT_HERSHEY_PLAIN, 1, (0, 0, 255), 1)
        if pose is not None and armed:
            progress = min((now - candidateStart) / holdTime, 1.0)
            cv2.rectangle(img, (20, 70), (20 + int(200 * progress), 90), (255, 0, 0), cv2.FILLED)
            cv2.rectangle(img, (20, 70), (220, 90), (255, 0, 0), 2)
        if now - lastActionTime < 1.5 and lastAction != "":
            cv2.putText(img, f'sent: {lastAction}', (20, 140), cv2.FONT_HERSHEY_PLAIN, 1, (0, 255, 0), 1)

        cv2.imshow("Image", img)
        key = cv2.waitKey(1) & 0xFF #esc as always to quit
        if key == 27:
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()