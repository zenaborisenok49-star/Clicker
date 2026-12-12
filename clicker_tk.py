import tkinter as tk
import time
import math
import random
import threading

try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False

RESOLUTIONS = [
    (720, 1610, "720x1610"),
    (640, 480, "640x480 (4:3)"),
    (800, 600, "800x600 (4:3)"),
    (1024, 768, "1024x768 (4:3)"),
    (1280, 960, "1280x960 (4:3)"),
    (1920, 1080, "1920x1080 (Full HD)")
]

class FTokenClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("F-Token Clicker 4:3")
        self.res_idx = 0
        w, h, _ = RESOLUTIONS[self.res_idx]
        self.root.geometry(f"{w}x{h}")
        self.root.configure(bg="#b86b00")

        # Игровые переменные
        self.score = 0.0
        self.total_clicks = 0
        self.click_power = 1
        self.auto_cps = 0

        self.level = 1
        self.xp = 0
        self.xp_needed = 25

        self.power_cost = 15
        self.auto_cost = 50

        self.sound_enabled = True
        self.coin_scale = 1.0
        self.floating_texts = []

        # FPS счётчик
        self.frames = 0
        self.last_fps_time = time.perf_counter()
        self.current_fps = 60

        # Основной холст
        self.canvas = tk.Canvas(self.root, bg="#c47400", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self.on_click)

        self.coin_bbox = (0, 0, 0, 0)
        self.btn_power_bbox = (0, 0, 0, 0)
        self.btn_auto_bbox = (0, 0, 0, 0)
        self.btn_snd_bbox = (0, 0, 0, 0)
        self.btn_res_bbox = (0, 0, 0, 0)

        self.last_auto_time = time.perf_counter()
        self.loop()

    def play_sound(self, kind="click"):
        if not self.sound_enabled or not HAS_WINSOUND:
            return
        def _beep():
            try:
                if kind == "click":
                    winsound.Beep(450, 28)
                elif kind == "upg":
                    winsound.Beep(650, 55)
                elif kind == "lvl":
                    winsound.Beep(520, 60)
                    winsound.Beep(780, 90)
            except Exception:
                pass
        threading.Thread(target=_beep, daemon=True).start()

    def fmt(self, val):
        return f"{int(val):,}".replace(",", " ")

    def draw_token(self, cx, cy, rx, ry):
        # Внешнее кольцо
        self.canvas.create_oval(
            cx - rx * 0.92, cy - ry * 0.92,
            cx + rx * 0.92, cy + ry * 0.92,
            outline="#c97a00", width=max(4, int(rx * 0.12))
        )
        self.canvas.create_oval(
            cx - rx * 0.98, cy - ry * 0.98,
            cx + rx * 0.98, cy + ry * 0.98,
            outline="#4a2800", width=2
        )

        # Тёмная подложка
        self.canvas.create_oval(
            cx - rx * 0.72, cy - ry * 0.72,
            cx + rx * 0.72, cy + ry * 0.72,
            fill="#3d1e00", outline="#4a2800", width=2
        )

        # 4 главных луча компаса
        spikes = [
            [(cx, cy - ry * 1.12), (cx + rx * 0.13, cy - ry * 0.55), (cx - rx * 0.13, cy - ry * 0.55)],
            [(cx, cy + ry * 1.12), (cx + rx * 0.13, cy + ry * 0.55), (cx - rx * 0.13, cy + ry * 0.55)],
            [(cx - rx * 1.12, cy), (cx - rx * 0.55, cy - ry * 0.13), (cx - rx * 0.55, cy + ry * 0.13)],
            [(cx + rx * 1.12, cy), (cx + rx * 0.55, cy - ry * 0.13), (cx + rx * 0.55, cy + ry * 0.13)],
        ]
        for poly in spikes:
            flat = [coord for pt in poly for coord in pt]
            self.canvas.create_polygon(flat, fill="#eba519", outline="#4a2800", width=2)

        # Центральный золотой медальон
        self.canvas.create_oval(
            cx - rx * 0.62, cy - ry * 0.62,
            cx + rx * 0.62, cy + ry * 0.62,
            fill="#c97a00", outline="#4a2800", width=3
        )
        self.canvas.create_oval(
            cx - rx * 0.52, cy - ry * 0.52,
            cx + rx * 0.52, cy + ry * 0.52,
            fill="#ffcc00", outline="#7a4200", width=2
        )

        # Блик
        self.canvas.create_oval(
            cx - rx * 0.34, cy - ry * 0.36,
            cx - rx * 0.12, cy - ry * 0.20,
            fill="#fff7c2", outline=""
        )

        # Белая буква F
        f_size = max(16, int(ry * 0.68))
        self.canvas.create_text(
            cx + 2, cy + 3, text="F",
            font=("Arial", f_size, "bold"), fill="#b86b00"
        )
        self.canvas.create_text(
            cx, cy, text="F",
            font=("Arial", f_size, "bold"), fill="#ffffff"
        )

    def in_box(self, x, y, box):
        return box[0] <= x <= box[2] and box[1] <= y <= box[3]

    def on_click(self, event):
        mx, my = event.x, event.y

        if self.in_box(mx, my, self.btn_snd_bbox):
            self.sound_enabled = not self.sound_enabled

        elif self.in_box(mx, my, self.btn_res_bbox):
            self.res_idx = (self.res_idx + 1) % len(RESOLUTIONS)
            nw, nh, _ = RESOLUTIONS[self.res_idx]
            self.root.geometry(f"{nw}x{nh}")

        elif self.in_box(mx, my, self.coin_bbox):
            gain = self.click_power * self.level
            self.score += gain
            self.total_clicks += 1
            self.xp += 1
            self.coin_scale = 0.90
            self.play_sound("click")

            if self.xp >= self.xp_needed:
                self.xp -= self.xp_needed
                self.level += 1
                self.xp_needed = int(round(self.xp_needed * 1.45))
                self.play_sound("lvl")

            self.floating_texts.append({
                "text": "+" + self.fmt(gain),
                "x": mx + random.randint(-15, 15),
                "y": my - 10,
                "life": 1.0
            })

        elif self.in_box(mx, my, self.btn_power_bbox) and self.score >= self.power_cost:
            self.score -= self.power_cost
            self.click_power += 1
            self.power_cost = int(round(self.power_cost * 1.6))
            self.play_sound("upg")

        elif self.in_box(mx, my, self.btn_auto_bbox) and self.score >= self.auto_cost:
            self.score -= self.auto_cost
            self.auto_cps += 1
            self.auto_cost = int(round(self.auto_cost * 1.7))
            self.play_sound("upg")

    def loop(self):
        now = time.perf_counter()

        # Подсчёт реального FPS
        self.frames += 1
        if now - self.last_fps_time >= 0.5:
            self.current_fps = int(round(self.frames / (now - self.last_fps_time)))
            self.frames = 0
            self.last_fps_time = now

        # Автоклик
        if now - self.last_auto_time >= 0.1:
            if self.auto_cps > 0:
                self.score += (self.auto_cps * self.level) * 0.1
            self.last_auto_time = now

        # Плавный возврат размера кнопки
        self.coin_scale += (1.0 - self.coin_scale) * 0.25

        w = max(320, self.canvas.winfo_width())
        h = max(400, self.canvas.winfo_height())
        sf = max(0.7, min(1.5, min(w / 500.0, h / 800.0)))

        self.canvas.delete("all")

        pad = int(14 * sf)
        dark_gold = "#3d2400"

        # 1. Верхняя панель: только число FPS
        fps_w, fps_h = int(72 * sf), int(34 * sf)
        self.canvas.create_rectangle(pad, pad, pad + fps_w, pad + fps_h, fill="#ffe196", outline=dark_gold, width=2)
        self.canvas.create_text(pad + fps_w // 2, pad + fps_h // 2, text=str(self.current_fps), font=("Arial", int(16 * sf), "bold"), fill=dark_gold)

        # Кнопка звука
        snd_x1 = pad + fps_w + 8
        snd_w = int(62 * sf)
        self.btn_snd_bbox = (snd_x1, pad, snd_x1 + snd_w, pad + fps_h)
        self.canvas.create_rectangle(*self.btn_snd_bbox, fill="#ffd24c" if self.sound_enabled else "#b98732", outline=dark_gold, width=2)
        self.canvas.create_text(snd_x1 + snd_w // 2, pad + fps_h // 2, text="ЗВУК" if self.sound_enabled else "ВЫКЛ", font=("Arial", int(11 * sf), "bold"), fill=dark_gold)

        # Кнопка выбора разрешения
        res_w = int(180 * sf)
        self.btn_res_bbox = (w - pad - res_w, pad, w - pad, pad + fps_h)
        self.canvas.create_rectangle(*self.btn_res_bbox, fill="#ffd24c", outline=dark_gold, width=2)
        self.canvas.create_text(w - pad - res_w // 2, pad + fps_h // 2, text=RESOLUTIONS[self.res_idx][2], font=("Arial", int(11 * sf), "bold"), fill=dark_gold)

        # 2. Главный счёт
        self.canvas.create_text(w // 2, int(74 * sf), text=self.fmt(self.score), font=("Arial", int(34 * sf), "bold"), fill=dark_gold)

        # 3. Шкала уровня
        lvl_w = min(w - pad * 2, int(440 * sf))
        lvl_x = (w - lvl_w) // 2
        lvl_y = int(106 * sf)
        self.canvas.create_text(lvl_x, lvl_y, anchor="w", text=f"Уровень {self.level} (x{self.level})", font=("Arial", int(11 * sf), "bold"), fill=dark_gold)
        self.canvas.create_text(lvl_x + lvl_w, lvl_y, anchor="e", text=f"{self.xp} / {self.xp_needed} кликов", font=("Arial", int(11 * sf), "bold"), fill=dark_gold)

        bar_y1 = lvl_y + int(12 * sf)
        bar_h = int(12 * sf)
        self.canvas.create_rectangle(lvl_x, bar_y1, lvl_x + lvl_w, bar_y1 + bar_h, fill="#6e3e00", outline=dark_gold, width=2)
        fill_w = int(lvl_w * min(1.0, self.xp / max(1, self.xp_needed)))
        if fill_w > 0:
            self.canvas.create_rectangle(lvl_x + 1, bar_y1 + 1, lvl_x + fill_w - 1, bar_y1 + bar_h - 1, fill="#ffee6e", outline="")

        # 4. Нижняя панель статистики и прокачки
        panel_w = min(w - pad * 2, int(520 * sf))
        panel_h = int(132 * sf)
        px1 = (w - panel_w) // 2
        py1 = h - pad - panel_h
        px2 = px1 + panel_w
        py2 = py1 + panel_h
        self.canvas.create_rectangle(px1, py1, px2, py2, fill="#ffebbe", outline=dark_gold, width=2)

        cols = [
            ("Кликов", self.fmt(self.total_clicks)),
            ("За клик", "+" + self.fmt(self.click_power * self.level)),
            ("Автоклик", self.fmt(self.auto_cps * self.level) + " /с"),
        ]
        col_w = panel_w // 3
        for i, (lbl, val) in enumerate(cols):
            cx_col = px1 + col_w * i + col_w // 2
            self.canvas.create_text(cx_col, py1 + int(18 * sf), text=lbl, font=("Arial", int(10 * sf), "bold"), fill=dark_gold)
            self.canvas.create_text(cx_col, py1 + int(40 * sf), text=val, font=("Arial", int(13 * sf), "bold"), fill=dark_gold)

        btn_w = (panel_w - 24) // 2
        btn_h = int(52 * sf)
        by2 = py2 - 8
        by1 = by2 - btn_h

        self.btn_power_bbox = (px1 + 8, by1, px1 + 8 + btn_w, by2)
        c1 = "#ffd24c" if self.score >= self.power_cost else "#b98732"
        self.canvas.create_rectangle(*self.btn_power_bbox, fill=c1, outline=dark_gold, width=2)
        self.canvas.create_text(px1 + 8 + btn_w // 2, by1 + int(16 * sf), text="Сила +1", font=("Arial", int(11 * sf), "bold"), fill=dark_gold)
        self.canvas.create_text(px1 + 8 + btn_w // 2, by1 + int(36 * sf), text="Цена: " + self.fmt(self.power_cost), font=("Arial", int(10 * sf), "bold"), fill=dark_gold)

        bx2_start = px1 + 16 + btn_w
        self.btn_auto_bbox = (bx2_start, by1, bx2_start + btn_w, by2)
        c2 = "#ffd24c" if self.score >= self.auto_cost else "#b98732"
        self.canvas.create_rectangle(*self.btn_auto_bbox, fill=c2, outline=dark_gold, width=2)
        self.canvas.create_text(bx2_start + btn_w // 2, by1 + int(16 * sf), text="Авто +1/с", font=("Arial", int(11 * sf), "bold"), fill=dark_gold)
        self.canvas.create_text(bx2_start + btn_w // 2, by1 + int(36 * sf), text="Цена: " + self.fmt(self.auto_cost), font=("Arial", int(10 * sf), "bold"), fill=dark_gold)

        # 5. Арена 4:3 и растянутый жетон F
        top_bottom = bar_y1 + bar_h + int(14 * sf)
        avail_h = max(120, py1 - top_bottom - int(14 * sf))
        arena_w = min(w - pad * 2, int(520 * sf), int(avail_h * (4 / 3)))
        arena_h = int(arena_w * (3 / 4))
        ax1 = (w - arena_w) // 2
        ay1 = top_bottom + (avail_h - arena_h) // 2
        self.canvas.create_rectangle(ax1, ay1, ax1 + arena_w, ay1 + arena_h, fill="#e1910f", outline="#784600", width=2)

        cx = ax1 + arena_w // 2
        cy = ay1 + arena_h // 2
        rx = (arena_w * 0.30) * self.coin_scale
        ry = (arena_h * 0.30) * self.coin_scale
        self.coin_bbox = (cx - rx, cy - ry, cx + rx, cy + ry)
        self.draw_token(cx, cy, rx, ry)

        # 6. Всплывающие цифры
        for ft in self.floating_texts[:]:
            ft["y"] -= 4
            ft["life"] -= 0.06
            if ft["life"] <= 0:
                self.floating_texts.remove(ft)
            else:
                self.canvas.create_text(ft["x"], ft["y"], text=ft["text"], font=("Arial", int(18 * sf), "bold"), fill="#fff3b0")

        self.root.after(1, self.loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = FTokenClicker(root)
    root.mainloop()
