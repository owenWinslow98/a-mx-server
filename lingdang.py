import cv2
from enum import Enum
from imshowTool import imgToolInit,imshowV2
from globalState import  sleep_soft_fight, sleep_normal, is_in_fight, sendQuickTap, sendTap, squre_tap, getmcp, getOcrEngine, getImg, sleep_for_next_conversation, getTalkBoxNPCnames,sleep_hold
from helper import getPosByWord, posMapping
from imgHelper import SqureBtn, hasConversationClose, findBagFlag, getROI, getGamePosFromResult,findJulingTie, findxunyaoguchong
import random
from libs.FatigueSystem import FatigueSystem
import time
hasOpenedBag = findBagFlag()
mcp = getmcp()
imgToolInit()
engine = getOcrEngine()
fs = FatigueSystem()


def tap_conversation():
    squ = SqureBtn(486, 325,745, 386)
    randompos = squ.pos()
    mapedresult = posMapping(randompos[0],randompos[1])
    sendTap(mapedresult[0], mapedresult[1])

def get_point_jitter(point):
    """
    对点进行抖动偏移
    :param point: 原始点，如 (0, 0) 或 [0, 0]
    :return: 新的点 (x, y)，x 轴偏移 2~15，y 轴偏移 0~8
    """
    x, y = point

    # x 轴：偏移 2 ~ 15
    offset_x = random.randint(4, 15)

    # y 轴：偏移 0 ~ 8
    offset_y = random.randint(-2, 8)

    return (x + offset_x, y + offset_y)

def double_tap_conversation():
    squ = SqureBtn(486, 325,745, 386)
    randompos = squ.pos()

    if fs.chance(0.85):
        sendQuickTap(randompos[0], randompos[1])
        time.sleep(random.uniform(0.15, 0.23))
        secondPos = get_point_jitter(randompos)
        sendQuickTap(secondPos[0], secondPos[1])
    else:
        sendTap(randompos[0], randompos[1])
        time.sleep(random.uniform(0.35, 0.44))
        randompos = squ.pos()
        sendTap(randompos[0], randompos[1])


def retryWork(callback):
    retryCount = 0
    while(retryCount < 5):
        if callback():
            return True
        retryCount +=1
        sleep_hold()
    return False




class STATE(Enum):
    FIGHTING = 1
    FIGHTING_FINISH = 2
    ON_THE_WAY_FIGHT = 4
    HAS_TASK = 6
    START = 5
hasJulingtie = findJulingTie()
hasxunyaoguchong = findxunyaoguchong()

if __name__ == "__main__":
    #check sheyaoxiang>120
    #check feixingfu>60
    #check qizi>100
    # 已经领取任务
    # 背包空格 > 10
    CUR_STATE = STATE.HAS_TASK
    while(True):
        if CUR_STATE == STATE.HAS_TASK:
            while(True):
                retryCount = 0
                pos = None
                while(retryCount < 5):
                    x1,y1,x2,y2 = 698, 107, 829, 286
                    img = getImg()
                    roi = img[y1:y2, x1:x2]
                    result = engine(roi)
                    pos = getPosByWord(result, "降妖伏魔")
                    if pos:
                        pos = (pos[0]+ 698, pos[1] + 107)
                        break
                    retryCount +=1
                    sleep_hold()

                if not pos:
                    print("STATE.HAS_TASK: no task")
                    break
            
            squre_tap(pos[0]-19, pos[1]+1, pos[0]+86, pos[1]+46)
            sleep_for_next_conversation()
            # 检查有没有1.打开背包 2.keepMoving 3.对话框 4.道具使用框 有直接跳转到ON_THE_WAY_FIGHT
            last_person_pos = None
            diff_pos_count = 0
            while(True):
                img = getImg()
                if hasOpenedBag(img) or hasConversationClose(img) or hasJulingtie(img) or hasOpenedBag(img):
                    CUR_STATE = STATE.ON_THE_WAY_FIGHT
                    break

                roi = getROI(100, 10, 200 , 50, img)
                result = engine(roi)
                curGamePos = getGamePosFromResult(result)
                if not curGamePos:
                    print("STATE.HAS_TASK: actions wrong")
                    break

                if last_person_pos is None:
                    last_person_pos = curGamePos
                elif last_person_pos != curGamePos:
                    diff_pos_count += 1

                if diff_pos_count >= 3:
                    CUR_STATE = STATE.ON_THE_WAY_FIGHT
                    break

        if CUR_STATE == STATE.ON_THE_WAY_FIGHT:
            while(True):
                img = getImg()
                if hasConversationClose(img):
                    # fight btn
                    names = getTalkBoxNPCnames(img)
                    target_arr = ["怯弱妖","巧智魔","梦魔魔","迷幻妖"]
                    if names:
                        has_target = any(t.startswith(tuple(target_arr)) for t in names)
                        result = engine(img)
                        pos = getPosByWord(result, "请选择要做的事：")
                        if not pos:
                            while(True):
                                double_tap_conversation()
                                sleep_hold()
                                img = getImg()
                                if not hasConversationClose(img):
                                    CUR_STATE = STATE.HAS_TASK
                                    break
                        else:
                            squre_tap(pos[0]-23, pos[1]+33, pos[0]+54, pos[1]+56)
                            sleep_hold()
                            if hasConversationClose(img):
                                tap_conversation()
                            sleep_hold()
                            result = retryWork(lambda: is_in_fight(getImg()))
                            if result:
                                CUR_STATE = STATE.FIGHTING
                                break
                            else:
                                print("STATE.ON_THE_WAY_FIGHT: start fight fail")

                    # if names
                elif hasJulingtie(img):
                    # 梦魇魔
                    sleep_hold()
                    def click_julingtie_item():
                        squre_tap(785, 320, 836, 339)
                        sleep_hold()
                        return not hasJulingtie(getImg())
                    result = retryWork(lambda: click_julingtie_item())
                    if result:
                        if hasConversationClose(img):
                            tap_conversation()
                        time.sleep(random.uniform(5.7, 8.5))
                        CUR_STATE = STATE.HAS_TASK
                        break
                elif hasxunyaoguchong(img):
                    sleep_hold()
                    def click_xunguyaochong_item():
                        squre_tap(785, 320, 836, 339)
                        sleep_hold()
                        return not hasxunyaoguchong(getImg())
                    result = retryWork(lambda: click_xunguyaochong_item())
                    if result:
                        if hasConversationClose(img):
                            tap_conversation()
                            sleep_hold()
                        CUR_STATE = STATE.HAS_TASK
                        break
                sleep_normal()

        if CUR_STATE == STATE.FIGHTING:
            print("STATE.FIGHTING")
            while(True):
                if not is_in_fight(getImg()):
                    retryCount = 0
                    while(True):
                        img = getImg()
                        if hasConversationClose(img):
                            result = engine(img)
                            pos = getPosByWord(result, "请选择要做的事：")
                            squre_tap(pos[0]-23, pos[1]+33, pos[0]+54, pos[1]+56)
                            sleep_hold()
                            tap_conversation()
                            CUR_STATE = STATE.HAS_TASK
                            break

                        if(retryCount > 5):
                            print("STATE.FIGHTING: wrong end")
                            break
                        retryCount += 1
                        sleep_for_next_conversation()

                if CUR_STATE == STATE.HAS_TASK:
                    break
                sleep_soft_fight()
                    
                    



            



