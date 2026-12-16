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
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
SHAPED = {'ar': 'Segoe UI', 'hi': 'Nirmala UI'}  # Pillow'da raqm yok: bu yazılar tarayıcıda çizilir
_cache = {}


def browser_text(text, family, px, weight, rtl):
    """Metni başsız Chrome ile şeffaf PNG'ye çizer ve mürekkep kutusuna kırpar (beyaz, sonra renklenir)."""
    import subprocess, tempfile, hashlib
    key = (text, family, px, weight)
    if key in _cache:
        return _cache[key]
    tmp = Path(tempfile.gettempdir()) / 'kumsaati_txt'
    tmp.mkdir(exist_ok=True)
    h = hashlib.md5(repr(key).encode()).hexdigest()
    html, png = tmp / f'{h}.html', tmp / f'{h}.png'
    html.write_text(f"""<!doctype html><meta charset=utf-8><style>html,body{{margin:0;background:transparent}}
span{{position:absolute;left:100px;top:100px;white-space:nowrap;font:{weight} {px}px '{family}';color:#fff}}</style>
<span dir="{'rtl' if rtl else 'ltr'}">{text}</span>""", encoding='utf-8')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--default-background-color=00000000', f'--screenshot={png}', '--window-size=2400,500',
                    html.as_uri()], check=True, capture_output=True, timeout=60)
    im = Image.open(png).convert('RGBA')
    im = im.crop(im.getchannel('A').getbbox())
    _cache[key] = im
    return im


def text_size(d, text, font, lang):
    if lang in SHAPED:
        return browser_text(text, SHAPED[lang], font.size, 700 if 'b' in Path(font.path).stem[-2:] else 400,
                            lang == 'ar').size[0]
    return d.textlength(text, font=font)


def put_text(img, xy, text, font, fill, anchor, lang, glow=0):
    """anchor: l/r/m yatay + s (taban) ya da m (orta) dikey. glow>0: bulanık ışıltı."""
    x, y = xy
    if lang not in SHAPED:
        if glow:
            g = Image.new('RGBA', img.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).text(xy, text, font=font, fill=fill[:3] + (120,), anchor=anchor)
            img.alpha_composite(g.filter(ImageFilter.GaussianBlur(glow)))
        ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, anchor=anchor)
        return
    bold = Path(font.path).stem.lower() in ('segoeuib', 'seguibl')
    w = browser_text(text, SHAPED[lang], font.size, 900 if 'seguibl' in font.path else (700 if bold else 400),
                     lang == 'ar')
    tw, th = w.size
    left = {'l': x, 'r': x - tw, 'm': x - tw / 2}[anchor[0]]
    top = y - th if anchor[1] in 'sd' else y - th / 2 if anchor[1] == 'm' else y
    col = Image.new('RGBA', w.size, fill[:3] + (255,))
    col.putalpha(w.getchannel('A'))
    pos = (int(left), int(top))
    if glow:
        g = Image.new('RGBA', img.size, (0, 0, 0, 0))
        gc = col.copy(); gc.putalpha(w.getchannel('A').point(lambda a: a * 120 // 255))
        g.alpha_composite(gc, pos)
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(glow)))
    img.alpha_composite(col, pos)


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


