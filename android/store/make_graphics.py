"""Play Store görselleri: 512x512 simge, 1024x500 öne çıkan görsel ve
1080x1920 telefon ekran görüntüleri (uygulamanın Android düzeniyle aynı ölçülerde).
Kullanım: python make_graphics.py"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).parent
SHOTS = OUT / 'shots'
N = 16
GRAINS = 160
BG = (7, 8, 10)
BOARD = (13, 15, 19)
BOARD_LINE = (30, 34, 42)
OFF_LED = (25, 27, 31)  # %5 beyaz, kart rengi üzerinde (RGBA'da karışım olmadığı için önceden hesaplı)
PANEL = (18, 20, 26)
LINE = (38, 42, 51)
TEXT = (232, 233, 236)
MUTED = (138, 143, 154)
THEMES = {'amber': (255, 176, 32), 'red': (255, 59, 59), 'green': (57, 255, 106),
          'cyan': (41, 211, 255), 'pink': (255, 79, 216), 'white': (244, 241, 234)}

FONT_B = 'C:/Windows/Fonts/segoeuib.ttf'
FONT_R = 'C:/Windows/Fonts/segoeui.ttf'
FONT_BL = 'C:/Windows/Fonts/seguibl.ttf'


def settled(count, toward_far):
    """count tanenin yer çekimi altında yığılmış hali. toward_far: (N-1,N-1) köşesine."""
    cells = sorted(((x, y) for y in range(N) for x in range(N)),
                   key=lambda c: ((-(c[0] + c[1])) if toward_far else (c[0] + c[1]), abs(c[0] - c[1])))
    g = [[0] * N for _ in range(N)]
    for x, y in cells[:count]:
        g[y][x] = 1
    return g


def draw_hourglass(img, cx, cy, d, color, top, bottom, falling=False):
    """d: bir matrisin köşegen yüksekliği (px). Işıltı ayrı katmanda bulanıklaştırılır."""
    p = d / (math.sqrt(2) * (N + 1.2))
    off = d / 2 + p * 0.15
    base = ImageDraw.Draw(img, 'RGBA')
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    leds = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(leds)

    def to_screen(mx, my, ox, oy):
        # matris yerel → 45° döndürülmüş ekran koordinatı
        a = math.pi / 4
        return (ox + mx * math.cos(a) - my * math.sin(a), oy + mx * math.sin(a) + my * math.cos(a))

    for grid, oy in ((top, cy - off), (bottom, cy + off)):
        size = p * (N + 1.2)
        h = size / 2
        corners = [to_screen(sx, sy, cx, oy) for sx, sy in ((-h, -h), (h, -h), (h, h), (-h, h))]
        base.polygon(corners, fill=BOARD, outline=BOARD_LINE)
        o = -N * p / 2 + p / 2
        for y in range(N):
            for x in range(N):
                X, Y = to_screen(o + x * p, o + y * p, cx, oy)
                if grid[y][x]:
                    r = p * 0.62
                    gd.ellipse([X - r, Y - r, X + r, Y + r], fill=color + (150,))
                    r = p * 0.36
                    ld.ellipse([X - r, Y - r, X + r, Y + r], fill=color + (255,))
                    r = p * 0.12
                    ld.ellipse([X - r, Y - r, X + r, Y + r], fill=(255, 255, 255, 200))
                else:
                    r = p * 0.3
                    base.ellipse([X - r, Y - r, X + r, Y + r], fill=OFF_LED)
    if falling:
        r = p * 0.36
        gd.ellipse([cx - p * 0.62, cy - p * 0.62, cx + p * 0.62, cy + p * 0.62], fill=color + (150,))
        ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (255,))
    glow = glow.filter(ImageFilter.GaussianBlur(p * 0.45))
    img.alpha_composite(glow)
    img.alpha_composite(leds)


def pill(d, box, label, selected, accent, font, swatch=None):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=(y1 - y0) / 2, fill=PANEL, outline=accent if selected else LINE, width=3)
    col = accent if selected else TEXT
    tw = d.textlength(label, font=font)
    sw = 0
    if swatch:
        sw = 32 + 16
    tx = (x0 + x1 - tw - sw) / 2
    ty = (y0 + y1) / 2
    if swatch:
        d.ellipse([tx, ty - 16, tx + 32, ty + 16], fill=swatch)
        tx += sw
    d.text((tx, ty), label, font=font, fill=col, anchor='lm')


def screenshot(name, lang, color_key, minutes, time_txt, status, top_n, bottom_n, falling, custom=None):
    W, H = 1080, 1920
    dp = 2.625
    accent = THEMES[color_key]
    img = Image.new('RGBA', (W, H), BG + (255,))
    d = ImageDraw.Draw(img, 'RGBA')
    t = STR[lang]

    status_bar = int(24 * dp)
    # başlık: süre ve durum
    f_time = ImageFont.truetype(FONT_B, int(42 * dp))
    f_stat = ImageFont.truetype(FONT_R, int(14 * dp))
    hx = int(16 * dp)
    hy = status_bar + int(12 * dp) + int(42 * dp * 0.62)
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((hx, hy), time_txt, font=f_time, fill=accent + (120,), anchor='ls')
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    d.text((hx, hy), time_txt, font=f_time, fill=accent, anchor='ls')
    d.text((W - hx, hy), status, font=f_stat, fill=MUTED, anchor='rs')

    # alt düğmeler (2 satır)
    pill_h = int(44 * dp)
    m = int(4 * dp)
    pad = int(12 * dp)
    f_pill = ImageFont.truetype(FONT_R, int(15 * dp))
    nav = int(24 * dp)
    row2_y1 = H - nav - int(14 * dp) - m
    row2_y0 = row2_y1 - pill_h
    row1_y1 = row2_y0 - 2 * m
    row1_y0 = row1_y1 - pill_h

    presets = [1, 3, 5, 10]
    labels = [t['min'] % k for k in presets] + [t['min'] % custom if custom else t['custom']]
    sel = [minutes == k for k in presets] + [bool(custom)]
    cw = (W - 2 * pad) / 5
    for i, (lab, s) in enumerate(zip(labels, sel)):
        pill(d, (pad + i * cw + m, row1_y0, pad + (i + 1) * cw - m, row1_y1), lab, s, accent, f_pill)
    tools = [(t['reset'], False, None), (t['color'], False, accent), (t['sound'], True, None)]
    cw = (W - 2 * pad) / 3
    for i, (lab, s, sw) in enumerate(tools):
        pill(d, (pad + i * cw + m, row2_y0, pad + (i + 1) * cw - m, row2_y1), lab, s, accent, f_pill, swatch=sw)

    # kum saati alanı
    area_top = hy + int(10 * dp)
    area_bot = row1_y0 - m
    aw, ah = W, area_bot - area_top
    dd = min(aw * 0.92, ah * 0.94 / 2)
    draw_hourglass(img, W / 2, area_top + ah / 2, dd, accent,
                   settled(top_n, True), settled(bottom_n, True), falling)

    SHOTS.mkdir(exist_ok=True)
    img.convert('RGB').save(SHOTS / name, optimize=True)


STR = {
    'tr': {'min': '%d dk', 'custom': 'Özel', 'reset': 'Sıfırla', 'color': 'Renk', 'sound': 'Ses',
           'running': 'Akıyor', 'done': 'Bitti', 'title': 'LED Kum Saati',
           'tag': ['Telefonu çevir,', 'kum akmaya başlasın']},
    'en': {'min': '%d min', 'custom': 'Custom', 'reset': 'Reset', 'color': 'Color', 'sound': 'Sound',
           'running': 'Running', 'done': 'Finished', 'title': 'LED Hourglass',
           'tag': ['Flip your phone,', 'watch the sand flow']},
}


def icon():
    s = 512
    img = Image.new('RGBA', (s, s), BOARD + (255,))
    draw_hourglass(img, s / 2, s / 2, s * 0.45, THEMES['amber'],
                   settled(96, True), settled(56, True), True)
    img.convert('RGB').save(OUT / 'icon-512.png', optimize=True)


def feature(lang):
    W, H = 1024, 500
    img = Image.new('RGBA', (W, H), BG + (255,))
    d = ImageDraw.Draw(img, 'RGBA')
    # sağda kum saati
    draw_hourglass(img, W - 210, H / 2, 218, THEMES['amber'], settled(100, True), settled(60, True), True)
    t = STR[lang]
    f1 = ImageFont.truetype(FONT_BL, 70)
    f2 = ImageFont.truetype(FONT_R, 32)
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((70, 150), t['title'], font=f1, fill=THEMES['amber'] + (110,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)))
    d.text((70, 150), t['title'], font=f1, fill=THEMES['amber'])
    for i, line in enumerate(t['tag']):
        d.text((72, 262 + i * 44), line, font=f2, fill=TEXT)
    img.convert('RGB').save(OUT / f'feature-1024x500-{lang}.png', optimize=True)


if __name__ == '__main__':
    icon()
    for lang in ('tr', 'en'):
        t = STR[lang]
        feature(lang)
        screenshot(f'{lang}-1-running.png', lang, 'amber', 1, '00:37', t['running'], 98, 61, True)
        screenshot(f'{lang}-2-cyan.png', lang, 'cyan', 5, '04:12', t['running'], 134, 25, True)
        screenshot(f'{lang}-3-pink.png', lang, 'pink', 10, '02:15', t['running'], 36, 123, True)
        screenshot(f'{lang}-4-done.png', lang, 'green', 3, '00:00', t['done'], 0, 160, False)
    print('ok')
