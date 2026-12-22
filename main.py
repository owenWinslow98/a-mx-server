import cv2
from pathlib import Path
from datetime import datetime
import numpy as np
import time
from mcpapi import IOSMCP
from rapidocr import RapidOCR
from helper import save_image, is_pure_black, mcp_result_to_bgr,getPosByWord,getTapParam,posMapping
from imshowTool import mouse_callback, imgToolInit,imshowV2
from imgHelper import CircleBtn, SqureBtn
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

if __name__ == "__main__":
    curImg = getImg()
    if(is_pure_black(curImg)):
        mcp.wake_and_home()
        time.sleep(1)

    curImg = cv2.rotate(curImg, cv2.ROTATE_90_COUNTERCLOCKWISE)

    result = engine(curImg)
    pos = getPosByWord(result, "指引")
    retractNavBtn = CircleBtn(pos[0] - 47, pos[1] - 13, 10)
    pos = retractNavBtn.pos()
    mappos = posMapping(pos[0], pos[1])
    sendTap(mappos[0], mappos[1])
    print(mappos)
    cv2.circle(curImg, (int(mappos[0]), int(mappos[1])), radius=3, color=(0, 0, 255), thickness=-1)
    save_image(curImg)
    imshowV2(curImg, pos)
    
