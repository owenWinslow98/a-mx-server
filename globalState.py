import cv2
from mcpapi import IOSMCP
from rapidocr import RapidOCR
from helper import mcp_result_to_bgr, posMapping, getTapParam, getQuickTapParam
from imgHelper import SqureBtn, getROI, hasAutoFightIcon
import time
import random
import re
engine = RapidOCR(
    params={
        "Global.log_level": "error",  # 屏蔽 [INFO] 和 [WARNING]
        "Global.use_cls": False,      # 你已经手动旋转过，顺便省掉加载 cls 模型
    }
)
mcp = IOSMCP("http://192.168.1.253:8090")

def getImg():
    return cv2.rotate(mcp_result_to_bgr(mcp.screenshot()), cv2.ROTATE_90_COUNTERCLOCKWISE)

def getmcp():
    return mcp

def getOcrEngine():
    return engine

def sendTap(x, y):
    params = getTapParam()
    return mcp.tap_screen(x, y, params[0], params[1])

def sendQuickTap(x,y):
    params = getQuickTapParam()
    return mcp.tap_screen(x, y, params[0], params[1])

def squre_tap(x1,y1, x2,y2):
    squ = SqureBtn(x1,y1,x2,y2)
    randompos = squ.pos()
    mapedresult = posMapping(randompos[0],randompos[1])
    sendTap(mapedresult[0], mapedresult[1])

def sleep_for_next_big_action():
    time.sleep(random.uniform(0.35, 0.83))

def sleep_for_next_conversation():
    time.sleep(random.uniform(0.35, 0.57))

def sleep_hold():
    time.sleep(random.uniform(0.17, 0.35))

def sleep_normal():
    time.sleep(random.uniform(1.7, 2.3))

def getRoundNumber(result):
    """
    从 RapidOCROutput 对象中提取“第X回合”的数字
    """
    if result is None:
        return None

    txts = getattr(result, "txts", None)
    if not txts:
        return None

    pattern = re.compile(r'第\s*(\d+)\s*回合')

    for text in txts:
        if not text:
            continue
        match = pattern.search(text)
        if match:
            return int(match.group(1))

    return None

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

def sleep_soft_fight():
    time.sleep(random.uniform(2.3, 3.8))

def tap_conversation():
    squ = SqureBtn(486, 325,745, 386)
    randompos = squ.pos()
    mapedresult = posMapping(randompos[0],randompos[1])
    sendTap(mapedresult[0], mapedresult[1])

def getTalkBoxNPCnames(img):
    x1,y1,x2,y2 = 90,270,228,300
    roi = getROI( x1,y1,x2,y2, img)
    result = engine(roi)
    return result.txts
