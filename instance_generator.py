"""
TSP实例生成器模块
用于生成随机的旅行商问题实例
"""

import random


def generate_random_instance(num_cities, width=1000, height=1000):
    """
    生成随机的TSP问题实例
    
    参数:
        num_cities: 城市数量
        width: 坐标空间的宽度（默认1000）
        height: 坐标空间的高度（默认1000）
    
    返回:
        城市坐标列表，格式为 [(x1, y1), (x2, y2), ...]
    """
    cities = []
    
    # 生成指定数量的随机城市坐标
    for _ in range(num_cities):
        # 在[0, width) x [0, height)的范围内随机生成坐标
        x = random.uniform(0, width)
        y = random.uniform(0, height)
        cities.append((x, y))
    
    return cities

