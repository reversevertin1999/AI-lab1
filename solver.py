# solver.py
import copy

class SudokuSolver:
    def __init__(self, board):
        """
        初始化函数。
        :param board: 一个 9x9 的二维列表，表示数独的初始状态。空格用 0 表示。
        """
        self.steps = 0
        self.original_board = copy.deepcopy(board)
        self.board = copy.deepcopy(board)
        self.possible_values = [[set() for _ in range(9)] for _ in range(9)]
        self.stack = []  # 用于回溯的栈
        self.current_cell = None
        self.solution_path = []
        self._initialize_possible_values()

    def load_board(self, board, possible_values=None):
        """加载新的数独板"""
        self.board = copy.deepcopy(board)
        self.possible_values = [[set() for _ in range(9)] for _ in range(9)]
        self.stack = []
        self.steps = 0
        self.current_cell = None
        self.solution_path = []
        self._initialize_possible_values()

    def _initialize_possible_values(self):
        """初始化每个空格的可能值"""
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    self.possible_values[r][c] = self._get_possible_values(r, c)
                else:
                    self.possible_values[r][c] = set()

    def _get_possible_values(self, r, c):
        """获取指定位置的所有可能值"""
        if self.board[r][c] != 0:
            return set()
        
        possible = set(range(1, 10))
        
        # 排除行中已有的数字
        for col in range(9):
            if self.board[r][col] != 0:
                possible.discard(self.board[r][col])
        
        # 排除列中已有的数字
        for row in range(9):
            if self.board[row][c] != 0:
                possible.discard(self.board[row][c])
        
        # 排除3x3宫格中已有的数字
        box_r, box_c = 3 * (r // 3), 3 * (c // 3)
        for i in range(box_r, box_r + 3):
            for j in range(box_c, box_c + 3):
                if self.board[i][j] != 0:
                    possible.discard(self.board[i][j])
        
        return possible

    def _update_possible_values(self, r, c, value):
        """在位置(r,c)放置value后，更新相关位置的可能值"""
        # 清除同行、同列、同宫格中该数字的可能性
        for col in range(9):
            self.possible_values[r][col].discard(value)
        
        for row in range(9):
            self.possible_values[row][c].discard(value)
        
        box_r, box_c = 3 * (r // 3), 3 * (c // 3)
        for i in range(box_r, box_r + 3):
            for j in range(box_c, box_c + 3):
                self.possible_values[i][j].discard(value)
        
        # 清除当前位置的可能值
        self.possible_values[r][c] = set()

    def _find_naked_singles(self):
        """寻找裸单元（只有一个可能值的空格）"""
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0 and len(self.possible_values[r][c]) == 1:
                    return r, c, list(self.possible_values[r][c])[0]
        return None

    def _find_hidden_singles(self):
        """寻找隐含单元（在行、列或宫内唯一可能的数字）"""
        # 检查行
        for r in range(9):
            for num in range(1, 10):
                possible_cols = []
                for c in range(9):
                    if self.board[r][c] == 0 and num in self.possible_values[r][c]:
                        possible_cols.append(c)
                if len(possible_cols) == 1:
                    return r, possible_cols[0], num
        
        # 检查列
        for c in range(9):
            for num in range(1, 10):
                possible_rows = []
                for r in range(9):
                    if self.board[r][c] == 0 and num in self.possible_values[r][c]:
                        possible_rows.append(r)
                if len(possible_rows) == 1:
                    return possible_rows[0], c, num
        
        # 检查3x3宫格
        for box_r in range(0, 9, 3):
            for box_c in range(0, 9, 3):
                for num in range(1, 10):
                    possible_cells = []
                    for i in range(box_r, box_r + 3):
                        for j in range(box_c, box_c + 3):
                            if self.board[i][j] == 0 and num in self.possible_values[i][j]:
                                possible_cells.append((i, j))
                    if len(possible_cells) == 1:
                        return possible_cells[0][0], possible_cells[0][1], num
        
        return None

    def _find_best_cell(self):
        """使用MRV启发式寻找最佳的空格进行填充"""
        min_possibilities = 10
        best_cell = None
        
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    num_possibilities = len(self.possible_values[r][c])
                    if num_possibilities == 0:
                        # 无解的情况
                        return None
                    if num_possibilities < min_possibilities:
                        min_possibilities = num_possibilities
                        best_cell = (r, c)
        
        return best_cell

    def _is_solved(self):
        """检查数独是否已解决"""
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    return False
        return True

    def _has_contradiction(self):
        """检查是否存在矛盾（空格但无可能值）"""
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0 and len(self.possible_values[r][c]) == 0:
                    return True
        return False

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

        # 检查是否已解决
        if self._is_solved():
            return {"status": "solved", "board": self.board}

        # 检查是否存在矛盾
        if self._has_contradiction():
            return self._backtrack(callback)

        # 优先处理裸单元
        naked_single = self._find_naked_singles()
        if naked_single:
            r, c, value = naked_single
            self.current_cell = (r, c)
            self.board[r][c] = value
            self._update_possible_values(r, c, value)
            self.solution_path.append((r, c, value, "naked_single"))
            
            if callback:
                callback(self.board, self.possible_values, self.steps, self.current_cell)
            
            return {"status": "progress", "board": self.board, 
                   "cell": self.current_cell, "value": value}

        # 处理隐含单元
        hidden_single = self._find_hidden_singles()
        if hidden_single:
            r, c, value = hidden_single
            self.current_cell = (r, c)
            self.board[r][c] = value
            self._update_possible_values(r, c, value)
            self.solution_path.append((r, c, value, "hidden_single"))
            
            if callback:
                callback(self.board, self.possible_values, self.steps, self.current_cell)
            
            return {"status": "progress", "board": self.board, 
                   "cell": self.current_cell, "value": value}

        # 如果没有明显的单元，使用回溯搜索
        return self._search_step(callback)

    def _search_step(self, callback=None):
        """执行搜索步骤（带回溯）"""
        # 选择最佳的空格
        best_cell = self._find_best_cell()
        if best_cell is None:
            return self._backtrack(callback)

        r, c = best_cell
        self.current_cell = (r, c)

        # 检查栈顶是否是当前状态
        if not self.stack or self.stack[-1]['cell'] != (r, c):
            # 保存当前状态到栈
            state = {
                'board': copy.deepcopy(self.board),
                'possible_values': copy.deepcopy(self.possible_values),
                'cell': (r, c),
                'tried_values': set(),
                'remaining_values': list(self.possible_values[r][c])
            }
            self.stack.append(state)

        current_state = self.stack[-1]
        
        # 尝试下一个可能的值
        for value in current_state['remaining_values']:
            if value not in current_state['tried_values']:
                current_state['tried_values'].add(value)
                
                # 尝试这个值
                self.board[r][c] = value
                self._update_possible_values(r, c, value)
                self.solution_path.append((r, c, value, "search"))
                
                if callback:
                    callback(self.board, self.possible_values, self.steps, self.current_cell)
                
                return {"status": "progress", "board": self.board, 
                       "cell": self.current_cell, "value": value}

        # 所有值都尝试过了，需要回溯
        return self._backtrack(callback)

    def _backtrack(self, callback=None):
        """回溯到上一个状态"""
        while self.stack:
            current_state = self.stack[-1]
            
            # 还有未尝试的值
            remaining = [v for v in current_state['remaining_values'] 
                        if v not in current_state['tried_values']]
            
            if remaining:
                # 恢复状态并尝试下一个值
                self.board = copy.deepcopy(current_state['board'])
                self.possible_values = copy.deepcopy(current_state['possible_values'])
                
                r, c = current_state['cell']
                self.current_cell = (r, c)
                value = remaining[0]
                current_state['tried_values'].add(value)
                
                # 尝试这个值
                self.board[r][c] = value
                self._update_possible_values(r, c, value)
                self.solution_path.append((r, c, value, "backtrack"))
                
                if callback:
                    callback(self.board, self.possible_values, self.steps, self.current_cell)
                
                return {"status": "progress", "board": self.board, 
                       "cell": self.current_cell, "value": value}
            else:
                # 这个状态已经没有可尝试的值了，弹出栈
                self.stack.pop()

        # 栈空了，无解
        return {"status": "no_solution"}