# sudoku_game.py
import copy
import time

class SudokuGame:
    def __init__(self, board, solver):
        self.original = copy.deepcopy(board)
        self.board = copy.deepcopy(self.original)
        self.solver = solver
        self.selected = None
        self.conflicts = set()
        self.solved = False
        self.message = ""
        self.message_time = 0

        # 求解器
        self.auto_active = False
        self.paused = False
        self.skip_animation = False

        # hint - 提前初始化这些属性
        self.hint_cell = None
        self.hint_values = set()

        # 历史 - 使用两个列表分别存储操作和撤销
        self.action_history = []  # 存储所有操作
        self.undo_history = []     # 存储撤销操作
        self.total_steps = 0  # 总步骤数（所有操作都计入）
        self.possible_values = [[set(range(1, 10)) for _ in range(9)] for _ in range(9)]
        self.initialize_possible_values()

    # ---------- 初始化 ----------
    def initialize_possible_values(self):
        for i in range(9):
            for j in range(9):
                if self.board[i][j] != 0:
                    self.possible_values[i][j] = set()
                    self.update_possible_values(i, j, self.board[i][j])
        # 保存初始状态
        self.save_state("init")

    # ---------- 历史 ----------
    def save_state(self, action_type="action"):
        state = {
            "board": copy.deepcopy(self.board),
            "possible_values": copy.deepcopy(self.possible_values),
            "conflicts": copy.deepcopy(self.conflicts),
            "selected": self.selected,
            "hint_cell": self.hint_cell,
            "hint_values": self.hint_values.copy(),
            "total_steps": self.total_steps,
            "action_type": action_type,
        }
        
        if action_type == "undo":
            self.undo_history.append(state)
        else:
            self.action_history.append(state)
        
        # 限制历史记录长度
        if len(self.action_history) > 100:
            self.action_history.pop(0)
        if len(self.undo_history) > 50:
            self.undo_history.pop(0)

    def update_possible_values(self, row, col, num):
        for j in range(9):
            if j != col and num in self.possible_values[row][j]:
                self.possible_values[row][j].discard(num)
        for i in range(9):
            if i != row and num in self.possible_values[i][col]:
                self.possible_values[i][col].discard(num)
        start_row, start_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(start_row, start_row + 3):
            for j in range(start_col, start_col + 3):
                if (i != row or j != col) and num in self.possible_values[i][j]:
                    self.possible_values[i][j].discard(num)

    def calulate_possible_values(self):
        self.possible_values = [[set(range(1, 10)) for _ in range(9)] for _ in range(9)]
        for i in range(9):
            for j in range(9):
                if self.board[i][j] != 0:
                    self.possible_values[i][j] = set()
                    self.update_possible_values(i, j, self.board[i][j])
                    
    
    # ---------- 重置 ----------
    def reset(self):
        self.board = copy.deepcopy(self.original)
        self.selected = None
        self.conflicts = set()
        self.solved = False
        self.message = ""
        self.auto_active = False
        self.paused = False
        self.skip_animation = False

        # hint - 提前初始化这些属性
        self.hint_cell = None
        self.hint_values = set()

        # 历史 - 使用两个列表分别存储操作和撤销
        self.action_history = []  # 存储所有操作
        self.undo_history = []     # 存储撤销操作
        self.total_steps = 0  # 总步骤数（所有操作都计入）
        self.possible_values = [[set(range(1, 10)) for _ in range(9)] for _ in range(9)]
        self.initialize_possible_values()
        # 重置求解器
        self.solver = type(self.solver)(self.board) 
        
    # ---------- 选中 ----------
    def select_cell(self, pos):
        x, y = pos
        if y < 9 * 60 and x < 9 * 60:
            self.selected = (y // 60, x // 60)
            self.update_hint()
            return True
        return False

    # ---------- 统一落子入口 ----------
    def place_number(self, row, col, num, source="user"):
        if self.board[row][col] != 0 or self.original[row][col] != 0:
            return False
        
        # 保存当前状态
        self.save_state()
        
        self.board[row][col] = num
        self.possible_values[row][col] = set()
        self.update_possible_values(row, col, num)
        
        # 增加总步骤数
        self.total_steps += 1
        
        self.check_conflicts()
        self.update_hint()
        return True

    # ---------- 用户输入 ----------
    def input_number(self, num):
        if not self.selected or self.solved:
            return False
        row, col = self.selected
        return self.place_number(row, col, num, "user")

    # ---------- 用户清除 ----------
    def clear_cell(self):
        if not self.selected or self.solved:
            return False
        row, col = self.selected
        if self.original[row][col] != 0:
            return False
        
        # 保存当前状态
        self.save_state()
        
        self.board[row][col] = 0
        self.possible_values[row][col] = set(range(1, 10))
        # 重算 possible
        for i in range(9):
            for j in range(9):
                if self.board[i][j] != 0:
                    self.update_possible_values(i, j, self.board[i][j])
        
        # 增加总步骤数
        self.total_steps += 1
        
        self.check_conflicts()
        self.update_hint()
        return True

    # ---------- 冲突检测 ----------
    def check_conflicts(self):
        self.conflicts.clear()
        for r in range(9):
            seen = {}
            for c in range(9):
                n = self.board[r][c]
                if n != 0:
                    seen.setdefault(n, []).append((r, c))
            for lst in seen.values():
                if len(lst) > 1:
                    self.conflicts.update(lst)
        for c in range(9):
            seen = {}
            for r in range(9):
                n = self.board[r][c]
                if n != 0:
                    seen.setdefault(n, []).append((r, c))
            for lst in seen.values():
                if len(lst) > 1:
                    self.conflicts.update(lst)
        for br in range(0, 9, 3):
            for bc in range(0, 9, 3):
                seen = {}
                for r in range(br, br + 3):
                    for c in range(bc, bc + 3):
                        n = self.board[r][c]
                        if n != 0:
                            seen.setdefault(n, []).append((r, c))
                for lst in seen.values():
                    if len(lst) > 1:
                        self.conflicts.update(lst)

    # ---------- 撤销 ----------
    def undo_last_step(self):
        if not self.action_history:  # 没有可撤销的操作
            self.show_message("Nothing to undo!")
            return False
            
        # 获取最后一个操作的状态并恢复
        last_state = self.action_history.pop()
        
        # 应用上一个状态
        self.board = last_state["board"]
        self.possible_values = last_state["possible_values"]
        self.conflicts = last_state["conflicts"]
        self.selected = last_state["selected"]
        self.hint_cell = last_state["hint_cell"]
        self.hint_values = last_state["hint_values"]
        self.total_steps = last_state["total_steps"]
        
        # 更新求解器状态
        self.solver.load_board(self.board, self.possible_values)
        
        # 检查游戏是否完成
        self.solved = self.is_complete()
        
        # 更新提示信息
        self.calulate_possible_values()
        self.update_hint()
        
        self.show_message("Undone!")
        return True

    # ---------- 重做 ----------
    def redo_last_step(self):
        if not self.undo_history:  # 没有可重做的操作
            self.show_message("Nothing to redo!")
            return False
            
        # 获取最后一个撤销的状态并恢复
        last_redo = self.undo_history.pop()
        
        # 应用状态
        self.board = last_redo["board"]
        self.possible_values = last_redo["possible_values"]
        self.conflicts = last_redo["conflicts"]
        self.selected = last_redo["selected"]
        self.hint_cell = last_redo["hint_cell"]
        self.hint_values = last_redo["hint_values"]
        self.total_steps = last_redo["total_steps"]
        
        # 更新求解器状态
        self.solver.load_board(self.board, self.possible_values)
        
        # 检查游戏是否完成
        self.solved = self.is_complete()
        
        # 更新提示信息
        self.calulate_possible_values()
        self.update_hint()
        
        self.show_message("Redone!")
        return True

    # ---------- 求解 ----------
    def start_auto_solve(self, callback=None):
        self.auto_active = True
        self.paused = False
        self.solver_callback = callback

    def toggle_pause(self):
        if self.auto_active:
            self.paused = not self.paused
            self.show_message("Paused" if self.paused else "Resumed")

    def single_step(self, callback=None):
        if self.solved:
            return
            
        # 保存当前状态
        self.save_state()
        
        # 让 solver 走一步
        res = self.solver.solve_step(callback=None)
        if res["status"] == "solved":
            self.solved = True
            self.auto_active = False
            self.show_message(f"Solved in {self.total_steps} steps!")
        elif res["status"] == "no_solution":
            self.auto_active = False
            self.show_message("No solution!")
        elif res["status"] == "progress":
            # 更新游戏状态
            row, col, val = res["cell"][0], res["cell"][1], res["value"]
            self.board[row][col] = val
            # self.possible_values[row][col] = set()
            # self.update_possible_values(row, col, val)
            self.calulate_possible_values()
            
            # 增加总步骤数
            self.total_steps += 1
            
            # 检查冲突和更新提示
            self.check_conflicts()
            self.update_hint()
            
        # 检查是否完成
        if self.is_complete():
            self.solved = True
            self.show_message("Congratulations! You solved it!")
            
        if callback:
            callback(self.board, self.possible_values, self.total_steps, self.solver.current_cell)

    def step_auto_solve(self):
        if not self.auto_active or self.paused:
            return
        self.single_step(self.solver_callback)

    def skip_to_solution(self):
        self.skip_animation = True
        while not self.solved:
            self.single_step(None)
        self.skip_animation = False
        self.show_message(f"Skipped to solution! ({self.total_steps} steps)")

    # ---------- hint ----------
    def update_hint(self):
        if not self.selected:
            self.hint_cell = None
            self.hint_values = set()
            return
        row, col = self.selected
        if self.board[row][col] != 0:
            self.hint_cell = None
            self.hint_values = set()
        else:
            self.hint_cell = (row, col)
            self.hint_values = self.possible_values[row][col].copy()

    # ---------- 完成检测 ----------
    def is_complete(self):
        return all(self.board[i][j] != 0 for i in range(9) for j in range(9)) and not self.conflicts

    def show_message(self, msg, duration=2):
        self.message = msg
        self.message_time = time.time() + duration

    # ---------- 获取步骤计数 ----------
    @property
    def solver_steps(self):
        return self.total_steps