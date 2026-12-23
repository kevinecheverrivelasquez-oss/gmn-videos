# Dibuja la pantalla gigante cuadro por cuadro según episodio.json.
# Cada línea puede traer "pantalla": {"arriba", "grande", "abajo"} o un
# contador: {"arriba", "contador": 75000000, "prefijo": "€ ", "sufijo": "", "abajo"}.
import json, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AS = os.environ.get('GMN_ASSETS', '.')
T = json.load(open('timing.json')); FPS = T['fps']; N = T['frames']; st = T['starts']
EP = json.load(open('episodio.json')); LN = EP['lineas']
A = AS + '/Anton-Regular.ttf'
CY = (54, 224, 255); W = (255, 255, 255); GOLD = (255, 206, 64)
logo = Image.open(AS + '/escudo.png').convert('RGBA'); logo = logo.crop(logo.getbbox())
FC = {}
def font(s):
    if s not in FC: FC[s] = ImageFont.truetype(A, s)
    return FC[s]
def fit(d, txt, size, w=600):
    while size > 20 and d.textbbox((0, 0), txt, font=font(size))[2] > w: size -= 2
    return font(size)
def ctext(d, y, txt, size, fill, w=640):
    f = fit(d, txt, size, w - 40); b = d.textbbox((0, 0), txt, font=f)
    d.text(((w - (b[2] - b[0])) / 2 - b[0], y), txt, font=f, fill=fill)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x):   # entra pasándose un poco y rebota
    x = max(0, min(1, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def pop(k):    # golpe de tamaño que se apaga en ~8 cuadros
    return 1 + 0.22 * max(0, 1 - k / 8) if k >= 0 else 1
def base():
    im = Image.new('RGB', (640, 360)); d = ImageDraw.Draw(im)
    for y in range(360): d.line([(0, y), (640, y)], fill=(8 + int(10 * y / 360), 10, 28 + int(20 * y / 360)))
    return im
# rangos de cada tarjeta: desde poco antes de la línea hasta la siguiente
cards = []
for i, l in enumerate(LN):
    if l.get('pantalla'):
        a = int(st[i] * FPS) - 12
        b = int(st[i + 1] * FPS) - 4 if i + 1 < len(LN) else N
        cards.append((a, b, int(st[i] * FPS), l['pantalla']))
lg = logo.resize((int(logo.width * 250 / logo.height), 250))
os.makedirs('scr/jumbo', exist_ok=True)
for f in range(N):
    im = base(); d = ImageDraw.Draw(im)
    c = next((c for c in cards if c[0] <= f < c[1]), None)
    if c:
        a, b, s, p = c; k = f - s
        if p.get('arriba'): ctext(d, 34, p['arriba'], 50, CY)
        if 'contador' in p:
            x = ease((k - 6) / 55); tot = p['contador']
            v = tot if x >= 1 else int(round(tot * x / max(1, tot // 7500))) * max(1, tot // 7500)
            v = min(v, tot)
            sv = p.get('prefijo', '') + f'{v:,}'.replace(',', '.') + p.get('sufijo', '')
            kl = k - 61   # cuadros desde que el número llega a su valor
            if p.get('racha'):   # (22 dic) el número va al ritmo de los balones que se encienden
                nr = int(p['racha']); nl = max(0, min(nr, (k - 6) // 5 + 1)); v = min(nl, tot)
                sv = p.get('prefijo', '') + f'{v}' + p.get('sufijo', ''); kl = k - (6 + (nr - 1) * 5)
                x = 1 if kl >= 0 else 0.5
            sz = int(96 * pop(kl)) if x >= 1 else int(96 * (1 + 0.04 * math.sin(k * 1.3)))
            ctext(d, 118 - (sz - 96) // 2, sv, sz, GOLD if x >= 1 else W)
            if x >= 1 and p.get('abajo'):
                dy = int(40 * (1 - ease(kl / 7))); ctext(d, (306 if p.get('jugada') else (232 if (p.get('linea') or p.get('racha')) else 252)) + dy, p['abajo'], (36 if p.get('jugada') else (38 if (p.get('linea') or p.get('racha')) else 48)), W)
            if 0 <= kl < 4: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.45 * (1 - kl / 4)); d = ImageDraw.Draw(im)
        else:
            if 0 <= k < 4: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.4 * (1 - k / 4)); d = ImageDraw.Draw(im)
            if p.get('arriba') and 0 <= k < 4: ctext(d, 34, p['arriba'], 50, CY)
            if p.get('grande'):
                sc_ = max(0.2, back(k / 12))
                sz = int(96 * sc_); ctext(d, 118 - (sz - 96) // 2, p['grande'], sz, GOLD)
            ka_ = int(p['jugada'].get('fin', 66)) if p.get('jugada') else 14
            if p.get('abajo') and k > ka_:
                dy = int(40 * (1 - ease((k - ka_) / 7))); ctext(d, (306 if p.get('jugada') else (232 if (p.get('linea') or p.get('racha')) else 252)) + dy, p['abajo'], (36 if p.get('jugada') else (38 if (p.get('linea') or p.get('racha')) else 48)), W)

        # (20 dic) pizarra de la jugada en la pantalla gigante: "jugada": {"tipo": "pase"|"tiro_libre", "nombres": [...]}
        if p.get('jugada'):
            jg = p['jugada']; X0, Y0, X1, Y1 = 40, 94, 600, 292
            sh = ease((k + 8) / 10)          # la cancha se abre desde el centro
            cx_ = (X0 + X1) / 2; xa = cx_ - (cx_ - X0) * sh; xb = cx_ + (X1 - cx_) * sh
            for j in range(8):               # franjas de pasto
                xa_ = X0 + j * (X1 - X0) / 8; xb_ = X0 + (j + 1) * (X1 - X0) / 8
                xa_, xb_ = max(xa_, xa), min(xb_, xb)
                if xb_ > xa_: d.rectangle([xa_, Y0, xb_, Y1], fill=(14, 70, 44) if j % 2 else (18, 84, 52))
            LW = (200, 230, 215)
            if sh > 0.95:
                d.rectangle([X0, Y0, X1, Y1], outline=LW, width=2)
                d.line([(X0 + 120, Y0), (X0 + 120, Y1)], fill=LW, width=2)
                d.arc([X0 + 80, (Y0 + Y1) / 2 - 40, X0 + 160, (Y0 + Y1) / 2 + 40], -90, 90, fill=LW, width=2)
                d.rectangle([X1 - 90, Y0 + 30, X1, Y1 - 30], outline=LW, width=2)
                d.rectangle([X1 - 34, Y0 + 66, X1, Y1 - 66], outline=LW, width=2)
                d.rectangle([X1, Y0 + 80, X1 + 12, Y1 - 80], outline=W, width=3)   # arco
            def dot(x, y, col, name=None, r=10):
                d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(10, 10, 20), width=2)
                if name:
                    f_ = font(20); b_ = d.textbbox((0, 0), name, font=f_)
                    tx = x - (b_[2] - b_[0]) / 2 - b_[0]; ty = y - r - 26
                    d.rectangle([tx - 5, ty + b_[1] - 2, tx + b_[2] - b_[0] + 5, ty + b_[3] + 2], fill=(10, 10, 30))
                    d.text((tx, ty), name, font=f_, fill=CY)
            def lerp(a_, b_, t_): return (a_[0] + (b_[0] - a_[0]) * t_, a_[1] + (b_[1] - a_[1]) * t_)
            def bez(a_, c_, b_, t_):
                u = 1 - t_; return (u * u * a_[0] + 2 * u * t_ * c_[0] + t_ * t_ * b_[0], u * u * a_[1] + 2 * u * t_ * c_[1] + t_ * t_ * b_[1])
            def trail(pts, col):
                for j in range(0, len(pts) - 1, 2): d.line([pts[j], pts[j + 1]], fill=col, width=4)
            nm = jg.get('nombres', [])
            gol_k = None
            if jg.get('tipo') == 'tiro_libre':
                bp = (380, 214); goal = (X1 - 3, Y0 + 86)
                for j in range(4): dot(452, 176 + j * 17, (235, 235, 235), r=8)          # barrera
                dot(X1 - 6, (Y0 + Y1) / 2 + 10, (90, 90, 100), r=9)                       # arquero
                dot(bp[0] - 24, bp[1] + 14, (210, 25, 45), nm[0] if nm else None)
                t_ = ease((k - 16) / 26); n_ = int(40 * t_)
                pts = [bez(bp, (500, 70), goal, j / 40) for j in range(n_ + 1)]
                trail(pts, GOLD)
                bx, by = bez(bp, (500, 70), goal, t_)
                rr = 6 + 4 * math.sin(math.pi * t_)                                       # la pelota sube y baja
                d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=W, outline=GOLD, width=2)
                if t_ >= 1: gol_k = k - 42
            else:
                a_ = (150, 236); r0, r1 = (430, 150), (520, 132); goal = (X1 - 2, (Y0 + Y1) / 2 + 8)
                rk = ease((k - 10) / 30); rp = lerp(r0, r1, rk)
                dm = lerp((452, 166), (470, 160), rk)                                    # su marca se queda
                dot(dm[0], dm[1], (142, 31, 47), r=9)
                dot(a_[0], a_[1], W, nm[0] if nm else None)
                dot(rp[0], rp[1], W, nm[1] if len(nm) > 1 else None)
                t1 = ease((k - 10) / 30); n_ = int(40 * t1)
                pts = [bez(a_, (330, 40), r1, j / 40) for j in range(n_ + 1)]
                trail(pts, GOLD)
                if k < 42:
                    bx, by = bez(a_, (330, 40), r1, t1); rr = 6 + 5 * math.sin(math.pi * t1)
                else:
                    t2 = ease((k - 44) / 10); bx, by = lerp(r1, goal, t2); rr = 6
                    if k >= 44: trail([lerp(r1, goal, j / 20) for j in range(int(20 * t2) + 1)], CY)
                    if t2 >= 1: gol_k = k - 54
                d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=W, outline=GOLD, width=2)
            if gol_k is not None and gol_k >= 0:
                if gol_k < 4: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.4 * (1 - gol_k / 4)); d = ImageDraw.Draw(im)
                sz = int(84 * max(0.2, back(gol_k / 10)))
                f_ = fit(d, 'GOL', sz); b_ = d.textbbox((0, 0), 'GOL', font=f_)
                cxg = 230 if jg.get('tipo') == 'tiro_libre' else 330
                gx_, gy_ = cxg - (b_[2] - b_[0]) / 2 - b_[0], 150 - sz // 2
                d.text((gx_ + 3, gy_ + 3), 'GOL', font=f_, fill=(10, 10, 30)); d.text((gx_, gy_), 'GOL', font=f_, fill=GOLD)
        # (18 dic) barras con los colores de cada equipo a los lados: "colores": ["#hex izq", "#hex der"]
        if p.get('colores'):
            ci, cd = [tuple(int(h.lstrip('#')[j:j + 2], 16) for j in (0, 2, 4)) for h in p['colores'][:2]]
            bw = int(22 * ease((k + 8) / 10))
            for x_ in range(bw):
                t_ = 1 - x_ / 22 * 0.55
                d.line([(x_, 0), (x_, 359)], fill=tuple(int(v * t_) for v in ci))
                d.line([(639 - x_, 0), (639 - x_, 359)], fill=tuple(int(v * t_) for v in cd))
            if bw > 2:
                d.line([(bw, 0), (bw, 359)], fill=GOLD, width=2); d.line([(639 - bw, 0), (639 - bw, 359)], fill=GOLD, width=2)
        # (20 dic) línea de tiempo de la carrera: "linea": ["2003", "2004", ...], "activo": índice del año de esta línea
        if p.get('linea'):
            ys = p['linea']; ac = p.get('activo', len(ys) - 1); n_ = len(ys)
            xs = [70 + j * (500 / max(1, n_ - 1)) for j in range(n_)]; yl = 310
            d.line([(xs[0], yl), (xs[-1], yl)], fill=(70, 70, 110), width=3)
            gx = xs[max(0, ac - 1)] + (xs[ac] - xs[max(0, ac - 1)]) * ease((k - 4) / 14)
            d.line([(xs[0], yl), (gx, yl)], fill=GOLD, width=4)
            for j, xj in enumerate(xs):
                if j < ac or (j == ac and gx >= xj - 1):
                    r = 6 if j < ac else int(9 + 3 * pop(k - 18) - 3 + 1.5 * math.sin(k * 0.25))
                    d.ellipse([xj - r, yl - r, xj + r, yl + r], fill=GOLD if j < ac else W, outline=GOLD, width=2)
                else:
                    d.ellipse([xj - 5, yl - 5, xj + 5, yl + 5], outline=(110, 110, 150), width=2)
                f_ = font(22 if j == ac else 19); b_ = d.textbbox((0, 0), ys[j], font=f_)
                d.text((xj - (b_[2] - b_[0]) / 2 - b_[0], yl + 9 - b_[1]), ys[j], font=f_,
                       fill=(CY if j == ac else (GOLD if j < ac else (120, 120, 160))))
        # (22 dic) racha de partidos: "racha": 7 -> fila de balones que se encienden uno por uno en dorado,
        #   con chispa al encender y el último latiendo con un halo (video de Camilo Durán).
        if p.get('racha'):
            n_ = int(p['racha']); yl = 306; R = 15
            xs = [90 + j * (460 / max(1, n_ - 1)) for j in range(n_)]
            step = 5; k0 = 6
            lit = [k - (k0 + j * step) for j in range(n_)]
            last_on = max([j for j in range(n_) if lit[j] >= 0], default=-1)
            d.line([(xs[0], yl), (xs[-1], yl)], fill=(60, 60, 100), width=3)
            if last_on >= 0:
                gx = xs[last_on]
                d.line([(xs[0], yl), (gx, yl)], fill=GOLD, width=5)
            for j, xj in enumerate(xs):
                kk = lit[j]
                if kk >= 0:
                    r = R * pop(kk) * (1.18 if j == n_ - 1 else 1)
                    if j == n_ - 1 and kk > 8:
                        g = 0.5 + 0.5 * math.sin(kk * 0.3)
                        rr = r + 7 + 4 * g
                        d.ellipse([xj - rr, yl - rr, xj + rr, yl + rr], outline=(255, 170 + int(50 * g), 40), width=3)
                    d.ellipse([xj - r, yl - r, xj + r, yl + r], fill=GOLD, outline=W, width=2)
                    pr = r * 0.42; pts = [(xj + pr * math.cos(math.radians(-90 + 72 * q)), yl + pr * math.sin(math.radians(-90 + 72 * q))) for q in range(5)]
                    d.polygon(pts, fill=(40, 26, 10))
                    for q in range(5):
                        ox, oy = pts[q]; ex = xj + (ox - xj) * 2.1; ey = yl + (oy - yl) * 2.1
                        d.line([(ox, oy), (ex, ey)], fill=(120, 80, 20), width=2)
                    if 0 <= kk < 7:   # chispa al encender
                        L_ = r + 6 + 18 * (kk / 7)
                        for q in range(8):
                            an = math.radians(q * 45 + 22)
                            d.line([(xj + (r + 3) * math.cos(an), yl + (r + 3) * math.sin(an)), (xj + L_ * math.cos(an), yl + L_ * math.sin(an))], fill=W, width=2)
                else:
                    d.ellipse([xj - 11, yl - 11, xj + 11, yl + 11], outline=(110, 110, 150), width=2)
                f_ = font(17); t_ = str(j + 1); b_ = d.textbbox((0, 0), t_, font=f_)
                d.text((xj - (b_[2] - b_[0]) / 2 - b_[0], yl + R + (14 if j == n_ - 1 else 8) - b_[1]), t_, font=f_, fill=(GOLD if kk >= 0 else (110, 110, 150)))
    else:
        im.paste(lg, ((640 - lg.width) // 2, 20), lg)
        ctext(d, 282, 'GOL DE MEDIA NOCHE', 48, CY)
    im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(3)), 0.25)
    im.save(f'scr/jumbo/{f + 1:04d}.png')
print('pantallas', N, len(cards))
