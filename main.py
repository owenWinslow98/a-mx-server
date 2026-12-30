import cv2
from pathlib import Path
from datetime import datetime
import numpy as np
import time
import random
import schedule
from mcpapi import IOSMCP
from rapidocr import RapidOCR
from helper import save_image, is_pure_black, mcp_result_to_bgr,getPosByWord,getTapParam,posMapping,screenABPosByGamepersonPos,getPosByWordArr,divideNumbers
from imshowTool import mouse_callback, imgToolInit,imshowV2
from imgHelper import CircleBtn, SqureBtn,getGamePersonPos, hasConversationClose, hasShoppingItemSelected
from scriptList import retractNav

# 4656
REFRESH_TIME = "48:06"
minute_part, second_part = REFRESH_TIME.split(":")
engine = RapidOCR(
    params={
        "Global.log_level": "error",  # 屏蔽 [INFO] 和 [WARNING]
        "Global.use_cls": False,      # 你已经手动旋转过，顺便省掉加载 cls 模型
    }
)# 首次运行自动下载默认模型并缓存

mcp = IOSMCP("http://192.168.1.149:8090")

imgToolInit()

def sendTap(x, y):
    params = getTapParam()
    return mcp.tap_screen(x, y, params[0], params[1])

def getImg():
    return cv2.rotate(mcp_result_to_bgr(mcp.screenshot()), cv2.ROTATE_90_COUNTERCLOCKWISE)

def getImgEx():
    return cv2.rotate(mcp_result_to_bgr(mcp.screenshotEx()), cv2.ROTATE_90_COUNTERCLOCKWISE)

def drawRedSqure(x1,y1,x2,y2,curImg):
    return cv2.rectangle(curImg, (x1, y1), (x2, y2), (0, 0, 255), 2)

def drawRedCircle(cx, cy, curImg):
    return cv2.circle(curImg, (cx, cy), 5, (0, 0, 255), 2)

def sleep_quick():
    time.sleep(random.uniform(0.03, 0.07))

def sleep_hold():
    time.sleep(random.uniform(0.17, 0.35))

def sleep_for_next_conversation():
    time.sleep(random.uniform(0.35, 0.57))

def wait_until(minute, second):
    """等到当前小时（或下一个小时）的指定分:秒"""
    now = datetime.now()
    target = now.replace(minute=minute, second=second, microsecond=0)
    while True:
        remain = (target - datetime.now()).total_seconds()
        if remain <= 0:
            break
        time.sleep(min(remain, 1))

def squre_tap(x1,y1, x2,y2):
    squ = SqureBtn(x1,y1,x2,y2)
    randompos = squ.pos()
    mapedresult = posMapping(randompos[0],randompos[1])
    sendTap(mapedresult[0], mapedresult[1])

def tap_conversation():
    squ = SqureBtn(486, 325,745, 386)
    randompos = squ.pos()
    mapedresult = posMapping(randompos[0],randompos[1])
    sendTap(mapedresult[0], mapedresult[1])

def clickShoppingMan():
    img = getImg()
    personGamePos = getGamePersonPos(img, engine)
    npcAbPos = screenABPosByGamepersonPos(personGamePos[0],personGamePos[1],199, 160)
    squre_tap(npcAbPos[0] -13, npcAbPos[1] - 44,npcAbPos[0] + 12, npcAbPos[1] - 1)

def repeatInput(str, KEYBOARD_LIST):
    count = len(str)
    digit = int(str[0])
    posSqure = KEYBOARD_LIST[digit]
    repeat_duration = random.uniform(0.15, 0.19)
    while(count > 0):
        count = count - 1
        squre_tap(*posSqure)
        time.sleep(repeat_duration)

