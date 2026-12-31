import math
import random
import cv2
import re
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
conversationbox_close_img_path = os.path.join(BASE_DIR, "assets", "conversationbox_close.png")
shoppinglist_empty_selected_img_path = os.path.join(BASE_DIR, "assets", "shoppinglist_empty_selected.png")
conversationbox_close_TEMPLATE = cv2.imread(conversationbox_close_img_path, cv2.IMREAD_COLOR)
shoppinglist_empty_selected_TEMPLATE = cv2.imread(shoppinglist_empty_selected_img_path, cv2.IMREAD_COLOR)

opened_map_flag_path = os.path.join(BASE_DIR, "assets", "opened_map_flag.png")
opened_map_flag_TEMPLATE = cv2.imread(opened_map_flag_path, cv2.IMREAD_COLOR)
exp_double_path = os.path.join(BASE_DIR, "assets", "exp_double.png")
exp_double_TEMPLATE = cv2.imread(exp_double_path, cv2.IMREAD_COLOR)
auto_fight_path = os.path.join(BASE_DIR, "assets", "auto_fight_icon.png")
auto_fight_TEMPLATE = cv2.imread(auto_fight_path, cv2.IMREAD_COLOR)

zhongkui_avatar = os.path.join(BASE_DIR, "assets", "zhongkui_npc_avatar.png")
zhongkui_avatar_TEMPLATE = cv2.imread(zhongkui_avatar, cv2.IMREAD_COLOR)

mx_icon = os.path.join(BASE_DIR, "assets", "mx_icon.png")
mx_icon_TEMPLATE = cv2.imread(mx_icon, cv2.IMREAD_COLOR)
fashu_icon_flag = os.path.join(BASE_DIR, "assets", "fashu_icon_flag.png")
fashu_icon_flag_TEMPLATE = cv2.imread(fashu_icon_flag, cv2.IMREAD_COLOR)

quick_eyes = os.path.join(BASE_DIR, "assets", "quick_eyes.png")
quick_eyes_TEMPLATE = cv2.imread(quick_eyes, cv2.IMREAD_COLOR)

bag_flag = os.path.join(BASE_DIR, "assets", "bag_flag.png")
bag_flag_TEMPLATE = cv2.imread(bag_flag, cv2.IMREAD_COLOR)

julingtie = os.path.join(BASE_DIR, "assets", "julingtie.png")
julingtie_TEMPLATE = cv2.imread(julingtie, cv2.IMREAD_COLOR)

xunyaoguchong = os.path.join(BASE_DIR, "assets", "xunyaoguchong.png")
xunyaoguchong_TEMPLATE = cv2.imread(xunyaoguchong, cv2.IMREAD_COLOR)
every_day_task_flag = os.path.join(BASE_DIR, "assets", "every_day_task_flag.png")
every_day_task_flag_TEMPLATE = cv2.imread(every_day_task_flag, cv2.IMREAD_COLOR)

class CircleBtn:
    def __init__(self, x, y, radius):
        """
        :param x: 圆心 x 坐标
        :param y: 圆心 y 坐标
        :param radius: 圆的半径
        """
        self.x = x
        self.y = y
        self.radius = radius

    def pos(self):
        """
        返回圆内一个随机坐标 (x, y)（向下取整）
        80% 概率落在半径为 0.7 * radius 的内圆中
        20% 概率落在内圆与外圆之间的环形区域（不含边界）
        :return: (int, int)
        """
        inner_r = 0.7 * self.radius
        outer_r = self.radius

        if random.random() < 0.8:
            # 内圆区域：半径 [0, inner_r)
            # 用 sqrt 保证面积均匀分布
            r = inner_r * math.sqrt(random.random())
        else:
            # 环形区域：半径 [inner_r, outer_r)
            # 面积均匀采样：r = sqrt(inner_r^2 + u * (outer_r^2 - inner_r^2))
            u = random.random()
            r = math.sqrt(inner_r * inner_r + u * (outer_r * outer_r - inner_r * inner_r))

        angle = random.random() * 2 * math.pi
        px = math.floor(self.x + r * math.cos(angle))
        py = math.floor(self.y + r * math.sin(angle))

        return px, py


