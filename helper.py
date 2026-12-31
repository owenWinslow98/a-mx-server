from pathlib import Path
from datetime import datetime
import cv2
import numpy as np
import base64
import random

ORIG_W = 414
ORIG_H = 896 

def is_pure_black(img: np.ndarray | None) -> bool:
    if img is None or img.size == 0:
        return True
    return not np.any(img)

def mcp_result_to_bgr(result) -> np.ndarray:
    # 1. 兼容字符串/JSON 或 dict 结构
    if isinstance(result, str):
        result = json.loads(result)

    data_b64 = None
    if isinstance(result, dict):
        for item in result.get("content", []):
            if isinstance(item, dict) and item.get("type") == "image" and item.get("data"):
                data_b64 = item["data"]
                break
        # 兼容部分服务端直接返回 {"image_base64": "..."} 或 {"data": "..."}
        if data_b64 is None:
            data_b64 = result.get("image_base64") or result.get("data")

    if not data_b64:
        raise ValueError(f"未在 MCP 返回中找到图像数据: {type(result)}")

    # 兼容 data:image/png;base64, 前缀
    if "," in data_b64 and data_b64.lstrip().startswith("data:"):
        data_b64 = data_b64.split(",", 1)[1]

    raw_bytes = base64.b64decode(data_b64)
    arr = np.frombuffer(raw_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if bgr is None:
        raise RuntimeError("cv2.imdecode 解码失败，可能是损坏或非图像数据")
    return bgr

def getPosByWord(
    ocroutput,
    text: str,
    *,
    mode: str = "contains",   # "contains" | "exact" | "startswith"
    min_score: float = 0.7,
    case_sensitive: bool = False,
    return_all: bool = False,
    anchor: str = "center",
):
    if not text or ocroutput is None:
        return [] if return_all else None

    target = text if case_sensitive else text.lower()
    matches = []

    if hasattr(ocroutput, "boxes"):
        boxes = ocroutput.boxes if ocroutput.boxes is not None else []
        txts = ocroutput.txts if ocroutput.txts is not None else ()
        scores = ocroutput.scores if ocroutput.scores is not None else (1.0,) * len(txts)
        entries = zip(boxes, txts, scores)
    elif isinstance(ocroutput, (list, tuple)):
        entries = (
            (item[0], item[1], item[2] if len(item) > 2 else 1.0)
            for item in ocroutput
            if len(item) >= 2
        )
    else:
        return [] if return_all else None

    for box, raw_txt, score in entries:
        if raw_txt is None or float(score) < min_score:
            continue

        cand = str(raw_txt)
        # cand = "".join(cand.split())
        cmp_cand = cand if case_sensitive else cand.lower()

        if mode == "exact":
            matched = cmp_cand == target
        elif mode == "startswith":
            matched = cmp_cand.startswith(target)
        else:
            matched = target in cmp_cand

        if not matched:
            continue

        arr = np.asarray(box, dtype=np.float32)
        if arr.ndim != 2 or arr.shape[0] < 4:
            continue

        xs = arr[:, 0]
        ys = arr[:, 1]
        x_min, x_max = float(xs.min()), float(xs.max())
        y_min, y_max = float(ys.min()), float(ys.max())

        if anchor == "topleft":
            x, y = int(round(x_min)), int(round(y_min))
        elif anchor == "topright":
            x, y = int(round(x_max)), int(round(y_min))
        elif anchor == "bottomleft":
            x, y = int(round(x_min)), int(round(y_max))
        elif anchor == "bottomright":
            x, y = int(round(x_max)), int(round(y_max))
        else:  # center
            x = int(round((x_min + x_max) / 2))
            y = int(round((y_min + y_max) / 2))

        matches.append((x, y, cand, float(score)))

    if not matches:
        return [] if return_all else None

    matches.sort(key=lambda m: (m[2] != text, -m[3]))

    if return_all:
        return [(x, y) for x, y, _, _ in matches]
    return (matches[0][0], matches[0][1])


def getPosByWordArr(
    ocroutput,
    text_arr: list[str],
    *,
    mode: str = "contains",   # "contains" | "exact" | "startswith"
    min_score: float = 0.7,
    case_sensitive: bool = False,
    anchor: str = "center",
):
    if not text_arr or ocroutput is None:
        return []

    posArr = []
    for word in text_arr:
        pts = getPosByWord(
            ocroutput,
            word,
            mode=mode,
            min_score=min_score,
            case_sensitive=case_sensitive,
            return_all=True,
            anchor=anchor,
        )
        posArr.extend(pts)

    return posArr

def posMapping(x, y):
    # 顺时针 90° 框 -> 逆时针 90° 映射回 414x896 屏幕坐标系
    mapped_x = ORIG_W - y
    mapped_y = x
    mapped_x = int(round(float(mapped_x)))
    mapped_y = int(round(float(mapped_y)))
    mapped_x = max(0, min(ORIG_W - 1, mapped_x))
    mapped_y = max(0, min(ORIG_H - 1, mapped_y))
    return mapped_x, mapped_y


def save_image(img, prefix: str = "cap") -> Path:
    filepath = Path.home() / "mhxy"
    filepath.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
    out_path = filepath / f"{prefix}_{ts}.png"
    if not cv2.imwrite(str(out_path), img):
        raise RuntimeError(f"保存图片失败: {out_path}")
    return out_path


def getTapDuration():
    hour = datetime.now().hour
    in_night_or_noon = (12 <= hour < 15) or (hour >= 22) or (hour < 4)

    if in_night_or_noon:
        choices = [68, 28, 78, 90, 50, 60]
        weights = [15, 5, 25, 40, 10, 5]
    else:
        choices = [68, 72, 28, 78, 90, 50, 58, 62]
        weights = [20, 20, 5, 5, 15, 10, 15, 10]

    return random.choices(choices, weights=weights, k=1)[0]

def getTapRadius():
    choices = [0.0287691, 0.014373779, 0.043151855, 0]
    weights = [60, 25, 10, 5]
    return random.choices(choices, weights=weights, k=1)[0]

def getTapParam():
    """返回 (radius, duration) 元组"""
    return (getTapRadius(), getTapDuration())

def getQuickTapDuration():
    hour = datetime.now().hour
    in_night_or_noon = (12 <= hour < 15) or (hour >= 22) or (hour < 4)

    choices = [68, 72, 28, 78, 50, 58, 62]
    weights = [10, 5, 25, 10, 30, 15, 5]

    return random.choices(choices, weights=weights, k=1)[0]

def getQuickTapRadius():
    choices = [0.0287691, 0.014373779, 0.043151855, 0]
    weights = [40, 35, 15, 10]
    return random.choices(choices, weights=weights, k=1)[0]

def getQuickTapParam():
    """返回 (radius, duration) 元组"""
    return (getQuickTapRadius(), getQuickTapDuration())


def screenABPosByGamepersonPos(gpersonx, gpersony, gnpcx, gppcy):
    # person abpos 448 207
    dx = gpersonx - gnpcx
    dy = gppcy - gpersony
    return (448 - dx * 15, 207 - dy * 15)

def divideNumbers(str):
    """
    将数字字符串按相邻相同数字分组。
    例如 "112233" -> ["11", "22", "33"]
    """
    if not str:
        return []
    
    result = []
    current = str[0]
    
    for ch in str[1:]:
        if ch == current[-1]:
            current += ch
        else:
            result.append(current)
            current = ch
    
    result.append(current)
    return result