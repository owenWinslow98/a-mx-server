import cv2
from pathlib import Path
from datetime import datetime
import numpy as np
import time
from mcpapi import IOSMCP
from rapidocr import RapidOCR
from helper import save_image, is_pure_black, mcp_result_to_bgr,getPosByWord,getTapParam,posMapping,screenABPosByGamepersonPos
from imshowTool import mouse_callback, imgToolInit,imshowV2
from imgHelper import CircleBtn, SqureBtn,getGamePersonPos
from scriptList import retractNav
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
    return mcp_result_to_bgr(mcp.screenshot())

def getImgEx():
    return mcp_result_to_bgr(mcp.screenshot())

def drawRedSqure(x1,y1,x2,y2,curImg):
    return cv2.rectangle(curImg, (x1, y1), (x2, y2), (0, 0, 255), 2)

def drawRedCircle(cx, cy, curImg):
    return cv2.circle(curImg, (cx, cy), 5, (0, 0, 255), 2)
if __name__ == "__main__":
    curImg = getImgEx()
    if is_pure_black(curImg):
        mcp.wake_and_home()
        time.sleep(1)

    curImg = cv2.rotate(curImg, cv2.ROTATE_90_COUNTERCLOCKWISE)

    personGamePos = getGamePersonPos(curImg, engine)
    print(personGamePos)
    # fubenguanyuan npc 199 160
    npcAbPos = screenABPosByGamepersonPos(personGamePos[0],personGamePos[1],199, 160)
    print(npcAbPos)
    drawRedCircle(npcAbPos[0], npcAbPos[1], curImg)
    cv2.imshow("personPos", curImg)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    # imshowV2(curImg, (cx, cy))
    