def unlock_work(psw = "111215"):
    img = None
    has_unlock_box = False
    pos = None
    retryCount = 0
    while(not has_unlock_box):
        retryCount += 1
        img = getImg()
        result = engine(img)
        pos = getPosByWord(result, "请点击输入物品锁密码：")
        if pos:
            has_unlock_box = True
        sleep_hold()
        if retryCount > 8:
            print("not unlock box")
            return
    # choose digit input 
    squre_tap(pos[0]+454, pos[1]+186, pos[0]+541, pos[1]+219)
    sleep_hold()
    KEYBOARD_1 = (pos[0]-7, pos[1]+132, pos[0]+98, pos[1]+171)
    KEYBOARD_2 = (pos[0]+159, pos[1]+130, pos[0]+260, pos[1]+169)
    KEYBOARD_3 = (pos[0]+311, pos[1]+130, pos[0]+418, pos[1]+169)
    KEYBOARD_4 = (pos[0]-14, pos[1]+184, pos[0]+103, pos[1]+223)
    KEYBOARD_5 = (pos[0]+144, pos[1]+184, pos[0]+265, pos[1]+223)
    KEYBOARD_6 = (pos[0]+301, pos[1]+184, pos[0]+422, pos[1]+223)
    KEYBOARD_7 = (pos[0]-2, pos[1]+238, pos[0]+107, pos[1]+277)
    KEYBOARD_8 = (pos[0]+149, pos[1]+239, pos[0]+256, pos[1]+276)
    KEYBOARD_9 = (pos[0]+300, pos[1]+240, pos[0]+419, pos[1]+277)
    KEYBOARD_0 = (pos[0]+147, pos[1]+291, pos[0]+266, pos[1]+328)

    KEYBOARD_LIST = [KEYBOARD_0, KEYBOARD_1,KEYBOARD_2,KEYBOARD_3,
                     KEYBOARD_4, KEYBOARD_5,KEYBOARD_6,KEYBOARD_7,
                     KEYBOARD_8,KEYBOARD_9]
    
    numberGroup = divideNumbers(psw)
    for item in numberGroup:
        repeatInput(item, KEYBOARD_LIST)
        time.sleep(random.uniform(0.25, 0.37))

    # tap ack
    squre_tap(pos[0]+562, pos[1]+184,pos[0]+617, pos[1]+285)
    sleep_for_next_conversation()
    #repeat. click man
    fubenshoppingWork()

def fubenshoppingWork():
    img = None
    result = None
    clickShoppingMan()
    # predict conversation1
    has_conversation = False
    retrycount = 0
    while(not has_conversation):
        img = getImg()
        has_conversation = hasConversationClose(img)
        time.sleep(0.5)
        retrycount += 1
        if retrycount > 6:
            clickShoppingMan()
            retrycount = 0

    squre_tap(616, 260, 735, 271)
    sleep_for_next_conversation()

    # if have unlock operation
    img = getImg()
    result = engine(img)
    pos = getPosByWord(result, "前往解锁界面")
    if pos:
        pos = getPosByWord(result, "请选择要做的事：")
        squre_tap(pos[0]-23, pos[1]+33, pos[0]+54, pos[1]+56)
        sleep_for_next_conversation()
        return unlock_work("111215")

    # predict conversation2
    pos = None
    while(not pos):
        img = getImg()
        result = engine(img)
        pos = getPosByWord(result,"我要拿物品奖励")
        sleep_for_next_conversation()
    # ready to shopping at seconds
    wait_until(int(minute_part), int(second_part))
    squre_tap(pos[0]-51, pos[1]-15,pos[0]+88, pos[1]+14)
    sleep_for_next_conversation()

    # predict shoppingList
    pos = None
    while(not pos):
        img = getImg()
        roi_img = img[28:373, 198: 503]
        result = engine(roi_img)
        pos = getPosByWord(result, "切换图标模式")
        sleep_for_next_conversation()

    wanted_item_list = ["炼妖石","奇境画卷","太虚之匙"]
    posList = getPosByWordArr(result, wanted_item_list, anchor = "topleft")
    if not posList:
        print("no shopping item")
        time.sleep(random.uniform(1.75, 3.75))
        squre_tap(673, 25, 698, 50)
        return
    posList = [(x + 198, y + 28) for x, y in posList]

    has_conversation = False
    shoppingListIndex = 0

    while(not has_conversation):
        item = posList[shoppingListIndex % len(posList)]
        squre_tap(item[0]-39,item[1] + 4, item[0]+78, item[1]+35)
        sleep_hold()
        img = getImg()
        roi = img[58:97, 556:675]
        result = engine(roi)
        is_wanted_item_list = getPosByWordArr(result, wanted_item_list)
        if not is_wanted_item_list:
            print("selected wrong item")
            break
        #buy btn
        squre_tap(546, 351, 663, 378)
        sleep_hold()
        img = getImg()
        has_conversation = hasConversationClose(img)
        shoppingListIndex += 1
    time.sleep(random.uniform(2, 4))
    img = getImg()
    if hasConversationClose(img):
        tap_conversation()
    # close shoppingList
    time.sleep(random.uniform(1, 2.4))
    squre_tap(673, 25, 698, 50)

def my_task():
    print(f"start shopping at:{datetime.now()}")
    time.sleep(random.randint(2,8))
    fubenshoppingWork()

schedule.every().hour.at(f":{int(minute_part) - 1}").do(my_task)
if __name__ == "__main__":
    while True:
        schedule.run_pending()
        time.sleep(1)
