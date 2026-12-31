import time
import random

class FatigueSystem:
    def __init__(self, interval_seconds=25 * 60, decay=0.1, min_fatigue=0.7):
        """
        :param interval_seconds: 每次衰减的间隔（秒），默认 25 分钟
        :param decay: 每次衰减量，默认 0.1
        :param min_fatigue: 疲劳系数下限，默认 0.7
        """
        self.start_time = time.time()
        self.interval = interval_seconds
        self.decay = decay
        self.min_fatigue = min_fatigue

    def get_fatigue(self):
        """疲劳系数 = max(1.0 - 经过的间隔数 * decay, min_fatigue)"""
        elapsed = time.time() - self.start_time
        steps = int(elapsed // self.interval)   # 已经过了几个 25 分钟
        return max(1.0 - steps * self.decay, self.min_fatigue)

    def chance(self, base_prob):
        """
        base_prob: 基准概率，如 0.8 表示 80%
        实际概率 = base_prob * 疲劳系数，夹取到 [0, 1]
        """
        p = base_prob * self.get_fatigue()
        p = max(0.0, min(1.0, p))
        return random.random() < p