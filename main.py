import cv2
from pathlib import Path
from datetime import datetime
import numpy as np
import time
import random
import schedule
from mcpapi import IOSMCP
from rapidocr import RapidOCR
from helper import save_image, is_pure_black, mcp_result_to_bgr,getPosByWord,getTapParam,posMapping,screenABPosByGamepersonPos,getPosByWordArr
from imshowTool import mouse_callback, imgToolInit,imshowV2
from imgHelper import CircleBtn, SqureBtn,getGamePersonPos, hasConversationClose, hasShoppingItemSelected
from scriptList import retractNav

# 4656
REFRESH_TIME = "44:35"
minute_part, second_part = REFRESH_TIME.split(":")
engine = RapidOCR(
    params={
        "Global.log_level": "error",  # 屏蔽 [INFO] 和 [WARNING]
        "Global.use_cls": False,      # 你已经手动旋转过，顺便省掉加载 cls 模型
    }
)# 首次运行自动下载默认模型并缓存

mcp = IOSMCP("http://192.168.1.253:8090")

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
    sleep_for_next_conversation()

    squre_tap(616, 260, 735, 271)
    sleep_for_next_conversation()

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

    posList = getPosByWordArr(result, ["炼妖石","奇境画卷","太虚之匙"], anchor = "topleft")
    if not posList:
        print("no shopping item")
        time.sleep(random.uniform(1.75, 3.75))
        squre_tap(673, 25, 698, 50)
        return
    posList = [(x + 198, y + 28) for x, y in posList]

    has_conversation = False
    shoppingListIndex = 0
    index = 0
    while(not has_conversation):
        item = posList[shoppingListIndex % len(posList)]
        squre_tap(item[0]-39,item[1] + 4, item[0]+78, item[1]+35)
        sleep_hold()
        if not hasShoppingItemSelected(getImg()):
            print("not selected")
            break
        #buy btn
        squre_tap(546, 351, 663, 378)
        sleep_hold()
        img = getImg()
        has_conversation = hasConversationClose(img)
        index += 1
    time.sleep(random.uniform(2, 4))
    tap_conversation()
    # close shoppingList
    time.sleep(random.uniform(1, 2.4))
    squre_tap(673, 25, 698, 50)

def my_task():
    print(f"start shopping at:{datetime.now()}")
    time.sleep(random.randint(2,8))
    fubenshoppingWork()

schedule.every().hour.at(f":{minute_part}").do(my_task)
if __name__ == "__main__":
    while True:
        schedule.run_pending()
        time.sleep(1)