def pill(img, d, box, label, selected, accent, font, lang, swatch=None):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=(y1 - y0) / 2, fill=PANEL, outline=accent if selected else LINE, width=3)
    col = accent if selected else TEXT
    tw = text_size(d, label, font, lang)
    sw = 0
    if swatch:
        sw = 32 + 16
    tx = (x0 + x1 - tw - sw) / 2
    ty = (y0 + y1) / 2
    if swatch:
        d.ellipse([tx, ty - 16, tx + 32, ty + 16], fill=swatch)
        tx += sw
    put_text(img, (tx, ty), label, font, col, 'lm', lang)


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
    rtl = lang == 'ar'
    put_text(img, (W - hx if rtl else hx, hy), time_txt, f_time, accent, 'rs' if rtl else 'ls', 'en', glow=14)
    put_text(img, (hx if rtl else W - hx, hy), status, f_stat, MUTED, 'ls' if rtl else 'rs', lang)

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
        j = 4 - i if rtl else i
        pill(img, d, (pad + j * cw + m, row1_y0, pad + (j + 1) * cw - m, row1_y1), lab, s, accent, f_pill, lang)
    tools = [(t['reset'], False, None), (t['color'], False, accent), (t['sound'], True, None)]
    cw = (W - 2 * pad) / 3
    for i, (lab, s, sw) in enumerate(tools):
        j = 2 - i if rtl else i
        pill(img, d, (pad + j * cw + m, row2_y0, pad + (j + 1) * cw - m, row2_y1), lab, s, accent, f_pill, lang,
             swatch=sw)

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
    'es': {'min': '%d min', 'custom': 'Otro', 'reset': 'Reiniciar', 'color': 'Color', 'sound': 'Sonido',
           'running': 'Fluyendo', 'done': 'Terminado', 'title': 'Reloj de Arena LED',
           'tag': ['Gira el teléfono,', 'mira fluir la arena']},
    'pt': {'min': '%d min', 'custom': 'Outro', 'reset': 'Reiniciar', 'color': 'Cor', 'sound': 'Som',
           'running': 'Escorrendo', 'done': 'Terminou', 'title': 'Ampulheta LED',
           'tag': ['Vire o celular,', 'veja a areia escorrer']},
    'de': {'min': '%d Min', 'custom': 'Eigene', 'reset': 'Zurücksetzen', 'color': 'Farbe', 'sound': 'Ton',
           'running': 'Läuft', 'done': 'Fertig', 'title': 'LED Sanduhr',
           'tag': ['Handy umdrehen,', 'Sand rieseln sehen']},
    'fr': {'min': '%d min', 'custom': 'Autre', 'reset': 'Réinitialiser', 'color': 'Couleur', 'sound': 'Son',
           'running': 'En cours', 'done': 'Terminé', 'title': 'Sablier LED',
           'tag': ['Retournez le téléphone,', 'le sable s\u2019écoule']},
    'ru': {'min': '%d мин', 'custom': 'Своё', 'reset': 'Сброс', 'color': 'Цвет', 'sound': 'Звук',
           'running': 'Сыплется', 'done': 'Готово', 'title': 'LED Песочные часы',
           'tag': ['Переверните телефон,', 'и песок посыплется']},
    'ar': {'min': '%d دقيقة', 'custom': 'مخصص', 'reset': 'إعادة ضبط', 'color': 'اللون', 'sound': 'الصوت',
           'running': 'يتدفق', 'done': 'انتهى', 'title': 'ساعة رملية LED',
           'tag': ['اقلب هاتفك،', 'وشاهد الرمال تتدفق']},
    'hi': {'min': '%d मिनट', 'custom': 'कस्टम', 'reset': 'रीसेट', 'color': 'रंग', 'sound': 'ध्वनि',
           'running': 'चल रही है', 'done': 'समाप्त', 'title': 'एलईडी रेत घड़ी',
           'tag': ['फ़ोन पलटें,', 'रेत को बहते देखें']},
    'id': {'min': '%d mnt', 'custom': 'Kustom', 'reset': 'Atur ulang', 'color': 'Warna', 'sound': 'Suara',
           'running': 'Mengalir', 'done': 'Selesai', 'title': 'Jam Pasir LED',
           'tag': ['Balik ponselmu,', 'lihat pasir mengalir']},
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
    draw_hourglass(img, 210 if lang == 'ar' else W - 210, H / 2, 218, THEMES['amber'],
                   settled(100, True), settled(60, True), True)
    t = STR[lang]
    maxw = 560
    size = 70
    while text_size(d, t['title'], ImageFont.truetype(FONT_BL, size), lang) > maxw:
        size -= 2
    f1 = ImageFont.truetype(FONT_BL, size)
    size2 = 32
    while max(text_size(d, ln, ImageFont.truetype(FONT_R, size2), lang) for ln in t['tag']) > maxw:
        size2 -= 1
    f2 = ImageFont.truetype(FONT_R, size2)
    rtl = lang == 'ar'
    x, ax = (W - 70, 'r') if rtl else (70, 'l')
    put_text(img, (x, 230), t['title'], f1, THEMES['amber'], ax + 's', lang, glow=12)
    for i, line in enumerate(t['tag']):
        put_text(img, (x, 300 + i * 46), line, f2, TEXT, ax + 'm', lang)
    img.convert('RGB').save(OUT / f'feature-1024x500-{lang}.png', optimize=True)


if __name__ == '__main__':
    import sys
    if '--no-icon' not in sys.argv:
        icon()
    for lang in [a for a in sys.argv[1:] if not a.startswith('--')] or list(STR):
        t = STR[lang]
        feature(lang)
        screenshot(f'{lang}-1-running.png', lang, 'amber', 1, '00:37', t['running'], 98, 61, True)
        screenshot(f'{lang}-2-cyan.png', lang, 'cyan', 5, '04:12', t['running'], 134, 25, True)
        screenshot(f'{lang}-3-pink.png', lang, 'pink', 10, '02:15', t['running'], 36, 123, True)
        screenshot(f'{lang}-4-done.png', lang, 'green', 3, '00:00', t['done'], 0, 160, False)
    print('ok')
