import tkinter as tk, time, random, threading
try:
    import winsound; SND = True
except Exception:
    SND = False
RES = [(720,1610,"720x1610"),(640,480,"640x480 (4:3)"),(800,600,"800x600 (4:3)"),(1024,768,"1024x768 (4:3)"),(1280,960,"1280x960 (4:3)"),(1920,1080,"1920x1080 (Full HD)")]
class App:
    def __init__(self, r):
        self.r = r; r.title("F-Token Clicker 4:3"); self.ri = 0; r.geometry("720x1610"); r.configure(bg="#b86b00")
        self.sc, self.cl, self.pw, self.au, self.lv, self.xp, self.xn, self.pc, self.ac = 0.0, 0, 1, 0, 1, 0, 25, 15, 50
        self.snd, self.cs, self.ps, self.ft, self.fr, self.lt, self.fps = True, 1.0, 1.0, [], 0, time.perf_counter(), 60
        self.cv = tk.Canvas(r, bg="#c47400", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Button-1>", self.clk); self.cv.bind("<Configure>", self.rsz)
        self.lw, self.lh, self.dirty, self.lat = 0, 0, True, time.perf_counter()
        self.build(); self.loop()
    def beep(self, k):
        if not self.snd or not SND: return
        def f():
            try:
                if k == 1: winsound.Beep(450, 28)
                elif k == 2: winsound.Beep(650, 55)
                else: winsound.Beep(520, 60); winsound.Beep(780, 90)
            except Exception: pass
        threading.Thread(target=f, daemon=True).start()
    def fmt(self, v): return f"{int(v):,}".replace(",", " ")
    def rsz(self, e):
        if e.width != self.lw or e.height != self.lh: self.build()
    def build(self):
        w, h = max(320, self.cv.winfo_width()), max(400, self.cv.winfo_height()); self.lw, self.lh = w, h
        sf = max(0.7, min(1.5, min(w / 500.0, h / 800.0))); self.sf = sf; self.cv.delete("all"); self.ft.clear()
        p, dg, fw, fh = int(14 * sf), "#3d2400", int(72 * sf), int(34 * sf)
        self.cv.create_rectangle(p, p, p + fw, p + fh, fill="#ffe196", outline=dg, width=2)
        self.i_fps = self.cv.create_text(p + fw // 2, p + fh // 2, text="60", font=("Arial", int(16 * sf), "bold"), fill=dg)
        sx, sw = p + fw + 8, int(62 * sf); self.bs = (sx, p, sx + sw, p + fh)
        self.i_sr = self.cv.create_rectangle(*self.bs, fill="#ffd24c" if self.snd else "#b98732", outline=dg, width=2)
        self.i_st = self.cv.create_text(sx + sw // 2, p + fh // 2, text="ЗВУК" if self.snd else "ВЫКЛ", font=("Arial", int(11 * sf), "bold"), fill=dg)
        rw = int(180 * sf); self.br = (w - p - rw, p, w - p, p + fh)
        self.cv.create_rectangle(*self.br, fill="#ffd24c", outline=dg, width=2)
        self.cv.create_text(w - p - rw // 2, p + fh // 2, text=RES[self.ri][2], font=("Arial", int(11 * sf), "bold"), fill=dg)
        self.i_sc = self.cv.create_text(w // 2, int(74 * sf), text="0", font=("Arial", int(34 * sf), "bold"), fill=dg)
        lw = min(w - p * 2, int(440 * sf)); lx, ly = (w - lw) // 2, int(106 * sf); self.lx, self.l_w = lx, lw
        self.i_ll = self.cv.create_text(lx, ly, anchor="w", text="", font=("Arial", int(11 * sf), "bold"), fill=dg)
        self.i_lr = self.cv.create_text(lx + lw, ly, anchor="e", text="", font=("Arial", int(11 * sf), "bold"), fill=dg)
        by, bh = ly + int(12 * sf), int(12 * sf); self.by, self.bh = by, bh
        self.cv.create_rectangle(lx, by, lx + lw, by + bh, fill="#6e3e00", outline=dg, width=2)
        self.i_xp = self.cv.create_rectangle(lx + 1, by + 1, lx + 1, by + bh - 1, fill="#ffee6e", outline="")
        pw, ph = min(w - p * 2, int(520 * sf)), int(132 * sf); px, py = (w - pw) // 2, h - p - ph
        self.cv.create_rectangle(px, py, px + pw, py + ph, fill="#ffebbe", outline=dg, width=2)
        cw, self.i_sv = pw // 3, []
        for i, lb in enumerate(["Кликов", "За клик", "Автоклик"]):
            cx = px + cw * i + cw // 2
            self.cv.create_text(cx, py + int(18 * sf), text=lb, font=("Arial", int(10 * sf), "bold"), fill=dg)
            self.i_sv.append(self.cv.create_text(cx, py + int(40 * sf), text="0", font=("Arial", int(13 * sf), "bold"), fill=dg))
        bw, b_h = (pw - 24) // 2, int(52 * sf); b2 = py + ph - 8; b1 = b2 - b_h
        self.bp = (px + 8, b1, px + 8 + bw, b2); self.i_bp = self.cv.create_rectangle(*self.bp, fill="#b98732", outline=dg, width=2)
        self.cv.create_text(px + 8 + bw // 2, b1 + int(16 * sf), text="Сила +1", font=("Arial", int(11 * sf), "bold"), fill=dg)
        self.i_pc = self.cv.create_text(px + 8 + bw // 2, b1 + int(36 * sf), text="", font=("Arial", int(10 * sf), "bold"), fill=dg)
        bx2 = px + 16 + bw; self.ba = (bx2, b1, bx2 + bw, b2); self.i_ba = self.cv.create_rectangle(*self.ba, fill="#b98732", outline=dg, width=2)
        self.cv.create_text(bx2 + bw // 2, b1 + int(16 * sf), text="Авто +1/с", font=("Arial", int(11 * sf), "bold"), fill=dg)
        self.i_ac = self.cv.create_text(bx2 + bw // 2, b1 + int(36 * sf), text="", font=("Arial", int(10 * sf), "bold"), fill=dg)
        tb = by + bh + int(14 * sf); ah = max(120, py - tb - int(14 * sf)); aw = min(w - p * 2, int(520 * sf), int(ah * 4 / 3)); arh = int(aw * 3 / 4)
        ax, ay = (w - aw) // 2, tb + (ah - arh) // 2
        self.cv.create_rectangle(ax, ay, ax + aw, ay + arh, fill="#e1910f", outline="#784600", width=2)
        cx, cy = ax + aw // 2, ay + arh // 2; self.tcx, self.tcy = cx, cy; rx, ry = aw * 0.30, arh * 0.30; self.bc = (cx - rx, cy - ry, cx + rx, cy + ry)
        self.cv.create_oval(cx - rx * 0.92, cy - ry * 0.92, cx + rx * 0.92, cy + ry * 0.92, outline="#c97a00", width=max(4, int(rx * 0.12)), tags="t")
        self.cv.create_oval(cx - rx * 0.98, cy - ry * 0.98, cx + rx * 0.98, cy + ry * 0.98, outline="#4a2800", width=2, tags="t")
        self.cv.create_oval(cx - rx * 0.72, cy - ry * 0.72, cx + rx * 0.72, cy + ry * 0.72, fill="#3d1e00", outline="#4a2800", width=2, tags="t")
        for fl in [[cx, cy - ry * 1.12, cx + rx * 0.13, cy - ry * 0.55, cx - rx * 0.13, cy - ry * 0.55],[cx, cy + ry * 1.12, cx + rx * 0.13, cy + ry * 0.55, cx - rx * 0.13, cy + ry * 0.55],[cx - rx * 1.12, cy, cx - rx * 0.55, cy - ry * 0.13, cx - rx * 0.55, cy + ry * 0.13],[cx + rx * 1.12, cy, cx + rx * 0.55, cy - ry * 0.13, cx + rx * 0.55, cy + ry * 0.13]]:
            self.cv.create_polygon(fl, fill="#eba519", outline="#4a2800", width=2, tags="t")
        self.cv.create_oval(cx - rx * 0.62, cy - ry * 0.62, cx + rx * 0.62, cy + ry * 0.62, fill="#c97a00", outline="#4a2800", width=3, tags="t")
        self.cv.create_oval(cx - rx * 0.52, cy - ry * 0.52, cx + rx * 0.52, cy + ry * 0.52, fill="#ffcc00", outline="#7a4200", width=2, tags="t")
        self.cv.create_oval(cx - rx * 0.34, cy - ry * 0.36, cx - rx * 0.12, cy - ry * 0.20, fill="#fff7c2", outline="", tags="t")
        fs = max(16, int(ry * 0.68))
        self.cv.create_text(cx + 2, cy + 3, text="F", font=("Arial", fs, "bold"), fill="#b86b00", tags="t")
        self.cv.create_text(cx, cy, text="F", font=("Arial", fs, "bold"), fill="#ffffff", tags="t")
        self.ps, self.dirty = 1.0, True
    def upd(self):
        self.cv.itemconfig(self.i_sc, text=self.fmt(self.sc)); self.cv.itemconfig(self.i_ll, text=f"Уровень {self.lv} (x{self.lv})"); self.cv.itemconfig(self.i_lr, text=f"{self.xp} / {self.xn} кликов")
        fw = int(self.l_w * min(1.0, self.xp / max(1, self.xn))); self.cv.coords(self.i_xp, self.lx + 1, self.by + 1, self.lx + max(1, fw), self.by + self.bh - 1)
        self.cv.itemconfig(self.i_sv[0], text=self.fmt(self.cl)); self.cv.itemconfig(self.i_sv[1], text="+" + self.fmt(self.pw * self.lv)); self.cv.itemconfig(self.i_sv[2], text=self.fmt(self.au * self.lv) + " /с")
        self.cv.itemconfig(self.i_bp, fill="#ffd24c" if self.sc >= self.pc else "#b98732"); self.cv.itemconfig(self.i_pc, text="Цена: " + self.fmt(self.pc))
        self.cv.itemconfig(self.i_ba, fill="#ffd24c" if self.sc >= self.ac else "#b98732"); self.cv.itemconfig(self.i_ac, text="Цена: " + self.fmt(self.ac))
    def hit(self, x, y, b): return b[0] <= x <= b[2] and b[1] <= y <= b[3]
    def clk(self, e):
        x, y = e.x, e.y
        if self.hit(x, y, self.bs):
            self.snd = not self.snd; self.cv.itemconfig(self.i_sr, fill="#ffd24c" if self.snd else "#b98732"); self.cv.itemconfig(self.i_st, text="ЗВУК" if self.snd else "ВЫКЛ")
        elif self.hit(x, y, self.br):
            self.ri = (self.ri + 1) % len(RES); self.r.geometry(f"{RES[self.ri][0]}x{RES[self.ri][1]}")
        elif self.hit(x, y, self.bc):
            g = self.pw * self.lv; self.sc += g; self.cl += 1; self.xp += 1; self.cs = 0.90; self.beep(1)
            if self.xp >= self.xn: self.xp -= self.xn; self.lv += 1; self.xn = int(round(self.xn * 1.45)); self.beep(3)
            ti = self.cv.create_text(x + random.randint(-15, 15), y - 10, text="+" + self.fmt(g), font=("Arial", int(18 * self.sf), "bold"), fill="#fff3b0")
            self.ft.append([ti, 1.0]); self.dirty = True
        elif self.hit(x, y, self.bp) and self.sc >= self.pc:
            self.sc -= self.pc; self.pw += 1; self.pc = int(round(self.pc * 1.6)); self.beep(2); self.dirty = True
        elif self.hit(x, y, self.ba) and self.sc >= self.ac:
            self.sc -= self.ac; self.au += 1; self.ac = int(round(self.ac * 1.7)); self.beep(2); self.dirty = True
    def loop(self):
        now = time.perf_counter(); self.fr += 1
        if now - self.lt >= 0.5:
            self.fps = int(round(self.fr / (now - self.lt))); self.fr, self.lt = 0, now; self.cv.itemconfig(self.i_fps, text=str(self.fps))
        if now - self.lat >= 0.1:
            if self.au > 0: self.sc += (self.au * self.lv) * 0.1; self.dirty = True
            self.lat = now
        if abs(1.0 - self.cs) > 0.002 or abs(self.cs - self.ps) > 0.002:
            self.cs += (1.0 - self.cs) * 0.25
            if abs(1.0 - self.cs) <= 0.002: self.cs = 1.0
            rt = self.cs / self.ps; self.cv.scale("t", self.tcx, self.tcy, rt, rt); self.ps = self.cs
        for f in self.ft[:]:
            f[1] -= 0.06
            if f[1] <= 0: self.cv.delete(f[0]); self.ft.remove(f)
            else: self.cv.move(f[0], 0, -4)
