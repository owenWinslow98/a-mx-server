import cv2
from globalState import sleep_hold, getRoundNumber, sleep_soft_fight, tap_conversation, getImg, getmcp,getOcrEngine,squre_tap,sleep_for_next_conversation, sleep_normal
from imshowTool import imgToolInit,imshowV2
from helper import save_image,getPosByWord
from imgHelper import findsingleTaskTag, findBagFlag, findZhongkuiAvatar, findActGUI, findFashuIcon,findQuickEyes, hasConversationClose, hasAutoFightIcon

from enum import Enum
mcp = getmcp()
imgToolInit()
engine = getOcrEngine()
isZhongkuiTalk = findZhongkuiAvatar()

class STATE(Enum):
    FIGHTING = 1
    FIGHTING_FINISH = 2
    ON_THE_WAY_HAVE = 3
    ON_THE_WAY_FIGHT = 4
    STAR_TASK = 5
    GO_TO_KILL = 6


def getZhongkuiTaskWork():
    retryCount = 0
    while(retryCount < 5):
        img  = getImg()
        if isZhongkuiTalk(img):
            result = engine(img)
            pos = getPosByWord(result, "请选择要做的事：")
            if(pos is None):
                tap_conversation()
                return
            else:
                squre_tap(pos[0]-23, pos[1]+33, pos[0]+54, pos[1]+56)
                sleep_hold()
        retryCount +=1
        sleep_hold()

def hasGoZhongkuiTip(img):
    x1,y1,x2,y2 = 255,7,640,390
    roi = img[y1:y2, x1:x2]
    result = engine(roi)
    pos = getPosByWord(result, "少侠，我们这就前往地府",mode = "startswith")
    if not pos:
        return False
    return True

def retryWork(callback):
    retryCount = 0
    while(retryCount < 5):
        if callback():
            return True
        retryCount +=1
        sleep_for_next_conversation()
    return False


def clickZGBtn():
    x1,y1,x2,y2 = 286, 92, 737,299
    retryCount = 0
    while(retryCount < 5):
        img = getImg()
        roi = img[y1:y2, x1:x2]
        result = engine(roi)
        pos = getPosByWord(result, "钟馗捉鬼")
        if not pos:
            squre_tap(620, 56, 711, 85)
            sleep_for_next_conversation()
        else:
            pos = (pos[0] + 286, pos[1] + 92)
            # join btn
            innerCount = 0
            while(innerCount < 5):
                squre_tap(pos[0]+84, pos[1]-11, pos[0]+129, pos[1]+10)
                sleep_for_next_conversation()
                has_tips = retryWork(lambda: hasGoZhongkuiTip(getImg()))
                if has_tips:
                    return True
                innerCount +=1
            break
        retryCount += 1
    print("clickZGBtn: go wrong")
    return False

def getZGTaskPos():
    img = getImg()
    x1,y1,x2,y2 = 698, 107, 829, 286
    roi = img[y1:y2, x1:x2]
    result = engine(roi)
    pos = getPosByWord(result, "捉鬼")
    if not pos:
        return None
    else:
        pos = (pos[0] + 698, pos[1] + 107)
        return pos
    # 大鬼 - “鬼王

def clickEyesWork():
    def checkHaveEyes(img):
        pos = getQuickEyes(img)
        if not pos:
            return False
        return True
    img = None
    eyes_pos = None
    while(not eyes_pos):
        eyes_pos = getQuickEyes(getImg())
        if not eyes_pos:
            squre_tap(713,363, 742, 392)
            sleep_for_next_conversation()
            retryWork(checkHaveEyes)
        else:
            squre_tap(*eyes_pos)
            sleep_for_next_conversation()

def is_in_fight(img):
    roi = img[0:36,407:488]
    result = engine(roi)
    roundIdx = getRoundNumber(result)
    if not roundIdx:
        if hasAutoFightIcon(img):
            squre_tap(838, 354, 877, 393)
            return True
        return False
    return True

