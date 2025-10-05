# brute_solver.py
import copy

class SudokuSolver:
    """
    暴力回溯版数独求解器。
    对外接口与 solver.py 完全一致：
        solve_step(callback=None) -> dict
    调用方循环调用 solve_step 直至返回 status 为 'solved' / 'no_solution'。
    """
    def __init__(self, board):
        self.original_board = copy.deepcopy(board)
        self.board          = copy.deepcopy(board)
        self.stack          = []   # (board, row, col, tried_nums)
        self.steps          = 0
        self.current_cell   = None
        self.solution_path  = []
        
    def load_board(self, board, possible_values=None):
        self.board = copy.deepcopy(board)
        self.stack = []
        self.steps = 0
        self.current_cell = None
        self.solution_path = []

    # ---------- 工具 ----------
    def _find_empty(self, bd):
        """返回第一个空格 (r,c)，若无则返回 None"""
        for r in range(9):
            for c in range(9):
                if bd[r][c] == 0:
                    return (r, c)
        return None

    def _is_valid(self, bd, r, c, num):
        """在 bd 的 (r,c) 放 num 是否合法"""
        if num in bd[r]:
            return False
        if any(bd[i][c] == num for i in range(9)):
            return False
        br, bc = 3 * (r // 3), 3 * (c // 3)
        for i in range(br, br + 3):
            for j in range(bc, bc + 3):
                if bd[i][j] == num:
                    return False
        return True

    # ---------- 单步接口 ----------
    def solve_step(self, callback=None):
        """
        单步暴力回溯。
        返回 dict：
          {'status': 'solved',   'board': ...}
          {'status': 'no_solution'}
          {'status': 'progress', 'board': ..., 'cell': (r,c), 'value': v}
        """
        self.steps += 1

        # 1. 已解完
        empty = self._find_empty(self.board)
        if empty is None:
            return {"status": "solved", "board": self.board}

        r, c = empty
        self.current_cell = (r, c)

        # 2. 若栈顶不是当前状态，则压入初始状态
        if not self.stack or self.stack[-1][:2] != (r, c):
            state = (copy.deepcopy(self.board), r, c, set())
            self.stack.append(state)

        board, row, col, tried = self.stack[-1]

        # 3. 顺序试 1-9
        for num in range(1, 10):
            if num in tried:
                continue
            tried.add(num)
            if self._is_valid(self.board, r, c, num):
                # 落子
                self.board[r][c] = num
                self.solution_path.append((r, c, num, "fill"))
                if callback:
                    callback(self.board, None, self.steps, self.current_cell)
                return {"status": "progress", "board": self.board,
                        "cell": self.current_cell, "value": num}
            # 不合法则继续

        # 4. 1-9 都失败，回溯
        return self._backtrack(callback)

    # ---------- 回溯 ----------
    def _backtrack(self, callback=None):
        while self.stack:
            # 弹出当前状态
            board, r, c, tried = self.stack.pop()
            
            # 清理当前棋盘状态（重要：确保回溯时棋盘被正确重置）
            self.board = copy.deepcopy(board)
            
            # 找剩余可试数字
            remaining = [n for n in range(1, 10) if n not in tried]
            for num in remaining:
                if self._is_valid(self.board, r, c, num):  # 使用 self.board 而不是 board
                    # 落子并生成新状态
                    self.board[r][c] = num
                    self.solution_path.append((r, c, num, "fill"))
                    self.current_cell = (r, c)
                    # 压回栈（已更新 tried）
                    tried.add(num)
                    self.stack.append((copy.deepcopy(self.board), r, c, tried))
                    if callback:
                        callback(self.board, None, self.steps, self.current_cell)
                    return {"status": "progress", "board": self.board,
                            "cell": self.current_cell, "value": num}
                tried.add(num)
            # 本格无路，继续弹栈（相当于重置当前格，向上回溯）
        # 栈空则无解
        return {"status": "no_solution"}