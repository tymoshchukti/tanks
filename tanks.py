import tkinter as tk
from tkinter import font as tkfont
import math

W, H = 800, 480
GRAVITY = 0.13
FPS = 16
GROUND_Y = int(H * 0.70)

SKY_COL = "#1a2e1a"
GROUND_COL = "#2d5a1b"
GROUND_LIN = "#4a8c2a"
TANK1_COL = "#4fc3f7"
TANK2_COL = "#ef9a9a"
BULLET_COL = "#ffeb3b"
TEXT_COL = "#e0e0e0"
PANEL_BG = "#1e2d1e"
PANEL_FG = "#cccccc"
ACTIVE_BG = "#253525"
BTN_BG = "#2a3a2a"
BTN_FG = "#c8e6c9"
BTN_FIRE = "#b71c1c"
BTN_FIRE_FG = "#ffcdd2"


class TanksGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🎯 Гра Танки")
        self.root.configure(bg=PANEL_BG)
        self.root.resizable(False, False)
        self.animating = False
        self._build_ui()
        self.init_game()

    def _build_ui(self):
        title_f = tkfont.Font(family="Helvetica", size=13, weight="bold")
        label_f = tkfont.Font(family="Helvetica", size=10)
        small_f = tkfont.Font(family="Helvetica", size=9)

        top = tk.Frame(self.root, bg=PANEL_BG)
        top.pack(fill=tk.X, padx=10, pady=(8, 0))

        # Tank 1 panel
        self.p1_frame = tk.LabelFrame(top, text=" 🟦 Танк 1 (Синій) ",
                                      bg=PANEL_BG, fg=TANK1_COL,
                                      font=title_f, bd=1, relief=tk.RIDGE)
        self.p1_frame.pack(side=tk.LEFT, padx=(0, 6), pady=4, fill=tk.Y)
        self.angle1_var = tk.IntVar(value=45)
        self.power1_var = tk.IntVar(value=50)
        self.sliders1 = []
        self._ctrl(self.p1_frame, "Кут гармати:", self.angle1_var, 5, 175, label_f, small_f, "°", self.sliders1)
        self._ctrl(self.p1_frame, "Сила пострілу:", self.power1_var, 10, 100, label_f, small_f, "", self.sliders1)

        # Centre
        mid = tk.Frame(top, bg=PANEL_BG)
        mid.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        self.status_lbl = tk.Label(mid, text="", bg=PANEL_BG, fg=TEXT_COL,
                                   font=label_f, wraplength=160, justify=tk.CENTER)
        self.status_lbl.pack(pady=(4, 6))
        self.fire_btn = tk.Button(mid, text="🎯  Вогонь!", command=self.fire,
                                  bg=BTN_FIRE, fg=BTN_FIRE_FG, activebackground="#d32f2f",
                                  font=tkfont.Font(family="Helvetica", size=11, weight="bold"),
                                  bd=0, padx=16, pady=6, cursor="crosshair")
        self.fire_btn.pack(pady=2)
        self.restart_btn = tk.Button(mid, text="🔄  Нова гра", command=self.init_game,
                                     bg=BTN_BG, fg=BTN_FG, activebackground="#3a4a3a",
                                     font=label_f, bd=0, padx=12, pady=5)
        self.restart_btn.pack(pady=2)
        self.restart_btn.pack_forget()

        # Tank 2 panel
        self.p2_frame = tk.LabelFrame(top, text=" 🟥 Танк 2 (Червоний) ",
                                      bg=PANEL_BG, fg=TANK2_COL,
                                      font=title_f, bd=1, relief=tk.RIDGE)
        self.p2_frame.pack(side=tk.RIGHT, padx=(6, 0), pady=4, fill=tk.Y)
        self.angle2_var = tk.IntVar(value=135)
        self.power2_var = tk.IntVar(value=50)
        self.sliders2 = []
        self._ctrl(self.p2_frame, "Кут гармати:", self.angle2_var, 5, 175, label_f, small_f, "°", self.sliders2)
        self._ctrl(self.p2_frame, "Сила пострілу:", self.power2_var, 10, 100, label_f, small_f, "", self.sliders2)

        self.canvas = tk.Canvas(self.root, width=W, height=H,
                                bg=SKY_COL, highlightthickness=0)
        self.canvas.pack(padx=10, pady=(4, 10))

    def _ctrl(self, parent, text, var, lo, hi, lf, sf, unit, slider_list):
        row = tk.Frame(parent, bg=PANEL_BG)
        row.pack(fill=tk.X, padx=8, pady=2)
        tk.Label(row, text=text, bg=PANEL_BG, fg=PANEL_FG, font=lf).pack(side=tk.LEFT)
        val_lbl = tk.Label(row, text=f"{var.get()}{unit}", bg=PANEL_BG,
                           fg=TEXT_COL, font=sf, width=5, anchor=tk.E)
        val_lbl.pack(side=tk.RIGHT)

        def on_change(v, lbl=val_lbl, u=unit):
            lbl.config(text=f"{int(float(v))}{u}")
            if not self.animating:
                self._redraw()

        sl = tk.Scale(parent, from_=lo, to=hi, orient=tk.HORIZONTAL,
                      variable=var, command=on_change,
                      bg=PANEL_BG, fg=PANEL_FG, troughcolor="#3a4a3a",
                      highlightthickness=0, bd=0, sliderrelief=tk.FLAT,
                      length=180, showvalue=False)
        sl.pack(padx=8)
        slider_list.append(sl)

    def _set_sliders_state(self, sliders, state):
        for sl in sliders:
            sl.config(state=state)

    def init_game(self):
        self.tanks = [
            {"x": 80, "y": GROUND_Y, "col": TANK1_COL, "name": "Синій", "idx": 0},
            {"x": W - 80, "y": GROUND_Y, "col": TANK2_COL, "name": "Червоний", "idx": 1},
        ]
        self.current = 0
        self.game_over = False
        self.animating = False
        self.proj = None

        # скидаємо значення слайдерів на початкові
        self.angle1_var.set(45)
        self.power1_var.set(50)
        self.angle2_var.set(135)
        self.power2_var.set(50)

        self.restart_btn.pack_forget()
        self.fire_btn.pack(pady=2)
        self.fire_btn.config(state=tk.NORMAL)
        self._update_panels()
        self._set_status("Хід: Танк 1 (Синій)\nНалаштуй гармату та стріляй!")
        self._redraw()

    def fire(self):
        if self.animating or self.game_over:
            return
        self.animating = True
        self.fire_btn.config(state=tk.DISABLED)

        shooter = self.tanks[self.current]
        target = self.tanks[1 - self.current]

        angle_deg = (self.angle1_var if self.current == 0 else self.angle2_var).get()
        power = (self.power1_var if self.current == 0 else self.power2_var).get()

        rad = math.radians(angle_deg)
        speed = power * 0.17
        sign = 1 if self.current == 0 else -1

        bx = shooter["x"] + math.cos(rad) * 26 * sign
        by = shooter["y"] - 14 - math.sin(rad) * 26
        self.proj = {"x": bx, "y": by,
                     "vx": math.cos(rad) * speed * sign,
                     "vy": -math.sin(rad) * speed}
        self._set_status("💨 Снаряд у польоті!")
        self._step(target)

    def _step(self, target):
        p = self.proj
        p["vy"] += GRAVITY
        p["x"] += p["vx"]
        p["y"] += p["vy"]

        hit = math.hypot(p["x"] - target["x"], p["y"] - target["y"]) < 30
        oob = p["x"] < -30 or p["x"] > W + 30 or p["y"] > H + 20
        gnd = p["y"] >= GROUND_Y

        if hit or gnd or oob:
            self.proj = None
            self.animating = False
            if hit:
                self.game_over = True
                winner = self.tanks[self.current]["name"]
                num = self.current + 1
                self._set_status(f"🏆 Переміг Танк {num} ({winner})!")
                # блокуємо і скидаємо всі слайдери
                self._set_sliders_state(self.sliders1, tk.DISABLED)
                self._set_sliders_state(self.sliders2, tk.DISABLED)
                self.angle1_var.set(5)
                self.power1_var.set(10)
                self.angle2_var.set(5)
                self.power2_var.set(10)
                self.fire_btn.pack_forget()
                self.restart_btn.pack(pady=2)
            else:
                self.current = 1 - self.current
                name = self.tanks[self.current]["name"]
                num = self.current + 1
                self._set_status(f"Хід: Танк {num} ({name})\nНалаштуй гармату та стріляй!")
            self._update_panels()
            self.fire_btn.config(state=tk.NORMAL)
            self._redraw()
        else:
            self._redraw()
            self.root.after(FPS, lambda: self._step(target))

    def _redraw(self):
        c = self.canvas
        c.delete("all")
        c.create_rectangle(0, GROUND_Y, W, H, fill=GROUND_COL, outline="")
        c.create_line(0, GROUND_Y, W, GROUND_Y, fill=GROUND_LIN, width=2)
        for i, t in enumerate(self.tanks):
            self._draw_tank(c, t, i)
        if self.proj:
            px, py = self.proj["x"], self.proj["y"]
            c.create_oval(px - 6, py - 6, px + 6, py + 6, fill=BULLET_COL, outline="#ff9800", width=1)

    def _draw_tank(self, c, t, idx):
        x, y = t["x"], t["y"]
        col = t["col"]
        rad = math.radians((self.angle1_var if idx == 0 else self.angle2_var).get())
        sign = 1 if idx == 0 else -1

        c.create_rectangle(x - 22, y - 13, x + 22, y + 8, fill=col, outline="#111", width=1)
        bx = x + math.cos(rad) * 26 * sign
        by = y - 13 - math.sin(rad) * 26
        c.create_line(x, y - 13, bx, by, fill="#ffffff", width=4, capstyle=tk.ROUND)
        c.create_text(x, y - 22, text=f"Т{idx + 1}", fill=col,
                      font=("Helvetica", 9, "bold"))

    def _update_panels(self):
        is_p1 = (self.current == 0 and not self.game_over)
        is_p2 = (self.current == 1 and not self.game_over)
        self.p1_frame.config(bg=ACTIVE_BG if is_p1 else PANEL_BG)
        self.p2_frame.config(bg=ACTIVE_BG if is_p2 else PANEL_BG)
        # блокуємо слайдери неактивного гравця
        if not self.game_over:
            self._set_sliders_state(self.sliders1, tk.NORMAL if is_p1 else tk.DISABLED)
            self._set_sliders_state(self.sliders2, tk.NORMAL if is_p2 else tk.DISABLED)

    def _set_status(self, msg):
        self.status_lbl.config(text=msg)


if __name__ == "__main__":
    root = tk.Tk()
    app = TanksGame(root)
    root.mainloop()