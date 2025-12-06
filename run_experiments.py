"""
自动化实验脚本
用于收集TSP求解器的性能数据
"""

import time
import sys
import numpy as np
from instance_generator import generate_random_instance
from utils import calculate_distance_matrix
import solvers

def run_experiment(n_cities, algorithm_name, solver_func, timeout=300):
    """
    运行单个实验
    
    参数:
        n_cities: 城市数量
        algorithm_name: 算法名称
        solver_func: 求解函数
        timeout: 超时时间（秒）
    
    返回:
        (cost, time_ms, success): 成本、时间（毫秒）、是否成功
    """
    # 生成随机实例（使用固定种子以保证可重复性）
    np.random.seed(42)
    cities = generate_random_instance(n_cities)
    dist_matrix = calculate_distance_matrix(cities)
    
    try:
        start_time = time.perf_counter()
        cost, path = solver_func(dist_matrix)
        end_time = time.perf_counter()
        elapsed_ms = (end_time - start_time) * 1000
        
        return cost, elapsed_ms, True
    except Exception as e:
        print(f"  ✗ 错误: {str(e)}")
        return None, None, False

def main():
    """主函数"""
    print("=" * 70)
    print("TSP求解器 - 自动化实验")
    print("=" * 70)
    
    # 定义实验配置
    test_sizes = [10, 50]
    
    # 定义所有算法
    algorithms = [
        ("蛮力法", solvers.solve_bruteforce, [10]),  # 只在N=10时运行
        ("回溯法", solvers.solve_backtracking, [10]),  # 只在N=10时运行
        ("分支限界法", solvers.solve_branch_and_bound, [10]),  # 只在N=10时运行
        ("最近邻贪心法", solvers.solve_nearest_neighbor, [10, 50]),
        ("MST 近似法", solvers.solve_mst_approx, [10, 50]),
        ("Christofides", solvers.solve_christofides, [10, 50]),
        ("混合2-Opt (创新)", solvers.solve_hybrid_2opt, [10, 50]),
    ]
    
    # 存储结果
    results = {}
    
    # 运行实验
    for n in test_sizes:
        print(f"\n{'=' * 70}")
        print(f"测试规模: N = {n} 个城市")
        print(f"{'=' * 70}")
        
        results[n] = {}
        
        for algo_name, solver_func, valid_sizes in algorithms:
            if n not in valid_sizes:
                print(f"[跳过] {algo_name} (不适用于 N={n})")
                results[n][algo_name] = ("N/A", "N/A")
                continue
            
            print(f"\n正在运行: {algo_name}...")
            cost, time_ms, success = run_experiment(n, algo_name, solver_func)
            
            if success:
                print(f"  ✓ 成功 - 成本: {cost:.2f}, 时间: {time_ms:.2f} ms")
                results[n][algo_name] = (f"{cost:.2f}", f"{time_ms:.2f} ms")
            else:
                print(f"  ✗ 失败")
                results[n][algo_name] = ("失败", "失败")
    
    # 打印汇总表格
    print("\n" + "=" * 70)
    print("实验结果汇总")
    print("=" * 70)
    
    print("\n| 算法名称 | N = 10 (成本) | N = 10 (时间) | N = 50 (成本) | N = 50 (时间) |")
    print("| :--- | :--- | :--- | :--- | :--- |")
    
    for algo_name, _, _ in algorithms:
        n10_cost, n10_time = results[10].get(algo_name, ("N/A", "N/A"))
        n50_cost, n50_time = results[50].get(algo_name, ("N/A", "N/A"))
        
        # 格式化算法名称
        if algo_name == "蛮力法":
            display_name = "[1] 蛮力法"
        elif algo_name == "回溯法":
            display_name = "[2] 回溯法"
        elif algo_name == "分支限界法":
            display_name = "[3] 分支限界法"
        elif algo_name == "最近邻贪心法":
            display_name = "[4] 最近邻贪心法"
        elif algo_name == "MST 近似法":
            display_name = "[5] MST 近似法"
        elif algo_name == "Christofides":
            display_name = "[6] Christofides"
        elif algo_name == "混合2-Opt (创新)":
            display_name = "**[7] 混合2-Opt (创新)**"
        else:
            display_name = algo_name
        
        print(f"| {display_name} | {n10_cost} | {n10_time} | {n50_cost} | {n50_time} |")
    
    print("\n" + "=" * 70)
    print("实验完成！")
    print("=" * 70)
    
    # 保存结果到文件
    with open("experiment_results.txt", "w", encoding="utf-8") as f:
        f.write("TSP求解器实验结果\n")
        f.write("=" * 70 + "\n\n")
        f.write("| 算法名称 | N = 10 (成本) | N = 10 (时间) | N = 50 (成本) | N = 50 (时间) |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- |\n")
        
        for algo_name, _, _ in algorithms:
            n10_cost, n10_time = results[10].get(algo_name, ("N/A", "N/A"))
            n50_cost, n50_time = results[50].get(algo_name, ("N/A", "N/A"))
            
            if algo_name == "蛮力法":
                display_name = "[1] 蛮力法"
            elif algo_name == "回溯法":
                display_name = "[2] 回溯法"
            elif algo_name == "分支限界法":
                display_name = "[3] 分支限界法"
            elif algo_name == "最近邻贪心法":
                display_name = "[4] 最近邻贪心法"
            elif algo_name == "MST 近似法":
                display_name = "[5] MST 近似法"
            elif algo_name == "Christofides":
                display_name = "[6] Christofides"
            elif algo_name == "混合2-Opt (创新)":
                display_name = "**[7] 混合2-Opt (创新)**"
            else:
                display_name = algo_name
            
            f.write(f"| {display_name} | {n10_cost} | {n10_time} | {n50_cost} | {n50_time} |\n")
    
    print("\n结果已保存到: experiment_results.txt")

if __name__ == "__main__":
    main()

