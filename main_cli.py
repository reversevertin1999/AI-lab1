# main_cli.py
import time
# You should uncomment next line to turn on your own solver
# from solver import SudokuSolver
from brute_solver import SudokuSolver as BruteSolver
from solver import SudokuSolver as MySolver

def load_board(path):
    with open(path) as f:
        return [[int(x) if x != '_' else 0 for x in line.split()] for line in f if line.strip()]

def print_board(board):
    for r in range(9):
        line = " ".join(str(board[r][c]) if board[r][c] != 0 else "_" for c in range(9))
        print(line)
    print()

def main():
    board = load_board("task/sudoku_bonus.txt")
    print("Original board:")
    print_board(board)

    solver = BruteSolver(board)
    mysolver = MySolver(board)

    # 一次性求解（带简单进度回调）
    def progress_cb(brd, poss, steps, cell):
        # 可选：每 500 步打印一次进度
        if steps % 500 == 0:
            print(f"Step {steps}...")
    '''
    # 持续单步直到解决或失败
    while True:
        res = solver.solve_step(callback=progress_cb)
        if res["status"] == "solved":
            print("Solved!")
            print_board(res["board"])
            print(f"Total steps: {solver.steps}")
            break
        elif res["status"] == "no_solution":
            print("No solution exists!")
            break
    print("\n")
    '''    
    while True:
        res = mysolver.solve_step(callback=progress_cb)
        if res["status"] == "solved":
            print("My Solver Solved!")
            print_board(res["board"])
            print(f"Total steps: {mysolver.steps}")
            break
        elif res["status"] == "no_solution":
            print("My Solver No solution exists!")
            break

if __name__ == "__main__":
    main()