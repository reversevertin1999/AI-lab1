import pygame
import sys
from sudoku_game import SudokuGame
from gui import SudokuGUI
from game_setting import *
# You should uncomment next line to turn on your own solver
# from solver import SudokuSolver
from brute_solver import SudokuSolver as BruteSolver

pygame.init()
clock = pygame.time.Clock()

easy_sudoku = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
]

def load_sudoku(filename):
    try:
        with open(filename) as f:
            return [[int(x) if x != '_' else 0 for x in line.split()] for line in f if line.strip()]
    except FileNotFoundError:
        print(f"File {filename} not found. Using default simple puzzle.")
        return easy_sudoku
        

def save_sudoku(board, filename):
    with open(filename, 'w') as f:
        for row in board:
            f.write(" ".join(str(x) if x != 0 else '_' for x in row) + "\n")

def main():
    sudoku = load_sudoku("task/sudoku_easy.txt")
    solver = BruteSolver(sudoku)
    game = SudokuGame(sudoku, solver)
    gui = SudokuGUI(game)
    
    
    # 定义求解器回调函数
    def solver_callback(board, possible_values, steps, current_cell):
        gui.update_board(board, possible_values, steps, current_cell)
        gui.draw()
        pygame.display.flip()
        if not game.skip_animation:
            # pygame.time.delay(120)
            pass
    
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            # -------- 鼠标点击 --------
            if e.type == pygame.MOUSEBUTTONDOWN:
                x, y = e.pos
                if y >= HEIGHT - 50:          # 按钮栏
                    bw, gap = 90, 10
                    total = 7 * bw + 6 * gap
                    x0 = (WIDTH - total) // 2
                    idx = (x - x0) // (bw + gap)
                    if 0 <= idx <= 6:
                        name = ["Auto", "Pause", "Reset", "Save",
                                "Step", "Back", "Skip"][idx]
                        if name == "Auto":
                            game.start_auto_solve(solver_callback)
                        elif name == "Pause":
                            game.toggle_pause()
                        elif name == "Reset":
                            game.reset()
                            gui.update_board(game.board, game.possible_values, game.solver_steps)
                        elif name == "Save":
                            save_sudoku(game.board, "sudoku_solution.txt")
                            game.show_message("Saved!")
                        elif name == "Step":
                            game.single_step(solver_callback)
                        elif name == "Back":
                            if game.undo_last_step():
                                gui.update_board(game.board, game.possible_values, game.solver_steps)
                        elif name == "Skip":
                            game.skip_to_solution()
                else:
                    if game.select_cell((x, y)):
                        gui.update_board(game.board, game.possible_values, game.solver_steps)

            # -------- 键盘输入 --------
            if e.type == pygame.KEYDOWN and not game.solved:
                num = None
                # 主键盘 1-9
                if pygame.K_1 <= e.key <= pygame.K_9:
                    num = e.key - pygame.K_0
                # 小键盘 1-9
                elif pygame.K_KP1 <= e.key <= pygame.K_KP9:
                    num = e.key - pygame.K_KP0 + 10
                # 0 / BackSpace / 小键盘0 清除
                elif e.key in (pygame.K_0, pygame.K_BACKSPACE, pygame.K_KP0):
                    if game.clear_cell():
                        gui.update_board(game.board, game.possible_values, game.solver_steps)
                # Ctrl+Z 撤销
                elif e.key == pygame.K_z and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                    if game.undo_last_step():
                        gui.update_board(game.board, game.possible_values, game.solver_steps)
                # Ctrl+Y 重做
                elif e.key == pygame.K_y and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                    if game.redo_last_step():
                        gui.update_board(game.board, game.possible_values, game.solver_steps)

                if num is not None:
                    if game.input_number(num):
                        gui.update_board(game.board, game.possible_values, game.solver_steps)

        # -------- 自动步进（仅非暂停且非跳过） --------
        if game.auto_active and not game.paused and not game.skip_animation:
            game.step_auto_solve()

        if not game.solved and game.is_complete():
            game.solved = True
            game.show_message("Congratulations! You solved it!")

        gui.draw()
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()