def checkDailyActTag():
    img = getImg()
    if not hasActGUI(img):
        squre_tap(256,9, 289, 42)
        sleep_for_next_conversation()
        img = getImg()
    
    if not hasDailyTaskFlag(img):
        squre_tap(172, 90, 269, 113)
        sleep_hold()
    
hasActGUI = findActGUI()
hasFashuIcon = findFashuIcon()
getQuickEyes = findQuickEyes()
hasOpenedBag = findBagFlag()
hasDailyTaskFlag = findsingleTaskTag()
if __name__ == "__main__":

    # check double time > 60
    # check sheyaoxaing > 60
    # check qizi > 100
    # check feixingfu > 30
    # check bag empty > 4
    # check eyes > 20

    checkDailyActTag()
    tasksCount = 20
    CURRENT_STATE = STATE.STAR_TASK
    while(tasksCount > 0):
        img = None
        if CURRENT_STATE == STATE.STAR_TASK:
            print("STATE.STAR_TASK")
            retryCount = 0
            while(retryCount < 5):
                img = getImg()
                if not hasActGUI(img):
                    squre_tap(256,9, 289, 42)
                    sleep_hold()
                else:
                    result = clickZGBtn()
                    if result:
                        CURRENT_STATE = STATE.ON_THE_WAY_HAVE
                        break
                    print("STATE.STAR_TASK: go wrong")
                sleep_hold()
                retryCount+=1

        if CURRENT_STATE == STATE.ON_THE_WAY_HAVE:
            print("STATE.ON_THE_WAY_HAVE")
            while(True):
                img = getImg()
                if isZhongkuiTalk(img):
                    getZhongkuiTaskWork()
                    # check actGUI
                    sleep_for_next_conversation()
                    img = getImg()
                    if hasActGUI(img):
                        squre_tap(724,18, 751, 43)
                        sleep_for_next_conversation()
                        result = retryWork(lambda: not hasActGUI(getImg()))
                        if not result:
                            squre_tap(724,18, 751, 43)
                            sleep_for_next_conversation()
                        CURRENT_STATE = STATE.GO_TO_KILL
                        break
                sleep_normal() 
        if CURRENT_STATE == STATE.GO_TO_KILL:
            print("STATE.GO_TO_KILL")
            while(True):
                clickEyesWork()
                sleep_hold()
                # click tasklist
                pos = None
                retryCount = 0
                while(not pos and retryCount < 5):
                    pos = getZGTaskPos()
                    retryCount +=1
                    sleep_hold()
                if(pos is None):
                    print("GO WRONG")
                squre_tap(pos[0]-2, pos[1]+1, pos[0]+93, pos[1]+46)
                sleep_for_next_conversation()
                result = retryWork(lambda: hasOpenedBag(getImg()))
                if not result:
                    squre_tap(pos[0]-2, pos[1]+1, pos[0]+93, pos[1]+46)
                    sleep_for_next_conversation()
                CURRENT_STATE = STATE.ON_THE_WAY_FIGHT
                break

        if CURRENT_STATE == STATE.ON_THE_WAY_FIGHT:
            print("STATE.ON_THE_WAY_FIGHT")
            while(True):
                img = getImg()
                if hasConversationClose(img):
                    result = engine(img)
                    pos = getPosByWord(result, "废话少说", mode="startswith")
                    if not pos:
                        sleep_normal()
                    else:
                        squre_tap(pos[0]-73, pos[1]-16, pos[0]+80, pos[1]+15)
                        sleep_normal()
                        result = retryWork(lambda: is_in_fight(getImg()))
                        CURRENT_STATE = STATE.FIGHTING
                        if not result:
                            print("STATE.ON_THE_WAY_FIGHT: start fight fail")
                        break
                sleep_normal()

        if CURRENT_STATE == STATE.FIGHTING:
            print("STATE.FIGHTING")
            while(True):
                if not is_in_fight(getImg()):
                    CURRENT_STATE = STATE.STAR_TASK
                    tasksCount -=1
                    break
                sleep_soft_fight()
    
        sleep_soft_fight()


