import math

#this is the most useful function for our project, this is our mode switcher based off how many and which fingers are up, or if we show the fist
#we say that we maybe reset everything to the "home" status
def fingersExtended(lmList, margin=1.0):
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    wx, wy = lmList[0][1], lmList[0][2]
    result = []
    for tip, pip in zip(tips, pips):
        dTip = math.hypot(lmList[tip][1] - wx, lmList[tip][2] - wy)
        dPip = math.hypot(lmList[pip][1] - wx, lmList[pip][2] - wy)
        result.append(1 if dTip > dPip * margin else 0)
    return result