class SqureBtn:
    def __init__(self, left_top_x, left_top_y, right_btm_x, right_btm_y):
        """
        :param left_top_x: 左上角 x 坐标
        :param left_top_y: 左上角 y 坐标
        :param right_btm_x: 右下角 x 坐标
        :param right_btm_y: 右下角 y 坐标
        """
        self.left_top_x = left_top_x
        self.left_top_y = left_top_y
        self.right_btm_x = right_btm_x
        self.right_btm_y = right_btm_y

    def pos(self):
        """
        返回矩形内一个随机坐标 (x, y)（向下取整）
        80% 概率落在内部 80% 区域（从 10% 到 90%）
        20% 概率落在剩余的边缘环形区域
        :return: (int, int)
        """
        w = self.right_btm_x - self.left_top_x
        h = self.right_btm_y - self.left_top_y

        # 内部核心区域边界
        inner_left = self.left_top_x + w * 0.1
        inner_right = self.left_top_x + w * 0.9
        inner_top = self.left_top_y + h * 0.1
        inner_bottom = self.left_top_y + h * 0.9

        if random.random() < 0.8:
            # 80%：内部核心区域 [inner_left, inner_right) x [inner_top, inner_bottom)
            px = inner_left + random.random() * (inner_right - inner_left)
            py = inner_top + random.random() * (inner_bottom - inner_top)
        else:
            # 20%：剩余区域（外框减去内部核心区域）
            # 用面积比例来均匀选取四个条带
            outer_w = w
            outer_h = h
            inner_w = inner_right - inner_left
            inner_h = inner_bottom - inner_top

            # 四个条带的面积
            top_area = outer_w * (inner_top - self.left_top_y)
            bottom_area = outer_w * (self.right_btm_y - inner_bottom)
            left_area = (inner_left - self.left_top_x) * inner_h
            right_area = (self.right_btm_x - inner_right) * inner_h

            total_area = top_area + bottom_area + left_area + right_area
            rand = random.random() * total_area

            if rand < top_area:
                # 上条带
                px = self.left_top_x + random.random() * outer_w
                py = self.left_top_y + random.random() * (inner_top - self.left_top_y)
            elif (rand - top_area) < bottom_area:
                # 下条带
                px = self.left_top_x + random.random() * outer_w
                py = inner_bottom + random.random() * (self.right_btm_y - inner_bottom)
            elif (rand - top_area - bottom_area) < left_area:
                # 左条带
                px = self.left_top_x + random.random() * (inner_left - self.left_top_x)
                py = inner_top + random.random() * inner_h
            else:
                # 右条带
                px = inner_right + random.random() * (self.right_btm_x - inner_right)
                py = inner_top + random.random() * inner_h

        return math.floor(px), math.floor(py)


