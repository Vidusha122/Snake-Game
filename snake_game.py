import tkinter as tk
import random

# ─── Config ───────────────────────────────────────────────────────────────────
CELL  = 24           # grid cell size in pixels
DELAY = 120          # initial ms per frame
# W, H, COLS, ROWS are computed at runtime from screen dimensions

# ─── Colours ──────────────────────────────────────────────────────────────────
BG          = "#0a0f0a"
GRID_COLOR  = "#0f1a0f"
SNAKE_HEAD  = "#00ffaa"
SNAKE_BODY  = "#00cc88"
SNAKE_TRIM  = "#004433"
FOOD_COLOR  = "#ff4466"
FOOD_GLOW   = "#ff8899"
SCORE_FG    = "#00ffaa"
TEXT_COLOR  = "#e0ffe8"
DIM_COLOR   = "#3a5a3a"
PANEL_BG    = "#060d06"

class SnakeGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("🐍 Snake — Neon Edition")
        self.root.configure(bg=PANEL_BG)

        # ── Fullscreen setup ──────────────────────────────────────────────
        self.root.attributes('-fullscreen', True)
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()

        # Reserve ~90px for top panel + hint bar
        panel_h = 90
        global COLS, ROWS, W, H
        COLS = sw // CELL
        ROWS = (sh - panel_h) // CELL
        W    = COLS * CELL
        H    = ROWS * CELL

        # Toggle fullscreen with F11, exit with Escape
        self.root.bind('<F11>',    lambda e: self.root.attributes('-fullscreen',
                                      not self.root.attributes('-fullscreen')))
        self.root.bind('<Escape>', lambda e: self.root.attributes('-fullscreen', False))

        self._build_ui()
        self._init_game()
        self._bind_keys()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Top panel
        top = tk.Frame(self.root, bg=PANEL_BG, pady=8)
        top.pack(fill="x")

        left_f  = tk.Frame(top, bg=PANEL_BG)
        right_f = tk.Frame(top, bg=PANEL_BG)
        left_f.pack(side="left",  padx=20)
        right_f.pack(side="right",padx=20)

        tk.Label(left_f, text="SCORE", font=("Consolas",9,"bold"),
                 fg=DIM_COLOR, bg=PANEL_BG).pack(anchor="w")
        self.score_var = tk.StringVar(value="0")
        tk.Label(left_f, textvariable=self.score_var,
                 font=("Consolas",26,"bold"), fg=SCORE_FG, bg=PANEL_BG).pack(anchor="w")

        tk.Label(right_f, text="BEST", font=("Consolas",9,"bold"),
                 fg=DIM_COLOR, bg=PANEL_BG).pack(anchor="e")
        self.best_var = tk.StringVar(value="0")
        tk.Label(right_f, textvariable=self.best_var,
                 font=("Consolas",26,"bold"), fg=DIM_COLOR, bg=PANEL_BG).pack(anchor="e")

        # Level / speed indicator (centre)
        mid_f = tk.Frame(top, bg=PANEL_BG)
        mid_f.pack(expand=True)
        tk.Label(mid_f, text="🐍 SNAKE", font=("Consolas",14,"bold"),
                 fg=SNAKE_HEAD, bg=PANEL_BG).pack()
        self.level_var = tk.StringVar(value="LVL 1")
        tk.Label(mid_f, textvariable=self.level_var,
                 font=("Consolas",9,"bold"), fg=DIM_COLOR, bg=PANEL_BG).pack()

        # Canvas with border
        border = tk.Frame(self.root, bg=SNAKE_HEAD, padx=2, pady=2)
        border.pack(padx=16, pady=(0,16))
        self.cv = tk.Canvas(border, width=W, height=H, bg=BG,
                            highlightthickness=0, cursor="none")
        self.cv.pack()

        # Bottom hint
        tk.Label(self.root, text="Arrow keys / WASD  ·  P = Pause  ·  R = Restart",
                 font=("Consolas",8), fg=DIM_COLOR, bg=PANEL_BG).pack(pady=(0,8))

    # ── Game State ────────────────────────────────────────────────────────────
    def _init_game(self):
        self.snake      = [(COLS//2, ROWS//2)]
        self.direction  = (1, 0)
        self.next_dir   = (1, 0)
        self.score      = 0
        self.best       = getattr(self, 'best', 0)
        self.delay      = DELAY
        self.level      = 1
        self.paused     = False
        self.running    = True
        self.food       = self._place_food()
        self._draw_grid()
        self._loop()

    def _place_food(self):
        while True:
            pos = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            if pos not in self.snake:
                return pos

    # ── Key bindings ──────────────────────────────────────────────────────────
    def _bind_keys(self):
        dirs = {
            "Up":    (0,-1), "w": (0,-1), "W": (0,-1),
            "Down":  (0, 1), "s": (0, 1), "S": (0, 1),
            "Left":  (-1,0), "a": (-1,0), "A": (-1,0),
            "Right": (1, 0), "d": (1, 0), "D": (1, 0),
        }
        def on_key(e):
            k = e.keysym
            if k in dirs:
                nd = dirs[k]
                # prevent reversing
                if (nd[0] != -self.direction[0]) or (nd[1] != -self.direction[1]):
                    self.next_dir = nd
            elif k == "p" or k == "P":
                self._toggle_pause()
            elif k == "r" or k == "R":
                self.running = False
                self.root.after(50, self._restart)
        self.root.bind("<KeyPress>", on_key)

    def _toggle_pause(self):
        if not self.running: return
        self.paused = not self.paused
        if self.paused:
            self._draw_overlay("PAUSED", "Press P to continue", "#fbbf24")
        else:
            self._loop()

    def _restart(self):
        self.cv.delete("all")
        self._init_game()

    # ── Main loop ─────────────────────────────────────────────────────────────
    def _loop(self):
        if not self.running or self.paused:
            return
        self._step()
        self.root.after(self.delay, self._loop)

    def _step(self):
        self.direction = self.next_dir
        hx, hy = self.snake[0]
        dx, dy  = self.direction
        nx, ny  = hx + dx, hy + dy

        # Wall collision
        if nx < 0 or nx >= COLS or ny < 0 or ny >= ROWS:
            self._game_over(); return

        # Self collision
        if (nx, ny) in self.snake:
            self._game_over(); return

        self.snake.insert(0, (nx, ny))

        ate = (nx, ny) == self.food
        if ate:
            self.score += 10
            self.score_var.set(str(self.score))
            if self.score > self.best:
                self.best = self.score
                self.best_var.set(str(self.best))
            # Speed up every 50 pts
            self.level = self.score // 50 + 1
            self.level_var.set(f"LVL {self.level}")
            self.delay = max(55, DELAY - (self.level - 1) * 8)
            self.food  = self._place_food()
        else:
            self.snake.pop()

        self._render()

    # ── Drawing ───────────────────────────────────────────────────────────────
    def _draw_grid(self):
        for x in range(0, W, CELL):
            self.cv.create_line(x, 0, x, H, fill=GRID_COLOR, width=1)
        for y in range(0, H, CELL):
            self.cv.create_line(0, y, W, y, fill=GRID_COLOR, width=1)

    def _render(self):
        self.cv.delete("dynamic")

        # Food — outer glow + inner dot
        fx, fy = self.food
        x1, y1 = fx*CELL+2, fy*CELL+2
        x2, y2 = fx*CELL+CELL-2, fy*CELL+CELL-2
        self.cv.create_oval(x1-3, y1-3, x2+3, y2+3,
                            fill="", outline=FOOD_COLOR, width=1,
                            tags="dynamic")
        self.cv.create_oval(x1, y1, x2, y2, fill=FOOD_COLOR,
                            outline=FOOD_GLOW, width=2, tags="dynamic")
        # Shine
        self.cv.create_oval(x1+2, y1+2, x1+6, y1+6,
                            fill=FOOD_GLOW, outline="", tags="dynamic")

        # Snake body (reverse so head is on top)
        for i, (sx, sy) in enumerate(reversed(self.snake)):
            idx = len(self.snake) - 1 - i
            bx1, by1 = sx*CELL+1, sy*CELL+1
            bx2, by2 = sx*CELL+CELL-1, sy*CELL+CELL-1
            # Gradient-ish: head brightest, tail dimmest
            ratio  = idx / max(len(self.snake)-1, 1)
            color  = SNAKE_HEAD if idx == 0 else self._lerp_color(SNAKE_BODY, "#003322", ratio)
            self.cv.create_rectangle(bx1, by1, bx2, by2,
                                     fill=color, outline=SNAKE_TRIM,
                                     width=1, tags="dynamic")
            # Head details
            if idx == 0:
                # Eyes
                dx, dy = self.direction
                if dx == 1:   e1,e2 = (bx2-6,by1+4),(bx2-6,by2-4)
                elif dx == -1:e1,e2 = (bx1+6,by1+4),(bx1+6,by2-4)
                elif dy == -1:e1,e2 = (bx1+4,by1+6),(bx2-4,by1+6)
                else:         e1,e2 = (bx1+4,by2-6),(bx2-4,by2-6)
                for ex,ey in (e1,e2):
                    self.cv.create_oval(ex-2,ey-2,ex+2,ey+2,
                                        fill="#001a00", outline="", tags="dynamic")
                    self.cv.create_oval(ex-1,ey-1,ex+1,ey+1,
                                        fill="#ffffff", outline="", tags="dynamic")

    def _lerp_color(self, c1, c2, t):
        r1,g1,b1 = int(c1[1:3],16),int(c1[3:5],16),int(c1[5:7],16)
        r2,g2,b2 = int(c2[1:3],16),int(c2[3:5],16),int(c2[5:7],16)
        r = int(r1 + (r2-r1)*t)
        g = int(g1 + (g2-g1)*t)
        b = int(b1 + (b2-b1)*t)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _draw_overlay(self, title, subtitle, color="#00ffaa"):
        # Frosted panel
        px, py = W//2, H//2
        self.cv.create_rectangle(px-180, py-70, px+180, py+70,
                                 fill="#051005", outline=color,
                                 width=2, tags="dynamic")
        self.cv.create_text(px, py-24, text=title,
                            font=("Consolas",28,"bold"),
                            fill=color, tags="dynamic")
        self.cv.create_text(px, py+20, text=subtitle,
                            font=("Consolas",12),
                            fill=TEXT_COLOR, tags="dynamic")

    def _game_over(self):
        self.running = False
        msg = f"Score: {self.score}   Best: {self.best}"
        self._draw_overlay("GAME OVER", f"{msg}  ·  R to restart", FOOD_COLOR)

# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    root.resizable(False, False)
    app = SnakeGame(root)
    root.mainloop()
