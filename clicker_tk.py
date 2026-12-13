import math, array, pygame

pygame.init()
try:
    pygame.mixer.init(22050, -16, 1, 1024)
    SND_OK = True
except Exception:
    SND_OK = False

RES = [
    (640, 480, "640x480 (4:3)"),
    (800, 600, "800x600 (4:3)"),
    (1024, 768, "1024x768 (4:3)"),
    (1280, 960, "1280x960 (4:3)"),
    (1920, 1080, "1920x1080")
]

BG, CARD, BDR, TXT = (204, 132, 0), (245, 238, 220), (90, 55, 0), (40, 25, 0)
BTN_ON, BTN_OFF = (235, 175, 45), (180, 160, 130)
COIN_BG = (224, 150, 0)


def make_snd():
    if not SND_OK:
        return None
    n = int(22050 * 0.03)
    buf = array.array("h", (int(10000 * (1 - i / n) * math.sin(6.28318 * 880 * i / 22050)) for i in range(n)))
    return pygame.mixer.Sound(buffer=buf)


def make_coin(size, k=1.0):
    s = int(size * k)
    surf = pygame.Surface((s, s), pygame.SRCALPHA)
    c = s // 2
    for deg in (0, 90, 180, 270):
        r, p = math.radians(deg), math.radians(deg + 90)
        pts = [
            (c + math.cos(r) * s * 0.46, c + math.sin(r) * s * 0.46),
            (c + math.cos(p) * s * 0.055, c + math.sin(p) * s * 0.055),
            (c - math.cos(p) * s * 0.055, c - math.sin(p) * s * 0.055)
        ]
        pygame.draw.polygon(surf, (230, 160, 20), pts)
        pygame.draw.polygon(surf, BDR, pts, max(2, s // 110))
    for rad, col in [(0.34, (218, 145, 10)), (0.25, (255, 200, 30)), (0.19, (255, 225, 70))]:
        pygame.draw.circle(surf, col, (c, c), int(s * rad))
        pygame.draw.circle(surf, BDR, (c, c), int(s * rad), max(2, s // 100))
    f = pygame.font.SysFont("Arial", max(16, int(s * 0.24)), bold=True)
    t_sh = f.render("F", True, (150, 95, 0))
    t_fg = f.render("F", True, (255, 255, 255))
    surf.blit(t_sh, t_sh.get_rect(center=(c + 2, c + 2)))
    surf.blit(t_fg, t_fg.get_rect(center=(c, c)))
    return surf


fmt = lambda n: f"{int(n):,}".replace(",", " ")


class Game:
    def __init__(self):
        self.ri = 0
        self.score = 0
        self.clicks = 0
        self.pwr = 1
        self.cps = 0
        self.p_cost = 15
        self.a_cost = 50
        self.snd_on = True
        self.press_t = 0
        self.last_snd = 0
        self.snd = make_snd()
        self.txt_cache = {}
        self.setup()

    def get_txt(self, font, text, col):
        key = (id(font), text, col)
        surf = self.txt_cache.get(key)
        if surf is None:
            if len(self.txt_cache) > 400:
                self.txt_cache.clear()
            surf = font.render(text, True, col)
            self.txt_cache[key] = surf
        return surf

    def draw_box(self, surf, r, col, rad=4):
        pygame.draw.rect(surf, col, r, border_radius=rad)
        pygame.draw.rect(surf, BDR, r, max(1, int(1.5 * self.sc)), border_radius=rad)

    def setup(self):
        self.w, self.h, _ = RES[self.ri]
        self.scr = pygame.display.set_mode((self.w, self.h), pygame.DOUBLEBUF)
        pygame.display.set_caption("F-Token Clicker 4:3")
        sc = self.h / 480.0
        self.sc = sc
        self.txt_cache.clear()

        self.f_fps = pygame.font.SysFont("Consolas", max(12, int(15 * sc)), bold=True)
        self.f_ui = pygame.font.SysFont("Arial", max(10, int(11 * sc)), bold=True)
        self.f_big = pygame.font.SysFont("Arial", max(20, int(28 * sc)), bold=True)
        self.f_st = pygame.font.SysFont("Arial", max(12, int(14 * sc)), bold=True)

        self.r_fps = pygame.Rect(int(12 * sc), int(10 * sc), int(64 * sc), int(24 * sc))
        self.r_snd = pygame.Rect(int(82 * sc), int(10 * sc), int(68 * sc), int(24 * sc))
        self.r_res = pygame.Rect(self.w - int(155 * sc), int(10 * sc), int(143 * sc), int(24 * sc))

        self.r_score = pygame.Rect((self.w - int(360 * sc)) // 2, int(42 * sc), int(360 * sc), int(40 * sc))
        self.r_lvl = pygame.Rect((self.w - int(290 * sc)) // 2, int(80 * sc), int(290 * sc), int(30 * sc))

        bs = int(210 * sc)
        self.r_coin = pygame.Rect((self.w - bs) // 2, int(130 * sc), bs, bs)
        self.c_norm = make_coin(bs, 1.0).convert_alpha()
        self.c_sm = make_coin(bs, 0.93).convert_alpha()

        pw, ph = int(310 * sc), int(102 * sc)
        px, py = (self.w - pw) // 2, self.h - ph - int(14 * sc)
        self.r_pan = pygame.Rect(px, py, pw, ph)
        self.r_stats = pygame.Rect(px + 4, py + 4, pw - 8, int(46 * sc))

        bw, bh = (pw - int(30 * sc)) // 2, int(34 * sc)
        by = py + ph - bh - int(10 * sc)
        self.b_pwr = pygame.Rect(px + int(10 * sc), by, bw, bh)
        self.b_aut = pygame.Rect(px + pw - bw - int(10 * sc), by, bw, bh)

        # Предварительная отрисовка статического фона (1 раз при смене разрешения)
        self.bg = pygame.Surface((self.w, self.h)).convert()
        self.bg.fill(BG)
        self.draw_box(self.bg, self.r_res, CARD)
        rt = self.get_txt(self.f_ui, RES[self.ri][2], TXT)
        self.bg.blit(rt, rt.get_rect(center=self.r_res.center))

        self.draw_box(self.bg, self.r_coin, COIN_BG, 6)
        self.draw_box(self.bg, self.r_pan, CARD, 6)

        cw = self.r_pan.width // 3
        for i, k in enumerate(("Кликов", "За клик", "Автоклик")):
            cx = self.r_pan.left + cw * i + cw // 2
            kt = self.get_txt(self.f_ui, k, (110, 75, 20))
            self.bg.blit(kt, kt.get_rect(center=(cx, self.r_pan.top + int(15 * sc))))

        self.scr.blit(self.bg, (0, 0))
        self.render_ui(full=True)
        pygame.display.flip()

    def lvl(self):
        l = 1 + self.clicks // 25
        return l, 2 ** min(l - 1, 20), self.clicks % 25

    def render_fps(self, fps):
        self.draw_box(self.scr, self.r_fps, CARD)
        ft = self.get_txt(self.f_fps, str(fps), TXT)
        self.scr.blit(ft, ft.get_rect(center=self.r_fps.center))
        return self.r_fps

    def render_coin(self, pressed):
        self.scr.blit(self.bg, self.r_coin, self.r_coin)
        ci = self.c_sm if pressed else self.c_norm
        self.scr.blit(ci, ci.get_rect(center=self.r_coin.center))
        return self.r_coin

    def render_ui(self, full=False):
        sc = self.sc
        dirty_rects = []

        # 1. Кнопка звука
        self.draw_box(self.scr, self.r_snd, CARD if self.snd_on else BTN_OFF)
        st = self.get_txt(self.f_ui, "ЗВУК: ВКЛ" if self.snd_on else "ЗВУК: ВЫКЛ", TXT)
        self.scr.blit(st, st.get_rect(center=self.r_snd.center))
        dirty_rects.append(self.r_snd)

        # 2. Счёт
        self.scr.blit(self.bg, self.r_score, self.r_score)
        sc_t = self.get_txt(self.f_big, fmt(self.score), TXT)
        self.scr.blit(sc_t, sc_t.get_rect(center=self.r_score.center))
        dirty_rects.append(self.r_score)

        # 3. Уровень и прогресс-бар
        self.scr.blit(self.bg, self.r_lvl, self.r_lvl)
        l, m, pr = self.lvl()
        bw, bh = int(280 * sc), int(8 * sc)
        bx, by = (self.w - bw) // 2, int(98 * sc)
        lt = self.get_txt(self.f_ui, f"Уровень {l} (x{fmt(m)})", TXT)
        self.scr.blit(lt, (bx, by - int(16 * sc)))
        pt = self.get_txt(self.f_ui, f"{pr} / 25 кликов", TXT)
        self.scr.blit(pt, (bx + bw - pt.get_width(), by - int(16 * sc)))
        pygame.draw.rect(self.scr, (140, 85, 0), (bx, by, bw, bh), border_radius=4)
        if pr > 0:
            pygame.draw.rect(self.scr, (255, 225, 90), (bx, by, int(bw * pr / 25), bh), border_radius=4)
        pygame.draw.rect(self.scr, BDR, (bx, by, bw, bh), 1, border_radius=4)
        dirty_rects.append(self.r_lvl)

        # 4. Статистика в нижней панели
        pygame.draw.rect(self.scr, CARD, (self.r_pan.left + 4, self.r_pan.top + int(23 * sc), self.r_pan.width - 8, int(22 * sc)))
        cw = self.r_pan.width // 3
        for i, v in enumerate((fmt(self.clicks), f"+{fmt(self.pwr * m)}", f"{fmt(self.cps)} /с")):
            cx = self.r_pan.left + cw * i + cw // 2
            vt = self.get_txt(self.f_st, v, TXT)
            self.scr.blit(vt, vt.get_rect(center=(cx, self.r_pan.top + int(34 * sc))))
        dirty_rects.append(self.r_stats)

        # 5. Кнопки улучшений
        for r, ok, t1, t2 in [
            (self.b_pwr, self.score >= self.p_cost, "Сила +1", f"Цена: {fmt(self.p_cost)}"),
            (self.b_aut, self.score >= self.a_cost, "Авто +1/с", f"Цена: {fmt(self.a_cost)}")
        ]:
            self.draw_box(self.scr, r, BTN_ON if ok else BTN_OFF)
            s1 = self.get_txt(self.f_ui, t1, TXT)
            s2 = self.get_txt(self.f_ui, t2, TXT)
            self.scr.blit(s1, s1.get_rect(center=(r.centerx, r.top + int(11 * sc))))
            self.scr.blit(s2, s2.get_rect(center=(r.centerx, r.top + int(24 * sc))))
            dirty_rects.append(r)

        if full:
            dirty_rects.append(self.render_coin(False))
            dirty_rects.append(self.render_fps(0))

        return dirty_rects

    def run(self):
        clk = pygame.time.Clock()
        la = pygame.time.get_ticks()
        lf = 0
        was_pressed = False
        run = True

        while run:
            now = pygame.time.get_ticks()
            dirty = []
            ui_changed = False

            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    run = False
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    p = e.pos
                    if self.r_coin.collidepoint(p):
                        self.score += self.pwr * self.lvl()[1]
                        self.clicks += 1
                        self.press_t = now + 55
                        ui_changed = True
                        if self.snd_on and self.snd and now - self.last_snd >= 35:
                            self.snd.play()
                            self.last_snd = now
                    elif self.r_snd.collidepoint(p):
                        self.snd_on = not self.snd_on
                        ui_changed = True
                    elif self.r_res.collidepoint(p):
                        self.ri = (self.ri + 1) % len(RES)
                        self.setup()
                        continue
