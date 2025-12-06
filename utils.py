"""
工具函数模块
提供TSP问题求解所需的辅助函数
"""

import numpy as np


def calculate_distance_matrix(cities):
    """
    计算城市间的欧几里得距离矩阵
    
    参数:
        cities: 城市坐标列表，格式为 [(x1, y1), (x2, y2), ...]
    
    返回:
        numpy数组，N x N的距离矩阵，其中dist_matrix[i][j]表示城市i到城市j的距离
    """
    n = len(cities)
    dist_matrix = np.zeros((n, n))
    
    # 计算每对城市之间的欧几里得距离
    for i in range(n):
        for j in range(n):
            if i != j:
                # 欧几里得距离公式: sqrt((x2-x1)^2 + (y2-y1)^2)
                x1, y1 = cities[i]
                x2, y2 = cities[j]
                dist_matrix[i][j] = np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    
    return dist_matrix


def calculate_path_cost(path, dist_matrix):
    """
    计算给定路径的总成本
    
    参数:
        path: 路径列表，如 [0, 2, 1, 3]，表示访问城市的顺序
        dist_matrix: 距离矩阵
    
    返回:
        float: 路径的总成本（包括从最后一个城市返回起点的成本）
    """
    total_cost = 0.0
    
    # 累加路径中相邻城市之间的距离
    for i in range(len(path) - 1):
        total_cost += dist_matrix[path[i]][path[i + 1]]
    
    # 添加从最后一个城市返回起点的距离（形成回路）
    total_cost += dist_matrix[path[-1]][path[0]]
    
    return total_cost