def hasConversationClose(curimg, threshold=0.8):
    # roi: x1=801, y1=294, x2=846, y2=339
    x1, y1, x2, y2 = 801, 294, 846, 339
    roi = curimg[y1:y2, x1:x2]

    if roi.shape[0] < conversationbox_close_TEMPLATE.shape[0] or roi.shape[1] < conversationbox_close_TEMPLATE.shape[1]:
        return False

    res = cv2.matchTemplate(roi, conversationbox_close_TEMPLATE, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, _ = cv2.minMaxLoc(res)
    return max_val >= threshold

def hasShoppingItemSelected(curimg, threshold=0.8):
    # roi: top_left=(507, 45), bottom_right=(566, 104)
    x1, y1, x2, y2 = 507, 45, 566, 104
    roi = curimg[y1:y2, x1:x2]

    if roi.shape[0] < shoppinglist_empty_selected_TEMPLATE.shape[0] or roi.shape[1] < shoppinglist_empty_selected_TEMPLATE.shape[1]:
        return False

    res = cv2.matchTemplate(roi, shoppinglist_empty_selected_TEMPLATE, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, _ = cv2.minMaxLoc(res)
    return max_val < threshold


def getGamePersonPos(img, engine):
    roi_img = img[33:50, 118:195]
    roi_img = cv2.copyMakeBorder(roi_img, 20, 20, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    result = engine(roi_img)

    # RapidOCROutput 的文字在 txts 属性里，可能是 None
    txts = getattr(result, "txts", None)
    if not txts:
        return None

    for txt in txts:
        m = re.search(r"(\d+)\s*[，,]\s*(\d+)", txt)
        if m:
            return int(m.group(1)), int(m.group(2))

    return None

def drawRedSqure(x1,y1,x2,y2,curImg):
    return cv2.rectangle(curImg, (x1, y1), (x2, y2), (0, 0, 255), 2)

def getROI(x1,y1, x2,y2, img):
    return img[y1: y2, x1:x2]

def getGamePosFromResult(result):
    txts = getattr(result, "txts", None)
    print("txts =", repr(txts))
    if not txts:
        return None
    for txt in txts:
        m = re.search(r"(\d+)\s*[，,]\s*(\d+)", txt)
        if m:
            return int(m.group(1)), int(m.group(2))
    return None

def getOpenedFlagPos(curimg, threshold=0.8):
    # roi: top_left=(507, 45), bottom_right=(566, 104)
    x1, y1, x2, y2 = 448, 207, 896, 414
    roi = curimg[y1:y2, x1:x2]

    if roi.shape[0] < opened_map_flag_TEMPLATE.shape[0] or roi.shape[1] < opened_map_flag_TEMPLATE.shape[1]:
        return None

    res = cv2.matchTemplate(roi, opened_map_flag_TEMPLATE, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    if max_val < threshold:
        return None

    # max_loc 是相对于 roi 的坐标，需要加回 roi 在 curimg 中的偏移量
    top_left_x = x1 + max_loc[0]
    top_left_y = y1 + max_loc[1]
    return (top_left_x, top_left_y)

def hasDoubleTime(curimg, threshold=0.8):
    # roi: top_left=(507, 45), bottom_right=(566, 104)

    x1, y1, x2, y2 = 696, 108, 831, 139
    roi = curimg[y1:y2, x1:x2]

    if roi.shape[0] < exp_double_TEMPLATE.shape[0] or roi.shape[1] < exp_double_TEMPLATE.shape[1]:
        return None

    res = cv2.matchTemplate(roi, exp_double_TEMPLATE, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    return max_val > threshold

def hasAutoFightIcon(curimg, threshold=0.8):
    # roi: pos[0]+826, pos[1]+347), bottom_right=(pos[0]+887, pos[1]+406

    x1, y1, x2, y2 = 826, 347, 887, 406
    roi = curimg[y1:y2, x1:x2]

    if roi.shape[0] < auto_fight_TEMPLATE.shape[0] or roi.shape[1] < auto_fight_TEMPLATE.shape[1]:
        return None

    res = cv2.matchTemplate(roi, auto_fight_TEMPLATE, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    return max_val > threshold

def hasImg(template, x1,y1,x2,y2):
    def inner(img, threshold=0.8):
        roi = img[y1:y2,x1:x2]
        if roi.shape[0] < template.shape[0] or roi.shape[1] < template.shape[1]:
            return None
        res = cv2.matchTemplate(roi, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        return max_val > threshold
    return inner

def getImgPos(template, x1, y1, x2, y2):
    def inner(img, threshold=0.8):
        roi = img[y1:y2, x1:x2]
        th, tw = template.shape[:2]
        if roi.shape[0] < th or roi.shape[1] < tw:
            return None
        res = cv2.matchTemplate(roi, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        if max_val <= threshold:
            return None
        # max_loc 是相对于 roi 的左上角，需要加回 roi 的偏移 (x1, y1)
        left   = x1 + max_loc[0]
        top    = y1 + max_loc[1]
        right  = left + tw
        bottom = top + th
        return (left, top, right, bottom)
    return inner

def findZhongkuiAvatar():
    return hasImg(zhongkui_avatar_TEMPLATE, 110, 272, 217, 299)

def findActGUI():
    return hasImg(mx_icon_TEMPLATE, 148, 333, 197, 382)

def findFashuIcon():
    return hasImg(fashu_icon_flag_TEMPLATE, 763, 315, 790, 346)

def findQuickEyes():
    return getImgPos(quick_eyes_TEMPLATE,  441,309, 778, 352)

def findBagFlag():
    return hasImg(bag_flag_TEMPLATE, 408, 14, 491, 45)

def findJulingTie():
    return hasImg(julingtie_TEMPLATE, 780, 250, 837, 305)

def findxunyaoguchong():
    return hasImg(xunyaoguchong_TEMPLATE, 780, 250, 837, 305)

def findsingleTaskTag():
    return hasImg(every_day_task_flag_TEMPLATE, 435, 46, 590, 91)