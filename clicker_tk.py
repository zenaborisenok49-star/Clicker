import math
import array
import pygame

pygame.init()
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=256)
    SOUND_AVAILABLE = True
except Exception:
    SOUND_AVAILABLE = False

RESOLUTIONS = [
    (640, 480, "640x480 (4:3)"),
    (800, 600, "800x600 (4:3)"),
    (1024, 768, "1024x768 (4:3)"),
    (1280, 960, "1280x960 (4:3)"),
    (1920, 1080, "1920x1080 (Full HD)"),
]

BG_COLOR = (204, 132, 0)
CARD_BG = (245, 238, 220)
BORDER_COLOR = (90, 55, 0)
TEXT_DARK = (40, 25, 0)
BTN_COLOR = (235, 175, 45)
BTN_HOVER = (250, 195, 65)
BTN_DISABLED = (180, 160, 130)

def make_click_sound():
    if not SOUND_AVAILABLE:
        return None
    sample_rate = 44100
    duration = 0.035
    n_samples = int(sample_rate * duration)
    buf = array.array("h")
    for i in range(n_samples):
        t = i / sample_rate
        env = max(0.0, 1.0 - (i / n_samples))
        val = int(12000 * env * math.sin(2.0 * math.pi * 880.0 * t))
        buf.append(val)
    return pygame.mixer.Sound(buffer=buf)

