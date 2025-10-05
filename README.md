# Sudoku Game (Assignment - 1)

## 作业要求

本次作业旨在让同学们探索数独求解的搜索算法。

1. **体验游戏**：请通过 GUI 或 CLI 界面体验数独游戏，熟悉游戏规则。
2. **实现求解器**：
    - 已提供 `brute_solver.py` 文件作为暴力求解的参考实现。
    - 你需要实现自己的数独求解器，**可修改或替换 `solver.py` 文件**。
    - 求解器需实现 `solve_step` 接口，该接口会被游戏主循环调用以单步执行求解过程。可参考 `brute_solver.py` 的接口实现方式。
    - 可自由选择搜索算法，包括但不限于课堂或教材中介绍的方法。
3. **评估标准**：
    - **正确性**：求解器必须能正确解决给定的数独问题。
    - **效率**：在保证正确性的前提下，求解步骤越少越好。
4. **提交内容**：
    - 你的 `solver.py` 文件。
    - 通过 Overleaf 提交报告，说明所用算法、优化策略及性能评估。

## `solver.py` 文件要求

`solver.py` 文件需包含一个名为 `SudokuSolver` 的类，并实现以下内容：

```python
class SudokuSolver:
    def __init__(self, board):
        """
        初始化函数。
        :param board: 一个 9x9 的二维列表，表示数独的初始状态。空格用 0 表示。
        """
        self.steps = 0
        pass

    def load_board(self, board, possible_values=None):
        pass

    def solve_step(self, callback=None):
        """
        单步求解数独。
        :param callback: (可选) 回调函数，用于每一步求解后更新游戏状态。
                         回调函数应接受四个参数：
                         - board: 当前数独的 9x9 二维列表。
                         - possible_values: 一个 9x9 的二维列表，每个元素是一个集合，表示该单元格可能的取值。
                         - steps: 当前已执行的步骤数。
                         - current_cell: 当前正在处理的单元格坐标 (row, col)。
        :return: 一个字典，包含以下键：
                 - "status": 字符串，表示求解状态，可为 "solved"（已解决）、"no_solution"（无解）、或 "progress"（进行中）。
                 - "board": （仅当 status 为 "solved" 或 "progress" 时）当前数独的 9x9 二维列表。
                 - "cell": （仅当 status 为 "progress" 时）当前正在处理的单元格坐标 (row, col)。
                 - "value": （仅当 status 为 "progress" 时）当前单元格尝试填充的数字。
        """
        self.steps += 1
        pass
```

## 代码文件结构

- `main.py`：Pygame GUI 游戏主程序入口。
- `main_cli.py`：命令行界面（CLI）游戏主程序入口。
- `sudoku_game.py`：数独游戏逻辑，包括选择单元格、输入数字、检查冲突、撤销重做等。
- `gui.py`：Pygame GUI 绘制代码，包括网格、数字、按钮等。
- `brute_solver.py`：暴力回溯法实现的数独求解器（CLI 参考）。
- `game_setting.py`：游戏设置，如颜色、尺寸等常量。
- `requirements.txt`：项目依赖的 Python 库。
- `task/sudoku_*.txt`：数独谜题文件，用于加载到游戏中。
- `solution/*.txt`：对应的数独答案文件，用于测试结果（数独不一定唯一解）。

## 依赖安装

请使用以下命令安装项目依赖：

```bash
pip install -r requirements.txt
```

## 使用方法

### GUI 界面

1. 运行 `main.py` 启动 GUI 游戏：

    ```bash
    python main.py
    ```

2. 操作说明
    - 鼠标点击选择单元格。
    - 键盘输入数字 1-9 填充单元格，输入 0 或 BackSpace 清除单元格。
    - "Auto" 按钮：自动求解。
    - "Pause" 按钮：暂停/恢复自动求解。
    - "Reset" 按钮：重置游戏。
    - "Save" 按钮：保存当前数独到文件。
    - "Step" 按钮：单步求解。
    - "Back" 按钮：撤销上一步操作。
    - "Skip" 按钮：跳过动画直接显示结果。
    - 快捷键 Ctrl+Z 撤销，Ctrl+Y 重做。

### 命令行界面（CLI，无 GUI）

1. 运行 `main_cli.py` 启动 CLI 游戏：

    ```bash
    python main_cli.py
    ```

2. 操作说明
    - 程序将自动加载 `task/sudoku_easy.txt` 中的数独谜题。
    - 求解器会逐步求解，并每 500 步打印一次进度。
    - 求解完成后，显示结果和总步骤数。

## 数独谜题文件格式

数独谜题文件应包含 9 行，每行 9 个数字或下划线，用空格分隔。下划线表示空格。例如：

```
5 3 _ _ 7 _ _ _ _
6 _ _ 1 9 5 _ _ _
_ 9 8 _ _ _ _ 6 _
8 _ _ _ 6 _ _ _ 3
4 _ _ 8 _ 3 _ _ 1
7 _ _ _ 2 _ _ _ 6
_ 6 _ _ _ _ 2 8 _
_ _ _ 4 1 9 _ _ 5
_ _ _ _ 8 _ _ 7 9
```

## 求解器算法说明

- **`brute_solver.py`**：使用纯暴力回溯法，尝试所有可能的数字组合，直到找到解决方案。
- **`solver.py`**：你实现的数独求解器，可采用更高效的算法。
