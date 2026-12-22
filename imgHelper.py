import math
import random
import cv2
import re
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