def render_coin_surface(size, scale_factor=1.0):
    s = int(size * scale_factor)
    surf = pygame.Surface((s, s), pygame.SRCALPHA)
    cx, cy = s // 2, s // 2
    r_outer = int(s * 0.34)
    r_mid = int(s * 0.25)
    r_inner = int(s * 0.19)

    spike_len = int(s * 0.46)
    spike_w = int(s * 0.055)
    for angle_deg in (0, 90, 180, 270):
        rad = math.radians(angle_deg)
        perp = math.radians(angle_deg + 90)
        tip = (cx + math.cos(rad) * spike_len, cy + math.sin(rad) * spike_len)
        p1 = (cx + math.cos(perp) * spike_w, cy + math.sin(perp) * spike_w)
        p2 = (cx - math.cos(perp) * spike_w, cy - math.sin(perp) * spike_w)
        pygame.draw.polygon(surf, (230, 160, 20), [tip, p1, p2])
        pygame.draw.polygon(surf, BORDER_COLOR, [tip, p1, p2], max(2, s // 110))

    pygame.draw.circle(surf, (218, 145, 10), (cx, cy), r_outer)
    pygame.draw.circle(surf, BORDER_COLOR, (cx, cy), r_outer, max(2, s // 90))
    pygame.draw.circle(surf, (255, 200, 30), (cx, cy), r_mid)
    pygame.draw.circle(surf, BORDER_COLOR, (cx, cy), r_mid, max(2, s // 100))
    pygame.draw.circle(surf, (255, 225, 70), (cx, cy), r_inner)
    pygame.draw.circle(surf, BORDER_COLOR, (cx, cy), r_inner, max(2, s // 110))

    f_font = pygame.font.SysFont("Arial", max(16, int(s * 0.24)), bold=True)
    f_shadow = f_font.render("F", True, (150, 95, 0))
    f_text = f_font.render("F", True, (255, 255, 255))
    surf.blit(f_shadow, f_shadow.get_rect(center=(cx + 2, cy + 2)))
    surf.blit(f_text, f_text.get_rect(center=(cx, cy)))
    return surf

def fmt_num(n):
    return f"{int(n):,}".replace(",", " ")

class ClickerGame:
    def __init__(self):
        self.res_idx = 0
        self.score = 0
        self.clicks = 0
        self.click_power = 1
        self.auto_cps = 0
        self.power_cost = 15
        self.auto_cost = 50
        self.sound_on = True
        self.click_sound = make_click_sound()
        self.coin_pressed_until = 0
        self.dirty = True
        self.setup_display()

    def setup_display(self):
        w, h, _ = RESOLUTIONS[self.res_idx]
        self.w, self.h = w, h
        self.screen = pygame.display.set_mode((w, h), vsync=0)
        pygame.display.set_caption("F-Token Clicker 4:3")

        sc = h / 480.0
        self.sc = sc
        self.font_fps = pygame.font.SysFont("Consolas", max(12, int(15 * sc)), bold=True)
        self.font_ui = pygame.font.SysFont("Arial", max(10, int(11 * sc)), bold=True)
        self.font_score = pygame.font.SysFont("Arial", max(20, int(28 * sc)), bold=True)
        self.font_stat = pygame.font.SysFont("Arial", max(12, int(14 * sc)), bold=True)

        self.fps_rect = pygame.Rect(int(12 * sc), int(10 * sc), int(58 * sc), int(24 * sc))
        self.sound_rect = pygame.Rect(int(76 * sc), int(10 * sc), int(54 * sc), int(24 * sc))
        self.res_rect = pygame.Rect(w - int(155 * sc), int(10 * sc), int(143 * sc), int(24 * sc))

        box_size = int(210 * sc)
        self.coin_box = pygame.Rect((w - box_size) // 2, int(130 * sc), box_size, box_size)
        self.coin_normal = render_coin_surface(box_size, 1.0)
        self.coin_small = render_coin_surface(box_size, 0.93)

        panel_w = int(310 * sc)
        panel_h = int(102 * sc)
        px = (w - panel_w) // 2
        py = h - panel_h - int(14 * sc)
        self.panel_rect = pygame.Rect(px, py, panel_w, panel_h)

        btn_w = (panel_w - int(30 * sc)) // 2
        btn_h = int(34 * sc)
        by = py + panel_h - btn_h - int(10 * sc)
        self.btn_power = pygame.Rect(px + int(10 * sc), by, btn_w, btn_h)
        self.btn_auto = pygame.Rect(px + panel_w - btn_w - int(10 * sc), by, btn_w, btn_h)

        self.dirty = True

    def get_level_info(self):
        level = 1 + self.clicks // 25
        mult = 2 ** min(level - 1, 20)
        prog = self.clicks % 25
        return level, mult, prog, 25

    def handle_click(self, pos):
        if self.coin_box.collidepoint(pos):
            _, mult, _, _ = self.get_level_info()
            self.score += self.click_power * mult
            self.clicks += 1
            self.coin_pressed_until = pygame.time.get_ticks() + 65
            if self.sound_on and self.click_sound:
                self.click_sound.play()
            self.dirty = True
        elif self.sound_rect.collidepoint(pos):
            self.sound_on = not self.sound_on
            self.dirty = True
        elif self.res_rect.collidepoint(pos):
            self.res_idx = (self.res_idx + 1) % len(RESOLUTIONS)
            self.setup_display()
        elif self.btn_power.collidepoint(pos) and self.score >= self.power_cost:
            self.score -= self.power_cost
            self.click_power += 1
            self.power_cost = int(self.power_cost * 1.45)
            self.dirty = True
        elif self.btn_auto.collidepoint(pos) and self.score >= self.auto_cost:
            self.score -= self.auto_cost
            self.auto_cps += 1
            self.auto_cost = int(self.auto_cost * 1.55)
            self.dirty = True

    def draw_box(self, rect, fill, border=BORDER_COLOR, radius=4):
        pygame.draw.rect(self.screen, fill, rect, border_radius=radius)
        pygame.draw.rect(self.screen, border, rect, max(1, int(1.5 * self.sc)), border_radius=radius)

    def draw_full_ui(self, fps_val):
        sc = self.sc
        self.screen.fill(BG_COLOR)

        # Верхние кнопки
        self.draw_box(self.fps_rect, CARD_BG)
        fps_txt = self.font_fps.render(str(fps_val), True, TEXT_DARK)
        self.screen.blit(fps_txt, fps_txt.get_rect(center=self.fps_rect.center))

        self.draw_box(self.sound_rect, CARD_BG if self.sound_on else BTN_DISABLED)
        snd_txt = self.font_ui.render("ЗВУК: ВКЛ" if self.sound_on else "ЗВУК: ВЫКЛ", True, TEXT_DARK)
        self.screen.blit(snd_txt, snd_txt.get_rect(center=self.sound_rect.center))

        self.draw_box(self.res_rect, CARD_BG)
        res_txt = self.font_ui.render(RESOLUTIONS[self.res_idx][2], True, TEXT_DARK)
        self.screen.blit(res_txt, res_txt.get_rect(center=self.res_rect.center))

        # Счёт и уровень
        score_txt = self.font_score.render(fmt_num(self.score), True, TEXT_DARK)
        self.screen.blit(score_txt, score_txt.get_rect(center=(self.w // 2, int(62 * sc))))

        level, mult, prog, target = self.get_level_info()
        bar_w = int(280 * sc)
        bar_h = int(8 * sc)
        bx = (self.w - bar_w) // 2
        by = int(98 * sc)

        lvl_txt = self.font_ui.render(f"Уровень {level} (x{fmt_num(mult)})", True, TEXT_DARK)
        prg_txt = self.font_ui.render(f"{prog} / {target} кликов", True, TEXT_DARK)
        self.screen.blit(lvl_txt, (bx, by - int(16 * sc)))
        self.screen.blit(prg_txt, (bx + bar_w - prg_txt.get_width(), by - int(16 * sc)))

        pygame.draw.rect(self.screen, (140, 85, 0), (bx, by, bar_w, bar_h), border_radius=4)
        fill_w = int(bar_w * (prog / target))
        if fill_w > 0:
            pygame.draw.rect(self.screen, (255, 225, 90), (bx, by, fill_w, bar_h), border_radius=4)
        pygame.draw.rect(self.screen, BORDER_COLOR, (bx, by, bar_w, bar_h), 1, border_radius=4)

        # Центральная монета
        self.draw_box(self.coin_box, (224, 150, 0), radius=6)
        is_pressed = pygame.time.get_ticks() < self.coin_pressed_until
        coin_img = self.coin_small if is_pressed else self.coin_normal
        self.screen.blit(coin_img, coin_img.get_rect(center=self.coin_box.center))

        # Нижняя панель
        self.draw_box(self.panel_rect, CARD_BG, radius=6)
        col_w = self.panel_rect.width // 3
        stats = [
            ("Кликов", fmt_num(self.clicks)),
            ("За клик", f"+{fmt_num(self.click_power * mult)}"),
            ("Автоклик", f"{fmt_num(self.auto_cps)} /с"),
        ]
        for idx, (label, val) in enumerate(stats):
            cx = self.panel_rect.left + col_w * idx + col_w // 2
            l_surf = self.font_ui.render(label, True, (110, 75, 20))
            v_surf = self.font_stat.render(val, True, TEXT_DARK)
            self.screen.blit(l_surf, l_surf.get_rect(center=(cx, self.panel_rect.top + int(16 * sc))))
            self.screen.blit(v_surf, v_surf.get_rect(center=(cx, self.panel_rect.top + int(34 * sc))))

        # Кнопки прокачки
        c1 = BTN_COLOR if self.score >= self.power_cost else BTN_DISABLED
        self.draw_box(self.btn_power, c1, radius=4)
        p1 = self.font_ui.render("Сила +1", True, TEXT_DARK)
        p2 = self.font_ui.render(f"Цена: {fmt_num(self.power_cost)}", True, TEXT_DARK)
        self.screen.blit(p1, p1.get_rect(center=(self.btn_power.centerx, self.btn_power.top + int(11 * sc))))
        self.screen.blit(p2, p2.get_rect(center=(self.btn_power.centerx, self.btn_power.top + int(24 * sc))))

        c2 = BTN_COLOR if self.score >= self.auto_cost else BTN_DISABLED
        self.draw_box(self.btn_auto, c2, radius=4)
        a1 = self.font_ui.render("Авто +1/с", True, TEXT_DARK)
