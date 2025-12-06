"""
高级算法分析与设计 - 旅行商问题(TSP)求解器
主程序入口 - 提供中文菜单驱动的控制台界面
"""

import time
import sys
from instance_generator import generate_random_instance
from utils import calculate_distance_matrix, calculate_path_cost
import solvers


# 全局变量：存储当前实例
current_instance = None
dist_matrix = None
num_cities = 0


def print_header():
    """打印程序标题"""
    print("\n" + "=" * 60)
    print("    高级算法分析与设计 - 旅行商问题(TSP)求解器")
    print("=" * 60)


def print_main_menu():
    """打印主菜单"""
    print("\n【主菜单】")
    print("1. 生成随机TSP实例")
    print("2. 查看当前实例信息")
    print("3. 选择算法求解")
    print("4. 退出程序")
    print("-" * 60)


def print_solver_menu():
    """打印算法选择菜单"""
    print("\n【算法选择菜单】")
    print("\n--- 1. 精确算法 (Exact Algorithms) ---")
    print("    [1] 蛮力法 (Brute Force)")
    print("    [2] 回溯法 (Backtracking)")
    print("    [3] 分支限界法 (Branch and Bound)")
    print("\n--- 2. 近似算法 (Approximation Algorithms) ---")
    print("    [4] 最近邻贪心法 (Nearest Neighbor)")
    print("    [5] 2-近似: 最小生成树(MST)法")
    print("    [6] 1.5-近似: Christofides法")
    print("\n--- 3. 创新与改进算法 ---")
    print("    [7] 混合2-Opt改进算法 (本项目创新点)")
    print("\n--- 批量运行与对比 ---")
    print("    [8] 运行所有算法并对比")
    print("    [9] 选择多个算法运行并对比 ⭐")
    print("\n[0] 返回主菜单")
    print("-" * 60)


def generate_instance():
    """生成随机TSP实例"""
    global current_instance, dist_matrix, num_cities
    
    print("\n【生成随机TSP实例】")
    
    while True:
        try:
            n = int(input("请输入城市数量 N (建议: 4-20): "))
            if n < 2:
                print("错误：城市数量必须至少为2！")
                continue
            if n > 20:
                response = input(f"警告：N={n}可能导致精确算法运行时间很长。是否继续？(y/n): ")
                if response.lower() != 'y':
                    continue
            break
        except ValueError:
            print("错误：请输入有效的整数！")
    
    # 生成实例
    print(f"\n正在生成包含 {n} 个城市的随机实例...")
    current_instance = generate_random_instance(n)
    dist_matrix = calculate_distance_matrix(current_instance)
    num_cities = n
    
    print(f"✓ 成功生成 {n} 个城市的TSP实例！")
    print(f"  坐标范围: [0, 1000) x [0, 1000)")


def view_instance_info():
    """查看当前实例信息"""
    global current_instance, dist_matrix, num_cities
    
    if current_instance is None:
        print("\n错误：尚未生成实例！请先选择菜单项 [1] 生成实例。")
        return
    
    print(f"\n【当前实例信息】")
    print(f"城市数量: {num_cities}")
    print(f"坐标空间: [0, 1000) x [0, 1000)")
    
    # 如果城市数量不多，显示坐标
    if num_cities <= 10:
        print(f"\n城市坐标:")
        for i, (x, y) in enumerate(current_instance):
            print(f"  城市 {i}: ({x:.2f}, {y:.2f})")
    else:
        print(f"\n(城市数量较多，坐标信息已省略)")


def solve_with_algorithm(algorithm_name, solver_func):
    """
    使用指定算法求解TSP
    
    参数:
        algorithm_name: 算法名称（用于显示）
        solver_func: 求解函数
    """
    global dist_matrix, num_cities
    
    print(f"\n正在使用【{algorithm_name}】求解...")
    
    # 计时开始
    start_time = time.perf_counter()
    
    try:
        # 调用求解函数
        total_cost, path = solver_func(dist_matrix)
        
        # 计时结束
        end_time = time.perf_counter()
        elapsed_ms = (end_time - start_time) * 1000
        
        # 打印结果
        print(f"\n{'=' * 60}")
        print(f"算法: {algorithm_name}")
        print(f"{'=' * 60}")
        print(f"路径成本: {total_cost:.2f}")
        print(f"执行时间: {elapsed_ms:.2f} 毫秒")
        
        # 如果城市数量不多，显示完整路径
        if num_cities <= 15:
            path_str = " -> ".join(map(str, path))
            print(f"访问路径: {path_str} -> {path[0]}")
        else:
            print(f"访问路径: (城市数量较多，路径已省略)")
        
        print(f"{'=' * 60}")
        
    except Exception as e:
        print(f"\n错误：算法执行失败！")
        print(f"错误信息: {str(e)}")


