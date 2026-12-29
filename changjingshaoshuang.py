import cv2
import time
import random
from imshowTool import imgToolInit,imshowV2
from globalState import getImg, getmcp, getOcrEngine, squre_tap,sleep_for_next_big_action, sleep_for_next_conversation,sleep_hold, getRoundNumber,sleep_soft_fight
from imgHelper import drawRedSqure, getROI, getGamePosFromResult,getOpenedFlagPos,hasDoubleTime, hasAutoFightIcon
from helper import getPosByWord,save_image

mcp = getmcp()
engine = getOcrEngine()
imgToolInit()

def get_game_quadrant(pos, square):
    mid_w = square[0] / 2
    mid_h = square[1] / 2

    x = pos[0]
    y = pos[1]
    if(x > mid_w and y > mid_h):
        return 1
    elif(x > mid_w and y <= mid_h):
        return 2
    elif(x<= mid_w and y <= mid_h):
        return 3
    else:
        return 4


def sleep_grab_img_tick():
    time.sleep(random.uniform(0.8, 1.2))

def random_next_dir(dir1, dir2, dir3):
    if random.random() < 0.8:
        return dir1
    else:
        if random.random() < 0.5:
            return dir2
        else:
            return dir3

def is_in_fight(img):
    roi = img[0:36,407:488]
    result = engine(roi)
    roundIdx = getRoundNumber(result)
    if not roundIdx:
        return False
    return True


if __name__ == "__main__":
    has_double_exp_time = True
    while(has_double_exp_time):
        did_not_moved_ticks = 0
        last_game_pos = None
        img = None
        pos = (0,0)
        result = None
        while(did_not_moved_ticks < 3 or last_game_pos is None):
            img = None
            # in fight?
            is_in_fight_flag = True
            while(is_in_fight_flag):
                # check to move
                img = getImg()
                is_in_fight_flag = is_in_fight(img)
                if not is_in_fight_flag:
                    break
                if is_in_fight_flag and hasAutoFightIcon(img):
                    print("here")
                    squre_tap(838, 354, 877, 393)
                sleep_soft_fight()
                print("in fight")

            roi = getROI(100, 10, 200 , 50, img)
            result = engine(roi)
            curGamePos = getGamePosFromResult(result)
            if curGamePos == last_game_pos:
                did_not_moved_ticks +=1
            else:
                did_not_moved_ticks = 0
            last_game_pos = curGamePos

            sleep_grab_img_tick()
        print("move")
        # L1 SIZE 165 * 92 
        if not hasDoubleTime(img):
            has_double_exp_time = False
            break

        curGameScen = None
        next_dir = None
        if getPosByWord(result, "龙窟三",mode="startswith"):
            curGameScen = "L3"
        elif getPosByWord(result, "龙窟二",mode="startswith"):
            curGameScen = "L2"
        elif getPosByWord(result, "龙窟"):
            curGameScen = "L1"
            L1_L_TOP = (181, 102, 244, 163)
            L1_L_BOT = (173, 285, 224, 334)
            L1_R_TOP = (514, 76, 599, 159)  
            L1_R_BOT = (551, 272, 614, 331)
            dir = get_game_quadrant(curGamePos, (165, 92))
    
            if dir == 1:
                # 80% to 3 10% to 2 10% to4
                next_dir = random_next_dir(L1_L_BOT,L1_R_BOT, L1_L_TOP)
            elif dir == 2:
                next_dir = random_next_dir(L1_L_TOP,L1_L_BOT, L1_R_TOP)
            elif dir == 3:
                next_dir = random_next_dir(L1_R_TOP,L1_L_TOP, L1_R_BOT)
            else:
                next_dir = random_next_dir(L1_R_BOT,L1_L_BOT, L1_R_TOP)
    
        pos = None
        while(not pos):
            img = getImg()
            pos = getOpenedFlagPos(img)
            if not pos:
                squre_tap(74, 16, 167,43)
            sleep_for_next_conversation()
    
        sleep_for_next_big_action()
        squre_tap(*next_dir)
        sleep_for_next_conversation()
        # 进入战斗会关闭弹窗 但是为了找妖王这里要关掉地图
        pos = getOpenedFlagPos(img)
        while(pos is not None):
            if pos:
                squre_tap(pos[0]+82, pos[1]-210, pos[0]+109, pos[1]-183)
            sleep_for_next_conversation()
            img = getImg()
            pos = getOpenedFlagPos(img)
    sleep_grab_img_tick()