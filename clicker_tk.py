import math, array, pygame

pygame.init()
try:
    pygame.mixer.init(44100, -16, 1, 256)
    SND_OK = True
except Exception:
    SND_OK = False

RES = [(640, 480, "640x480 (4:3)"), (800, 600, "800x600 (4:3)"), (1024, 768, "1024x768 (4:3)"), (1280, 960, "1280x960 (4:3)"), (1920, 1080, "1920x1080")]
BG, CARD, BDR, TXT = (204, 132, 0), (245, 238, 220), (90, 55, 0), (40, 25, 0)
BTN_ON, BTN_OFF = (235, 175, 45), (180, 160, 130)

def make_snd():
    if not SND_OK: return None
    n = int(44100 * 0.035)
    buf = array.array("h", (int(12000 * (1 - i / n) * math.sin(6.28318 * 880 * i / 44100)) for i in range(n)))
    return pygame.mixer.Sound(buffer=buf)

def make_coin(size, k=1.0):
    s = int(size * k)
    surf = pygame.Surface((s, s), pygame.SRCALPHA)
    c = s // 2
    for deg in (0, 90, 180, 270):
        r, p = math.radians(deg), math.radians(deg + 90)
        pts = [(c + math.cos(r)*s*0.46, c + math.sin(r)*s*0.46), (c + math.cos(p)*s*0.055, c + math.sin(p)*s*0.055), (c - math.cos(p)*s*0.055, c - math.sin(p)*s*0.055)]
        pygame.draw.polygon(surf, (230, 160, 20), pts)
        pygame.draw.polygon(surf, BDR, pts, max(2, s // 110))
    for rad, col in [(0.34, (218, 145, 10)), (0.25, (255, 200, 30)), (0.19, (255, 225, 70))]:
        pygame.draw.circle(surf, col, (c, c), int(s * rad))
        pygame.draw.circle(surf, BDR, (c, c), int(s * rad), max(2, s // 100))
    f = pygame.font.SysFont("Arial", max(16, int(s * 0.24)), bold=True)
    surf.blit(f.render("F", True, (150, 95, 0)), f.render("F", True, (150, 95, 0)).get_rect(center=(c + 2, c + 2)))
    surf.blit(f.render("F", True, (255, 255, 255)), f.render("F", True, (255, 255, 255)).get_rect(center=(c, c)))
    return surf

fmt = lambda n: f"{int(n):,}".replace(",", " ")

class Game:
    def __init__(self):
        self.ri, self.score, self.clicks, self.pwr, self.cps = 0, 0, 0, 1, 0
        self.p_cost, self.a_cost, self.snd_on, self.press_t, self.dirty = 15, 50, True, 0, True
        self.snd = make_snd()
        self.setup()

    def setup(self):
        self.w, self.h, _ = RES[self.ri]
        self.scr = pygame.display.set_mode((self.w, self.h), vsync=0)
        pygame.display.set_caption("F-Token Clicker 4:3")
        sc = self.h / 480.0
        self.sc = sc
        self.f_fps = pygame.font.SysFont("Consolas", max(12, int(15 * sc)), bold=True)
        self.f_ui = pygame.font.SysFont("Arial", max(10, int(11 * sc)), bold=True)
        self.f_big = pygame.font.SysFont("Arial", max(20, int(28 * sc)), bold=True)
        self.f_st = pygame.font.SysFont("Arial", max(12, int(14 * sc)), bold=True)
        self.r_fps = pygame.Rect(int(12*sc), int(10*sc), int(58*sc), int(24*sc))
        self.r_snd = pygame.Rect(int(76*sc), int(10*sc), int(64*sc), int(24*sc))
        self.r_res = pygame.Rect(self.w - int(155*sc), int(10*sc), int(143*sc), int(24*sc))
        bs = int(210 * sc)
        self.r_coin = pygame.Rect((self.w - bs)//2, int(130*sc), bs, bs)
        self.c_norm, self.c_sm = make_coin(bs, 1.0), make_coin(bs, 0.93)
        pw, ph = int(310*sc), int(102*sc)
        px, py = (self.w - pw)//2, self.h - ph - int(14*sc)
        self.r_pan = pygame.Rect(px, py, pw, ph)
        bw, bh = (pw - int(30*sc))//2, int(34*sc)
        by = py + ph - bh - int(10*sc)
        self.b_pwr = pygame.Rect(px + int(10*sc), by, bw, bh)
        self.b_aut = pygame.Rect(px + pw - bw - int(10*sc), by, bw, bh)
        self.dirty = True

    def lvl(self):
        l = 1 + self.clicks // 25
        return l, 2 ** min(l - 1, 20), self.clicks % 25

    def box(self, r, col, rad=4):
        pygame.draw.rect(self.scr, col, r, border_radius=rad)
        pygame.draw.rect(self.scr, BDR, r, max(1, int(1.5*self.sc)), border_radius=rad)

    def draw(self, fps):
        sc = self.sc
        self.scr.fill(BG)
        self.box(self.r_fps, CARD)
        self.scr.blit(self.f_fps.render(str(fps), True, TXT), self.f_fps.render(str(fps), True, TXT).get_rect(center=self.r_fps.center))
        self.box(self.r_snd, CARD if self.snd_on else BTN_OFF)
        st = self.f_ui.render("ЗВУК: ВКЛ" if self.snd_on else "ЗВУК: ВЫКЛ", True, TXT)
        self.scr.blit(st, st.get_rect(center=self.r_snd.center))
        self.box(self.r_res, CARD)
        rt = self.f_ui.render(RES[self.ri][2], True, TXT)
        self.scr.blit(rt, rt.get_rect(center=self.r_res.center))
        sc_t = self.f_big.render(fmt(self.score), True, TXT)
        self.scr.blit(sc_t, sc_t.get_rect(center=(self.w//2, int(62*sc))))
        l, m, pr = self.lvl()
        bw, bh, bx, by = int(280*sc), int(8*sc), (self.w - int(280*sc))//2, int(98*sc)
        self.scr.blit(self.f_ui.render(f"Уровень {l} (x{fmt(m)})", True, TXT), (bx, by - int(16*sc)))
        pt = self.f_ui.render(f"{pr} / 25 кликов", True, TXT)
        self.scr.blit(pt, (bx + bw - pt.get_width(), by - int(16*sc)))
        pygame.draw.rect(self.scr, (140, 85, 0), (bx, by, bw, bh), border_radius=4)
        if pr > 0: pygame.draw.rect(self.scr, (255, 225, 90), (bx, by, int(bw * pr / 25), bh), border_radius=4)
        pygame.draw.rect(self.scr, BDR, (bx, by, bw, bh), 1, border_radius=4)
        self.box(self.r_coin, (224, 150, 0), 6)
        ci = self.c_sm if pygame.time.get_ticks() < self.press_t else self.c_norm
        self.scr.blit(ci, ci.get_rect(center=self.r_coin.center))
        self.box(self.r_pan, CARD, 6)
        cw = self.r_pan.width // 3
        for i, (k, v) in enumerate([("Кликов", fmt(self.clicks)), ("За клик", f"+{fmt(self.pwr*m)}"), ("Автоклик", f"{fmt(self.cps)} /с")]):
            cx = self.r_pan.left + cw*i + cw//2
            self.scr.blit(self.f_ui.render(k, True, (110, 75, 20)), self.f_ui.render(k, True, (110, 75, 20)).get_rect(center=(cx, self.r_pan.top + int(16*sc))))
            self.scr.blit(self.f_st.render(v, True, TXT), self.f_st.render(v, True, TXT).get_rect(center=(cx, self.r_pan.top + int(34*sc))))
        for r, ok, t1, t2 in [(self.b_pwr, self.score >= self.p_cost, "Сила +1", f"Цена: {fmt(self.p_cost)}"), (self.b_aut, self.score >= self.a_cost, "Авто +1/с", f"Цена: {fmt(self.a_cost)}")]:
            self.box(r, BTN_ON if ok else BTN_OFF)
            self.scr.blit(self.f_ui.render(t1, True, TXT), self.f_ui.render(t1, True, TXT).get_rect(center=(r.centerx, r.top + int(11*sc))))
            self.scr.blit(self.f_ui.render(t2, True, TXT), self.f_ui.render(t2, True, TXT).get_rect(center=(r.centerx, r.top + int(24*sc))))
        pygame.display.flip()

    def run(self):
        clk, la, lf, wp, run = pygame.time.Clock(), pygame.time.get_ticks(), 0, False, True
        while run:
            now = pygame.time.get_ticks()
            for e in pygame.event.get():
                if e.type == pygame.QUIT: run = False
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    p = e.pos
                    if self.r_coin.collidepoint(p):
                        self.score += self.pwr * self.lvl()[1]; self.clicks += 1; self.press_t = now + 65; self.dirty = True
                        if self.snd_on and self.snd: self.snd.play()
                    elif self.r_snd.collidepoint(p): self.snd_on = not self.snd_on; self.dirty = True
                    elif self.r_res.collidepoint(p): self.ri = (self.ri + 1) % len(RES); self.setup()
                    elif self.b_pwr.collidepoint(p) and self.score >= self.p_cost: self.score -= self.p_cost; self.pwr += 1; self.p_cost = int(self.p_cost*1.45); self.dirty = True
                    elif self.b_aut.collidepoint(p) and self.score >= self.a_cost: self.score -= self.a_cost; self.cps += 1; self.a_cost = int(self.a_cost*1.55); self.dirty = True
            if self.cps > 0 and now - la >= 1000: self.score += self.cps * self.lvl()[1]; la = now; self.dirty = True
            ip = now < self.press_t
            if ip != wp: wp = ip; self.dirty = True
            fps = int(clk.get_fps())
            if self.dirty: self.draw(fps); self.dirty = False; lf = now
            elif now - lf >= 100:
                self.box(self.r_fps, CARD)
                self.scr.blit(self.f_fps.render(str(fps), True, TXT), self.f_fps.render(str(fps), True, TXT).get_rect(center=self.r_fps.center))
                pygame.display.update(self.r_fps); lf = now
            clk.tick()
        pygame.quit()

if __name__ == "__main__":
    Game().run()