def run_multiple_algorithms(algorithm_indices):
    """
    运行指定的多个算法并对比结果

    参数:
        algorithm_indices: 算法索引列表，如 [1, 3, 5, 7] 表示运行算法1、3、5、7
    """
    global dist_matrix, num_cities

    # 定义所有算法（索引从1开始）
    all_algorithms = [
        (1, "蛮力法", solvers.solve_bruteforce),
        (2, "回溯法", solvers.solve_backtracking),
        (3, "分支限界法", solvers.solve_branch_and_bound),
        (4, "最近邻贪心法", solvers.solve_nearest_neighbor),
        (5, "2-近似算法(MST)", solvers.solve_mst_approx),
        (6, "1.5-近似算法(Christofides)", solvers.solve_christofides),
        (7, "混合2-Opt改进算法", solvers.solve_hybrid_2opt),
    ]

    # 根据索引筛选要运行的算法
    selected_algorithms = [(name, func) for idx, name, func in all_algorithms if idx in algorithm_indices]

    if not selected_algorithms:
        print("\n错误：没有选择有效的算法！")
        return

    # 如果选择了精确算法且城市数量过多，警告用户
    exact_algo_indices = {1, 2, 3}  # 精确算法的索引
    if any(idx in exact_algo_indices for idx in algorithm_indices) and num_cities > 12:
        print(f"\n警告：当前实例有 {num_cities} 个城市。")
        print(f"精确算法（特别是蛮力法）可能需要很长时间！")
        response = input("是否继续？(y/n): ")
        if response.lower() != 'y':
            return

    results = []

    print("\n" + "=" * 60)
    print(f"开始运行选中的 {len(selected_algorithms)} 个算法...")
    print("=" * 60)

    # 运行每个选中的算法
    for algo_name, solver_func in selected_algorithms:
        print(f"\n正在运行: {algo_name}...")

        start_time = time.perf_counter()
        try:
            total_cost, path = solver_func(dist_matrix)
            end_time = time.perf_counter()
            elapsed_ms = (end_time - start_time) * 1000

            results.append({
                'name': algo_name,
                'cost': total_cost,
                'time': elapsed_ms,
                'path': path,
                'success': True
            })
            print(f"  ✓ 完成 - 成本: {total_cost:.2f}, 时间: {elapsed_ms:.2f}ms")

        except Exception as e:
            results.append({
                'name': algo_name,
                'cost': None,
                'time': None,
                'path': None,
                'success': False,
                'error': str(e)
            })
            print(f"  ✗ 失败 - {str(e)}")

    # 打印对比表格
    print("\n" + "=" * 60)
    print("【算法对比结果】")
    print("=" * 60)
    print(f"{'算法名称':<25} {'路径成本':<15} {'执行时间(ms)':<15}")
    print("-" * 60)

    for result in results:
        if result['success']:
            print(f"{result['name']:<25} {result['cost']:<15.2f} {result['time']:<15.2f}")
        else:
            print(f"{result['name']:<25} {'失败':<15} {'-':<15}")

    print("=" * 60)

    # 找出最优解
    successful_results = [r for r in results if r['success']]
    if successful_results:
        best_result = min(successful_results, key=lambda x: x['cost'])
        print(f"\n最优解: {best_result['name']} - 成本: {best_result['cost']:.2f}")


def run_all_algorithms():
    """运行所有算法并对比结果"""
    print(f"\n【运行所有算法并对比】")
    # 调用通用函数，传入所有算法的索引
    run_multiple_algorithms([1, 2, 3, 4, 5, 6, 7])


