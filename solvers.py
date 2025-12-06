"""
TSP求解器模块
包含7种TSP算法的实现：
- 精确算法：蛮力法、回溯法、分支限界法
- 近似算法：最近邻贪心法、2-近似算法(MST)、1.5-近似算法(Christofides)
- 创新算法：混合2-Opt改进算法
"""

import itertools
import numpy as np
import networkx as nx
from queue import PriorityQueue
import random
from utils import calculate_path_cost


# ==================== 精确算法 ====================

def solve_bruteforce(dist_matrix):
    """
    蛮力法求解TSP
    遍历所有可能的路径排列，找到成本最小的路径
    时间复杂度: O((N-1)!)
    
    参数:
        dist_matrix: 距离矩阵
    
    返回:
        (total_cost, path): 最优路径的成本和路径列表
    """
    n = len(dist_matrix)
    
    # 从城市0开始，生成其他城市的所有排列
    cities = list(range(1, n))
    min_cost = float('inf')
    best_path = None
    
    # 遍历所有可能的排列
    for perm in itertools.permutations(cities):
        # 构建完整路径（从城市0开始）
        path = [0] + list(perm)
        
        # 计算当前路径的成本
        cost = 0
        for i in range(n - 1):
            cost += dist_matrix[path[i]][path[i + 1]]
        # 添加返回起点的成本
        cost += dist_matrix[path[-1]][path[0]]
        
        # 更新最优解
        if cost < min_cost:
            min_cost = cost
            best_path = path
    
    return min_cost, best_path


def solve_backtracking(dist_matrix):
    """
    回溯法求解TSP
    使用递归和剪枝策略，避免探索不可能产生最优解的分支
    
    参数:
        dist_matrix: 距离矩阵
    
    返回:
        (total_cost, path): 最优路径的成本和路径列表
    """
    n = len(dist_matrix)
    visited = [False] * n
    visited[0] = True  # 从城市0开始
    
    # 用于存储最优解
    best_cost = [float('inf')]
    best_path = [[0]]
    
    def backtrack(current_city, current_path, current_cost, depth):
        """
        回溯递归函数
        
        参数:
            current_city: 当前所在城市
            current_path: 当前路径
            current_cost: 当前路径成本
            depth: 当前深度（已访问城市数）
        """
        # 剪枝：如果当前成本已经超过已知最优解，则回溯
        if current_cost >= best_cost[0]:
            return
        
        # 如果所有城市都已访问
        if depth == n:
            # 计算返回起点的总成本
            total_cost = current_cost + dist_matrix[current_city][0]
            # 更新最优解
            if total_cost < best_cost[0]:
                best_cost[0] = total_cost
                best_path[0] = current_path[:]
            return
        
        # 尝试访问每个未访问的城市
        for next_city in range(n):
            if not visited[next_city]:
                visited[next_city] = True
                current_path.append(next_city)
                
                # 递归探索
                backtrack(
                    next_city,
                    current_path,
                    current_cost + dist_matrix[current_city][next_city],
                    depth + 1
                )
                
                # 回溯
                current_path.pop()
                visited[next_city] = False
    
    # 开始回溯搜索
    backtrack(0, [0], 0, 1)
    
    return best_cost[0], best_path[0]


def solve_branch_and_bound(dist_matrix):
    """
    分支限界法求解TSP
    使用优先队列和下界估计，优先探索最有希望的分支
    
    参数:
        dist_matrix: 距离矩阵
    
    返回:
        (total_cost, path): 最优路径的成本和路径列表
    """
    n = len(dist_matrix)
    
    # 优先队列，存储(下界, 当前成本, 当前城市, 路径, 已访问集合)
    pq = PriorityQueue()
    
    # 初始节点：从城市0开始
    initial_visited = {0}
    initial_lower_bound = calculate_lower_bound(dist_matrix, 0, 0, initial_visited, n)
    pq.put((initial_lower_bound, 0, 0, [0], initial_visited))
    
    best_cost = float('inf')
    best_path = None
    
    while not pq.empty():
        lower_bound, current_cost, current_city, path, visited = pq.get()
        
        # 剪枝：如果下界已经超过已知最优解，跳过此分支
        if lower_bound >= best_cost:
            continue
        
        # 如果所有城市都已访问
        if len(visited) == n:
            # 计算返回起点的总成本
            total_cost = current_cost + dist_matrix[current_city][0]
            # 更新最优解
            if total_cost < best_cost:
                best_cost = total_cost
                best_path = path[:]
            continue
        
        # 扩展到所有未访问的城市
        for next_city in range(n):
            if next_city not in visited:
                new_cost = current_cost + dist_matrix[current_city][next_city]
                new_visited = visited | {next_city}
                new_path = path + [next_city]
                
                # 计算新节点的下界
                new_lower_bound = calculate_lower_bound(
                    dist_matrix, next_city, new_cost, new_visited, n
                )
                
                # 只有当下界小于当前最优解时才加入队列
                if new_lower_bound < best_cost:
                    pq.put((new_lower_bound, new_cost, next_city, new_path, new_visited))
    
    return best_cost, best_path


