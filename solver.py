# solver.py
import copy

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