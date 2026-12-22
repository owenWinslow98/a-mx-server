import cv2
from pathlib import Path
from datetime import datetime
import numpy as np
import time
from mcpapi import IOSMCP
from rapidocr import RapidOCR
from helper import save_image, is_pure_black, mcp_result_to_bgr,getPosByWord,getTapParam,posMapping
engine = RapidOCR(
    params={
        "Global.log_level": "error",  # 屏蔽 [INFO] 和 [WARNING]
        "Global.use_cls": False,      # 你已经手动旋转过，顺便省掉加载 cls 模型
    }
)# 首次运行自动下载默认模型并缓存

mcp = IOSMCP("http://192.168.1.253:8090")

def sendTap(x, y):
    params = getTapParam()
    return mcp.tap_screen(x, y, params[0], params[1])

def getImg():
    return mcp_result_to_bgr(mcp.screenshot())

def mouse_callback(event, x, y, flags, param):
    global drawing, start_pt, img
    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_pt = (x, y)
    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        temp = img.copy()
        cv2.rectangle(temp, start_pt, (x, y), (0, 255, 0), 2)
        cv2.imshow("Editor", temp)
    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        cv2.rectangle(img, start_pt, (x, y), (0, 255, 0), 2)
        cv2.imshow("Editor", img)
drawing = False
start_pt = None
print(cv2.getBuildInformation())
if __name__ == "__main__":
    curImg = getImg()
    if(is_pure_black(curImg)):
        mcp.wake_and_home()
        time.sleep(1)

    rotated = cv2.rotate(curImg, cv2.ROTATE_90_COUNTERCLOCKWISE)

    result = engine(rotated)
    pos = getPosByWord(result, "指引")
    mappos = posMapping(pos[0], pos[1])
    # sendTap(mappos[0], mappos[1])
    cv2.circle(rotated, (int(pos[0]), int(pos[1])), radius=3, color=(0, 0, 255), thickness=-1)
    save_image(rotated)

    cv2.namedWindow("Editor")
    cv2.setMouseCallback("Editor", mouse_callback)
    cv2.imshow("Editor", rotated)

    # cv2.imshow("cur", rotated)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