def calculate_lower_bound(dist_matrix, current_city, current_cost, visited, n):
    """
    计算分支限界法中节点的下界
    下界 = 当前成本 + 每个未访问城市到其最近邻的距离之和 + 当前城市返回起点的最小成本
    
    参数:
        dist_matrix: 距离矩阵
        current_city: 当前城市
        current_cost: 当前路径成本
        visited: 已访问城市集合
        n: 城市总数
    
    返回:
        float: 下界估计值
    """
    lower_bound = current_cost
    
    # 对于每个未访问的城市，找到它到其他未访问城市（或起点）的最小距离
    unvisited = [i for i in range(n) if i not in visited]
    
    if unvisited:
        # 添加每个未访问城市的最小出边成本
        for city in unvisited:
            min_dist = float('inf')
            # 找到该城市到其他未访问城市或起点的最小距离
            for other in unvisited:
                if other != city:
                    min_dist = min(min_dist, dist_matrix[city][other])
            # 也考虑到起点的距离
            if 0 not in visited or len(visited) == n - 1:
                min_dist = min(min_dist, dist_matrix[city][0])
            
            if min_dist != float('inf'):
                lower_bound += min_dist
        
        # 添加当前城市返回起点或到下一个城市的最小成本
        min_return = float('inf')
        for city in unvisited:
            min_return = min(min_return, dist_matrix[current_city][city])
        if min_return != float('inf'):
            lower_bound += min_return
    else:
        # 所有城市已访问，添加返回起点的成本
        lower_bound += dist_matrix[current_city][0]
    
    return lower_bound


# ==================== 近似算法 ====================

def solve_nearest_neighbor(dist_matrix):
    """
    最近邻贪心算法求解TSP
    从起点开始，每次选择最近的未访问城市
    时间复杂度: O(N^2)
    
    参数:
        dist_matrix: 距离矩阵
    
    返回:
        (total_cost, path): 路径的成本和路径列表
    """
    n = len(dist_matrix)
    visited = [False] * n
    path = [0]  # 从城市0开始
    visited[0] = True
    current_city = 0
    total_cost = 0
    
    # 依次访问N-1个城市
    for _ in range(n - 1):
        nearest_city = -1
        min_dist = float('inf')
        
        # 找到最近的未访问城市
        for city in range(n):
            if not visited[city] and dist_matrix[current_city][city] < min_dist:
                min_dist = dist_matrix[current_city][city]
                nearest_city = city
        
        # 移动到最近的城市
        visited[nearest_city] = True
        path.append(nearest_city)
        total_cost += min_dist
        current_city = nearest_city
    
    # 返回起点
    total_cost += dist_matrix[current_city][0]
    
    return total_cost, path


def solve_mst_approx(dist_matrix):
    """
    基于最小生成树的2-近似算法
    1. 构建完全图的最小生成树
    2. 对MST进行深度优先遍历
    3. 遍历顺序即为TSP路径
    
    参数:
        dist_matrix: 距离矩阵
    
    返回:
        (total_cost, path): 路径的成本和路径列表
    """
    n = len(dist_matrix)
    
    # 创建完全图
    G = nx.Graph()
    for i in range(n):
        for j in range(i + 1, n):
            G.add_edge(i, j, weight=dist_matrix[i][j])
    
    # 计算最小生成树
    mst = nx.minimum_spanning_tree(G, weight='weight')
    
    # 对MST进行深度优先遍历，从节点0开始
    path = list(nx.dfs_preorder_nodes(mst, source=0))
    
    # 计算路径总成本
    total_cost = 0
    for i in range(len(path) - 1):
        total_cost += dist_matrix[path[i]][path[i + 1]]
    # 返回起点
    total_cost += dist_matrix[path[-1]][path[0]]
    
    return total_cost, path


