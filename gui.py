# gui.py
import pygame
from game_setting import *

pygame.init()
font = pygame.font.SysFont(None, 36)
small_font = pygame.font.SysFont(None, 20)
tiny_font = pygame.font.SysFont(None, 12)
screen = pygame.display.set_mode((WIDTH, HEIGHT))

class SudokuGUI:
    def __init__(self, game):
        self.game = game
        self.current_cell = None

    # ---------- 绘制 ----------
    def draw_grid(self):
        screen.fill(WHITE)
        for i in range(10):
            thick = 3 if i % 3 == 0 else 1
            pygame.draw.line(screen, BLACK, (0, i * CELL_SIZE), (9 * CELL_SIZE, i * CELL_SIZE), thick)
            pygame.draw.line(screen, BLACK, (i * CELL_SIZE, 0), (i * CELL_SIZE, 9 * CELL_SIZE), thick)

    def draw_numbers(self):
        for i in range(9):
            for j in range(9):
                if self.game.board[i][j] != 0:
                    color = BLACK if self.game.original[i][j] != 0 else BLUE
                    txt = font.render(str(self.game.board[i][j]), True, color)
                    rect = txt.get_rect(center=(j * CELL_SIZE + CELL_SIZE // 2, i * CELL_SIZE + CELL_SIZE // 2))
                    screen.blit(txt, rect)

    def draw_possible_values(self):
        for i in range(9):
            for j in range(9):
                if self.game.board[i][j] == 0 and self.game.possible_values[i][j]:
                    for num in self.game.possible_values[i][j]:
                        row_small = (num - 1) // 3
                        col_small = (num - 1) % 3
                        x = j * CELL_SIZE + col_small * (CELL_SIZE // 3) + CELL_SIZE // 6
                        y = i * CELL_SIZE + row_small * (CELL_SIZE // 3) + CELL_SIZE // 6
                        screen.blit(tiny_font.render(str(num), True, DARK_GRAY), (x, y))

    def draw_selected(self):
        if self.game.selected:
            r, c = self.game.selected
            pygame.draw.rect(screen, LIGHT_GREEN, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    def draw_conflicts(self):
        for r, c in self.game.conflicts:
            pygame.draw.rect(screen, LIGHT_RED, (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    def draw_hint_panel(self):
        x0 = 9 * CELL_SIZE + 20
        w = WIDTH - x0 - 20
        pygame.draw.rect(screen, HINT_BG, (x0, 20, w, 9 * CELL_SIZE - 40))
        pygame.draw.rect(screen, BLACK, (x0, 20, w, 9 * CELL_SIZE - 40), 2)
        screen.blit(small_font.render("Hint", True, BLACK), (x0 + 10, 30))
        if self.game.hint_cell:
            r, c = self.game.hint_cell
            screen.blit(small_font.render(f"Selected: ({r+1},{c+1})", True, BLACK), (x0 + 10, 70))
            if self.game.hint_values:
                screen.blit(small_font.render(f"Possible: {sorted(self.game.hint_values)}", True, BLUE), (x0 + 10, 100))
                for num in range(1, 10):
                    rs = (num - 1) // 3
                    cs = (num - 1) % 3
                    xx = x0 + 20 + cs * 40
                    yy = 150 + rs * 40
                    if num in self.game.hint_values:
                        pygame.draw.rect(screen, (173, 216, 230), (xx, yy, 30, 30))
                    screen.blit(small_font.render(str(num), True, BLACK), (xx + 10, yy + 5))
            else:
                screen.blit(small_font.render("No valid number", True, (255, 0, 0)), (x0 + 10, 100))
        else:
            screen.blit(small_font.render("Select an empty cell", True, BLACK), (x0 + 10, 70))

    def draw_buttons(self):
        y = HEIGHT - 50
        bw, gap = 90, 10          # 7 个按钮，宽度压到 90
        total = 7 * bw + 6 * gap
        x0 = (WIDTH - total) // 2
        colors = [(173, 216, 230), (255, 200, 0), (60, 179, 113),
                (147, 112, 219), (255, 255, 0), (255, 150, 150),
                (100, 149, 237)]
        texts  = ["Auto", "Pause", "Reset", "Save", "Step", "Back", "Skip"]
        for i, (c, t) in enumerate(zip(colors, texts)):
            r = pygame.Rect(x0 + i * (bw + gap), y, bw, 40)
            pygame.draw.rect(screen, c, r)
            txt = small_font.render(t, True, BLACK)
            screen.blit(txt, txt.get_rect(center=r.center))

    def draw_steps(self):
        text = f"Steps: {self.game.solver_steps}"
        screen.blit(small_font.render(text, True, BLACK), (20, HEIGHT - 90))

    def draw_message(self):
        import time
        if self.game.message and time.time() < self.game.message_time:
            txt = small_font.render(self.game.message, True, (0, 255, 0))
            screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, HEIGHT - 130))

    def draw(self):
        self.draw_grid()
        self.draw_conflicts()
        self.draw_selected()
        self.draw_possible_values()
        self.draw_numbers()
        self.draw_hint_panel()
        self.draw_buttons()
        self.draw_steps()
        self.draw_message()

    # ---------- 外部更新 ----------
    def update_board(self, board, possible_values, solver_steps=None, current_cell=None):
        self.game.board = board
        self.game.possible_values = possible_values
        if solver_steps is not None:
            # 不直接修改game的solver_steps，因为它现在是一个属性
            pass
        self.current_cell = current_cell