def run_selected_algorithms():
    """让用户选择多个算法运行并对比"""
    print(f"\n【选择多个算法运行并对比】")
    print("\n可用的算法：")
    print("  [1] 蛮力法")
    print("  [2] 回溯法")
    print("  [3] 分支限界法")
    print("  [4] 最近邻贪心法")
    print("  [5] 2-近似算法(MST)")
    print("  [6] 1.5-近似算法(Christofides)")
    print("  [7] 混合2-Opt改进算法")

    print("\n请输入要运行的算法编号（多个编号用逗号或空格分隔）")
    print("示例: 1,3,5  或  1 3 5  或  4,5,6,7")

    user_input = input("\n请输入: ").strip()

    if not user_input:
        print("\n错误：未输入任何内容！")
        return

    # 解析用户输入，支持逗号和空格分隔
    # 先将逗号替换为空格，然后按空格分割
    user_input = user_input.replace(',', ' ')
    tokens = user_input.split()

    # 验证并转换为整数
    selected_indices = []
    invalid_inputs = []

    for token in tokens:
        try:
            idx = int(token)
            if 1 <= idx <= 7:
                if idx not in selected_indices:  # 去重
                    selected_indices.append(idx)
            else:
                invalid_inputs.append(token)
        except ValueError:
            invalid_inputs.append(token)

    # 如果有无效输入，提示用户
    if invalid_inputs:
        print(f"\n警告：以下输入无效，已忽略: {', '.join(invalid_inputs)}")

    # 如果没有有效的选择
    if not selected_indices:
        print("\n错误：没有选择有效的算法！请输入1-7之间的数字。")
        return

    # 排序索引以便按顺序运行
    selected_indices.sort()

    # 显示将要运行的算法
    algorithm_names = {
        1: "蛮力法",
        2: "回溯法",
        3: "分支限界法",
        4: "最近邻贪心法",
        5: "2-近似算法(MST)",
        6: "1.5-近似算法(Christofides)",
        7: "混合2-Opt改进算法"
    }

    print(f"\n将运行以下 {len(selected_indices)} 个算法:")
    for idx in selected_indices:
        print(f"  [{idx}] {algorithm_names[idx]}")

    # 调用通用函数运行选中的算法
    run_multiple_algorithms(selected_indices)


def solver_menu():
    """算法选择菜单"""
    global dist_matrix
    
    if dist_matrix is None:
        print("\n错误：尚未生成实例！请先选择菜单项 [1] 生成实例。")
        return
    
    while True:
        print_solver_menu()

        choice = input("请选择算法 (0-9): ").strip()

        if choice == '0':
            break
        elif choice == '1':
            solve_with_algorithm("蛮力法", solvers.solve_bruteforce)
        elif choice == '2':
            solve_with_algorithm("回溯法", solvers.solve_backtracking)
        elif choice == '3':
            solve_with_algorithm("分支限界法", solvers.solve_branch_and_bound)
        elif choice == '4':
            solve_with_algorithm("最近邻贪心法", solvers.solve_nearest_neighbor)
        elif choice == '5':
            solve_with_algorithm("2-近似算法(MST)", solvers.solve_mst_approx)
        elif choice == '6':
            solve_with_algorithm("1.5-近似算法(Christofides)", solvers.solve_christofides)
        elif choice == '7':
            # 创新算法：混合2-Opt改进算法
            print("\n正在执行 [7] 混合2-Opt改进算法...")
            start_time = time.perf_counter()
            total_cost, path = solvers.solve_hybrid_2opt(dist_matrix)
            end_time = time.perf_counter()
            elapsed_ms = (end_time - start_time) * 1000

            print(f"\n{'=' * 60}")
            print(f"算法: 混合2-Opt改进算法 (本项目创新点)")
            print(f"{'=' * 60}")
            print(f"路径成本: {total_cost:.2f}")
            print(f"执行时间: {elapsed_ms:.2f} 毫秒")

            if num_cities <= 15:
                path_str = " -> ".join(map(str, path))
                print(f"访问路径: {path_str} -> {path[0]}")
            else:
                print(f"访问路径: (城市数量较多，路径已省略)")

            print(f"{'=' * 60}")
        elif choice == '8':
            run_all_algorithms()
        elif choice == '9':
            run_selected_algorithms()
        else:
            print("\n错误：无效的选择！请输入 0-9 之间的数字。")


def main():
    """主函数"""
    print_header()
    print("\n欢迎使用TSP求解器！")
    print("本程序实现了7种TSP求解算法（包含1种创新算法）。")
    
    while True:
        print_main_menu()
        
        choice = input("请选择操作 (1-4): ").strip()
        
        if choice == '1':
            generate_instance()
        elif choice == '2':
            view_instance_info()
        elif choice == '3':
            solver_menu()
        elif choice == '4':
            print("\n感谢使用！再见！")
            sys.exit(0)
        else:
            print("\n错误：无效的选择！请输入 1-4 之间的数字。")


if __name__ == "__main__":
    main()