def solve_christofides(dist_matrix):
    """
    Christofides算法 - 1.5-近似算法
    这是TSP的最佳已知近似算法之一
    
    步骤:
    1. 构建最小生成树(MST)
    2. 找到MST中度数为奇数的顶点
    3. 在这些奇数度顶点上找最小权完美匹配
    4. 将匹配边加入MST形成欧拉图
    5. 找欧拉回路
    6. 通过"抄近路"将欧拉回路转换为哈密顿回路
    
    参数:
        dist_matrix: 距离矩阵
    
    返回:
        (total_cost, path): 路径的成本和路径列表
    """
    n = len(dist_matrix)
    
    # 步骤1: 创建完全图并计算最小生成树
    G = nx.Graph()
    for i in range(n):
        for j in range(i + 1, n):
            G.add_edge(i, j, weight=dist_matrix[i][j])
    
    mst = nx.minimum_spanning_tree(G, weight='weight')
    
    # 步骤2: 找到MST中所有度数为奇数的顶点
    odd_degree_nodes = [v for v in mst.nodes() if mst.degree(v) % 2 == 1]
    
    # 步骤3: 在奇数度顶点上构建子图并找最小权完美匹配
    if len(odd_degree_nodes) > 0:
        # 创建只包含奇数度顶点的完全子图
        subgraph = nx.Graph()
        for i in range(len(odd_degree_nodes)):
            for j in range(i + 1, len(odd_degree_nodes)):
                u, v = odd_degree_nodes[i], odd_degree_nodes[j]
                subgraph.add_edge(u, v, weight=dist_matrix[u][v])
        
        # 计算最小权完美匹配
        matching = nx.min_weight_matching(subgraph, weight='weight')
        
        # 步骤4: 将匹配边加入MST，形成多重图
        multigraph = nx.MultiGraph(mst)
        for u, v in matching:
            multigraph.add_edge(u, v, weight=dist_matrix[u][v])
    else:
        multigraph = nx.MultiGraph(mst)
    
    # 步骤5: 找欧拉回路
    # 注意：eulerian_circuit返回边的序列
    eulerian_circuit = list(nx.eulerian_circuit(multigraph, source=0))
    
    # 步骤6: 将欧拉回路转换为哈密顿回路（通过跳过重复访问的节点）
    visited = set()
    path = []
    
    # 从第一条边开始
    if eulerian_circuit:
        path.append(eulerian_circuit[0][0])
        visited.add(eulerian_circuit[0][0])
        
        for u, v in eulerian_circuit:
            if v not in visited:
                path.append(v)
                visited.add(v)
    
    # 计算路径总成本
    total_cost = 0
    for i in range(len(path) - 1):
        total_cost += dist_matrix[path[i]][path[i + 1]]
    # 返回起点
    total_cost += dist_matrix[path[-1]][path[0]]

    return total_cost, path


# ==================== 创新与改进算法 ====================

def solve_hybrid_2opt(dist_matrix):
    """
    混合2-Opt改进算法 (本项目创新点)

    这是一个结合了构造式启发式和局部搜索的混合算法：
    1. 首先使用MST 2-近似算法获取高质量的初始解
    2. 然后使用2-Opt局部搜索进行迭代改进

    2-Opt改进原理：
    - 随机选择路径中的两条边进行交换
    - 通过反转子路径来消除路径交叉，降低总成本
    - 采用贪心策略：只接受改进的解

    算法特点：
    - 结合了MST的全局视野和2-Opt的局部优化能力
    - 相比纯粹的2-Opt，初始解质量更高，收敛更快
    - 相比单纯的MST近似，通过局部搜索进一步优化解的质量

    时间复杂度: O(N^2) (MST构建) + O(N * iterations) (2-Opt改进)

    参数:
        dist_matrix: 距离矩阵

    返回:
        (total_cost, path): 优化后的路径成本和路径列表
    """
    n = len(dist_matrix)

    # 步骤1: 使用MST 2-近似算法获取初始解
    # 这为我们提供了一个质量较好的起点，避免陷入较差的局部最优
    best_cost, best_path = solve_mst_approx(dist_matrix)

    # 步骤2: 设置迭代次数
    # 迭代次数与城市数量成正比，确保有足够的优化机会
    num_iterations = len(best_path) * 100

    # 步骤3: 2-Opt局部搜索迭代改进
    for iteration in range(num_iterations):
        # 随机选择两个不同的索引 i 和 k，确保 i < k
        # 这样可以探索不同的路径段进行优化
        i = random.randint(0, n - 2)
        k = random.randint(i + 1, n - 1)

        # 构建新路径：反转 [i+1, k] 之间的子路径
        # 2-Opt的核心思想：通过反转子路径来消除可能的路径交叉
        # 例如：如果原路径是 [0,1,2,3,4]，i=1, k=3
        # 则新路径为 [0,1] + [3,2] + [4] = [0,1,3,2,4]
        new_path = best_path[0:i+1] + best_path[i+1:k+1][::-1] + best_path[k+1:]

        # 计算新路径的成本
        new_cost = calculate_path_cost(new_path, dist_matrix)

        # 贪心决策：只接受改进的解
        # 这确保了算法单调收敛，不会接受更差的解
        if new_cost < best_cost:
            best_cost = new_cost
            best_path = new_path

    # 返回最终优化后的解
    return best_cost, best_path

