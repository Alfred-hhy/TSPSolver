# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目简介

这是一个用Python实现的旅行商问题(TSP)求解器,包含7种算法(3种精确算法 + 3种近似算法 + 1种创新混合算法)。项目采用中文菜单驱动的控制台界面,适用于算法课程学习和性能对比分析。

## 开发环境要求

- **Python版本**: 3.10 或更高
- **主要依赖**: numpy (数值计算), networkx (图算法), pyinstaller (打包)

## 常用命令

### 运行程序
```bash
# Linux/Mac
python3 main.py

# Windows
python main.py
```

### 运行自动化实验脚本
```bash
python3 run_experiments.py
```

### 安装依赖
```bash
pip3 install -r requirements.txt  # Linux/Mac
pip install -r requirements.txt   # Windows
```

### 打包为可执行文件
```bash
pyinstaller --onefile --name AdvancedTSP_Solver --console main.py
```
打包后的可执行文件位于 `dist/` 目录。

## 代码架构

### 核心模块职责

1. **main.py** - 主程序入口
   - 提供中文菜单系统 (主菜单 + 算法选择菜单)
   - 实例生成和管理 (全局变量: `current_instance`, `dist_matrix`, `num_cities`)
   - 算法执行和结果展示
   - 支持单算法运行、批量运行、选择性批量运行

2. **solvers.py** - 算法实现核心
   - 精确算法:
     - `solve_bruteforce()` - 蛮力法 O((N-1)!)
     - `solve_backtracking()` - 回溯法,带剪枝
     - `solve_branch_and_bound()` - 分支限界法,使用优先队列和下界估计
   - 近似算法:
     - `solve_nearest_neighbor()` - 最近邻贪心法 O(N²)
     - `solve_mst_approx()` - 基于MST的2-近似算法
     - `solve_christofides()` - Christofides 1.5-近似算法
   - 创新算法:
     - `solve_hybrid_2opt()` - 混合2-Opt改进算法(MST初始解 + 2-Opt局部搜索)

3. **instance_generator.py** - 实例生成
   - `generate_random_instance(num_cities, width=1000, height=1000)` - 在二维平面随机生成城市坐标

4. **utils.py** - 工具函数
   - `calculate_distance_matrix(cities)` - 计算欧几里得距离矩阵
   - `calculate_path_cost(path, dist_matrix)` - 计算路径总成本(包含返回起点的成本)

5. **run_experiments.py** - 自动化实验脚本
   - 批量测试不同规模(N=10, N=50)下各算法的性能
   - 生成对比表格并保存到 `experiment_results.txt`

### 算法调用标准接口

所有求解器函数遵循统一接口:
```python
def solve_algorithm_name(dist_matrix) -> tuple[float, list[int]]:
    """
    参数:
        dist_matrix: N×N的距离矩阵 (numpy数组)

    返回:
        (total_cost, path):
            - total_cost: 路径总成本(float)
            - path: 城市访问顺序(list),例如 [0, 2, 1, 3]
    """
```

### 数据流

1. **实例生成**: `generate_random_instance()` → 坐标列表 `[(x, y), ...]`
2. **距离计算**: `calculate_distance_matrix()` → 距离矩阵 (numpy数组)
3. **算法求解**: `solve_*()` → (成本, 路径)
4. **成本验证**: `calculate_path_cost()` (可选,用于验证)

### 关键设计模式

- **函数式接口**: 所有求解器都是纯函数,不修改输入参数
- **全局状态管理**: main.py使用模块级全局变量存储当前实例
- **统一计时**: 使用 `time.perf_counter()` 进行高精度计时
- **错误处理**: try-except捕获算法执行异常,显示友好的错误信息

## 性能特征与建议

### 城市数量限制建议
- **蛮力法**: N ≤ 10 (阶乘级复杂度)
- **回溯法**: N ≤ 15 (剪枝后可接受)
- **分支限界法**: N ≤ 20 (优先队列优化)
- **近似算法**: N 可以很大(100+) (多项式复杂度)

### 算法选择指导
- 小规模且需要最优解 → 分支限界法 (平衡速度与最优性)
- 大规模快速求解 → 混合2-Opt算法 (本项目创新点)
- 理论保证 → Christofides算法 (1.5-近似保证)

## 重要实现细节

### 路径表示约定
- 路径总是从城市0开始: `[0, ...]`
- 路径不包含返回起点的边,但成本计算包含返回成本
- 示例: 路径 `[0, 2, 1]` 表示 0→2→1→0 的回路

### Christofides算法关键步骤
1. 构建最小生成树(MST)
2. 找出MST中度数为奇数的顶点
3. 在奇数度顶点上计算最小权完美匹配
4. 将匹配边加入MST形成欧拉图
5. 找欧拉回路并通过"抄近路"转换为哈密顿回路

### 混合2-Opt算法创新点
- **初始解**: 使用MST近似算法,质量优于随机解
- **改进策略**: 随机选择两个索引i和k,反转子路径 `[i+1, k]`
- **接受准则**: 贪心策略,仅接受改进的解
- **迭代次数**: `N × 100`,与城市数量成正比

## 测试与验证

### 结果验证方法
对于同一实例:
- 三种精确算法(蛮力法、回溯法、分支限界法)应得到相同的最优解
- 近似算法的解应该 ≥ 最优解
- 可以计算近似比: `近似算法成本 / 最优解成本`

### 常见问题排查
1. 如果精确算法结果不一致 → 检查路径成本计算是否包含返回起点
2. 如果程序运行缓慢 → 检查城市数量是否超出建议范围
3. 如果依赖安装失败 → 确认Python版本 ≥ 3.10

## 扩展开发指南

### 添加新算法步骤
1. 在 `solvers.py` 中实现函数,遵循标准接口
2. 在 `main.py` 的 `print_solver_menu()` 中添加菜单项
3. 在 `solver_menu()` 中添加分支逻辑
4. 在 `run_experiments.py` 中添加实验配置(如需自动化测试)

### 修改距离度量
在 `utils.py` 的 `calculate_distance_matrix()` 中修改距离计算公式。当前使用欧几里得距离,可替换为曼哈顿距离或其他度量。
