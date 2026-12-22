"""Intro de Gol de Media Noche (rehecha el 17 dic 2026).
Fondo violeta con rayos, título arriba, escudo de la marca y el tinto,
un balón cae entre los dos, y sale "EL CAFÉ DE MEDIANOCHE" con la etiqueta.
Arranca ya armada desde el primer cuadro: nada de negro ni fundido.

Uso:
  python3 -I intro.py SALIDA.mp4 --titulo "SANTA FE CAMPEÓN" \
      [--sub "LIGA BETPLAY · Y 2 NOVEDADES MÁS"] [--serie "EL CAFÉ|DE MEDIANOCHE"]
  (compatible con lo viejo: --nombre, --datos, --donde; GMN_SUB cambia la etiqueta)
Saca 110 cuadros a 30 fps (3,67 s) con sonido. final.sh corta en el cuadro 99.
"""
import os, sys, math, subprocess, tempfile, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(HERE, "assets")
W, H, FPS, NF = 1080, 1920, 30, 110
CY = 985
CYAN = (54, 224, 255); VIOL = (139, 61, 255); WHITE = (244, 246, 255); NAVY = (10, 8, 40)
HANDLE = "@gol.de.media.noch"


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


OUT = sys.argv[1]
TIT = arg("--titulo") or arg("--nombre") or "GOL DE MEDIA NOCHE"
DATOS = arg("--datos", "3"); DONDE = arg("--donde", "EN EUROPA")
SUB = arg("--sub") or os.environ.get("GMN_SUB") or (f"{DATOS} DATOS · 1 COLOMBIANO {DONDE}" if arg("--nombre") else "")
SERIE = (arg("--serie") or "EL CAFÉ|DE MEDIANOCHE").split("|")

FA = os.path.join(AS, "Anton-Regular.ttf")
_fc = {}
def anton(s):
    s = max(8, int(s))
    if s not in _fc: _fc[s] = ImageFont.truetype(FA, s)
    return _fc[s]
try:
    FH = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 30)
except OSError:
    FH = anton(30)

clamp = lambda x: max(0.0, min(1.0, x))
eo = lambda x: 1 - (1 - clamp(x)) ** 3
def eback(x):
    x = clamp(x); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- fondo: rayos violetas que giran despacio ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = W / 2, CY - 40
ang = np.arctan2(yy - cy, xx - cx); rad = np.hypot(xx - cx, yy - cy)
def fondo(t):
    rays = (np.sin(ang * 14 + t * 0.9) > 0.15).astype(np.float32)
    rays = rays * np.clip(rad / 900, 0.25, 1.0)
    base = np.stack([np.full_like(rad, 30), np.full_like(rad, 14), np.full_like(rad, 78)], -1)
    ray = np.stack([90 * rays, 40 * rays, 200 * rays], -1)
    glow = np.exp(-(rad / 520) ** 2)[..., None] * np.array([70, 40, 150])
    vig = np.clip(1.15 - (rad / 1500) ** 2, 0.45, 1)[..., None]
    img = (base + ray * 0.55 + glow) * vig
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

# ---------- escudo y tinto ----------
esc = Image.open(os.path.join(AS, "escudo.png")).convert("RGBA")
esc = esc.resize((250, int(250 * esc.height / esc.width)), Image.LANCZOS)

def taza(t):
    im = Image.new("RGBA", (330, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # asa
    d.ellipse([215, 120, 315, 240], outline=(238, 240, 248), width=22)
    # cuerpo de peltre
    d.rounded_rectangle([40, 90, 250, 290], 26, fill=(240, 242, 250))
    d.rectangle([40, 255, 250, 290], fill=(214, 218, 232))
    d.ellipse([40, 70, 250, 115], fill=(20, 22, 40))      # borde oscuro
    d.ellipse([50, 76, 240, 109], fill=(74, 40, 22))      # tinto
    for x, y in ((95, 170), (190, 205), (130, 240)):     # golpecitos del peltre
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(40, 44, 70))
    # vapor
    for k in range(3):
        pts = []
        for j in range(14):
            yv = 60 - j * 4.2
            xv = 100 + k * 45 + 10 * math.sin(j * 0.55 + t * 5 + k)
            pts.append((xv, yv + 0))
        d.line(pts, fill=(255, 255, 255, 120), width=6, joint="curve")
    return im

def balon(r, rot):
    s = int(r * 2 + 8); im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s / 2
    d.ellipse([c - r, c - r, c + r, c + r], fill=(250, 250, 252), outline=(30, 30, 40), width=max(3, int(r * 0.06)))
    def penta(px, py, rr, a0):
        return [(px + rr * math.cos(a0 + i * 2 * math.pi / 5), py + rr * math.sin(a0 + i * 2 * math.pi / 5)) for i in range(5)]
    d.polygon(penta(c, c, r * 0.32, rot), fill=(25, 25, 35))
    for i in range(5):
        a = rot + math.pi / 5 + i * 2 * math.pi / 5
        px, py = c + r * 0.78 * math.cos(a), c + r * 0.78 * math.sin(a)
        d.polygon(penta(px, py, r * 0.22, a + math.pi), fill=(25, 25, 35))
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([c - r, c - r, c + r, c + r], fill=255)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    return out

def texto(lay, txt, y, size, fill, glow=None, scale=1.0, alpha=1.0):
    if alpha <= 0: return
    f = anton(size * scale); d = ImageDraw.Draw(lay)
    tw = d.textlength(txt, font=f); x = (W - tw) / 2; yy = y - (size * scale - size) / 2
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).text((x, yy), txt, font=f, fill=glow + (int(220 * alpha),))
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
    d.text((x + 6, yy + 8), txt, font=f, fill=(0, 0, 30, int(150 * alpha)))
    d.text((x, yy), txt, font=f, fill=fill + (int(255 * alpha),))

def partir(t):
    w = t.split()
    if anton(150).getlength(t) < W - 140 or len(w) < 2: return [t]
    best = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return [" ".join(w[:best]), " ".join(w[best:])]

LT = partir(TIT.upper())
TSZ = min(150, int(150 * (W - 140) / max(anton(150).getlength(l) for l in LT)))
T_DROP, T_HIT = 0.40, 0.88
rng = np.random.default_rng(7)
CHISP = [(rng.uniform(0, 2 * math.pi), rng.uniform(250, 700), rng.uniform(5, 11), [CYAN, VIOL, WHITE][i % 3]) for i in range(46)]

def cuadro(f):
    t = f / FPS
    img = fondo(t); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # título: ya está desde el cuadro 0, con un pequeño rebote
    sc = 1.10 - 0.10 * eo(t / 0.3)
    for i, l in enumerate(LT):
        y0 = 250 + i * (TSZ + 18)
        texto(lay, l, y0, TSZ, WHITE if i == 0 and len(LT) > 1 else CYAN, glow=CYAN if i == len(LT) - 1 else None, scale=sc)
    # escudo y tinto entran desde los lados (ya visibles en el cuadro 0)
    p = eo(t / 0.4); sh = 0
    if t >= T_HIT: sh = int(18 * math.exp(-(t - T_HIT) * 9) * math.sin((t - T_HIT) * 60))
    ex = int(-60 + (230 - (-60)) * p); tx = int(W - 20 - (W - 20 - 735) * p)
    lay.alpha_composite(esc, (ex - esc.width // 2 + 125 + sh, CY - esc.height // 2))
    tz = taza(t); lay.alpha_composite(tz, (tx - 40 - sh, CY - 190))
    # anillo en el piso
    d.ellipse([W / 2 - 230, CY + 150, W / 2 + 230, CY + 200], outline=CYAN + (110,), width=4)
    # balón: cae, golpea y queda flotando
    if t >= T_DROP:
        if t < T_HIT:
            q = (t - T_DROP) / (T_HIT - T_DROP); by = -150 + (CY - 20 + 150) * q * q
        else:
            u = t - T_HIT; by = CY - 20 - 230 * abs(math.sin(u * 3.2)) * math.exp(-u * 1.7) - 60 * eo(u / 0.8)
        b = balon(95, t * 6)
        lay.alpha_composite(b, (int(W / 2 - b.width / 2), int(by - b.height / 2)))
    # chispas y onda en el golpe
    if t >= T_HIT:
        u = t - T_HIT
        if u < 0.7:
            rr = 120 + 900 * eo(u / 0.7); a = int(200 * (1 - u / 0.7))
            d.ellipse([W / 2 - rr, CY - rr * 0.35, W / 2 + rr, CY + rr * 0.35], outline=CYAN + (a,), width=8)
        if u < 1.1:
            for a0, sp, sz, col in CHISP:
                x = W / 2 + math.cos(a0) * sp * u; y = CY + math.sin(a0) * sp * u + 400 * u * u
                al = int(255 * (1 - u / 1.1)); d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=col + (al,))
    # nombre de la serie y etiqueta
    if len(SERIE) > 0:
        p1 = eback((t - T_HIT - 0.15) / 0.35)
        if p1 > 0: texto(lay, SERIE[0], 1265, 150, WHITE, scale=min(p1, 1.06), alpha=clamp(p1 * 1.5))
    if len(SERIE) > 1:
        p2 = eback((t - T_HIT - 0.33) / 0.35)
        if p2 > 0: texto(lay, SERIE[1], 1445, 118, CYAN, glow=CYAN, scale=min(p2, 1.06), alpha=clamp(p2 * 1.5))
    p3 = eo((t - T_HIT - 0.6) / 0.3)
    if SUB and p3 > 0:
        f3 = anton(52); tw = d.textlength(SUB, font=f3)
        if tw > W - 160: f3 = anton(52 * (W - 160) / tw); tw = d.textlength(SUB, font=f3)
        d.rounded_rectangle([(W - tw) / 2 - 30, 1605, (W + tw) / 2 + 30, 1685], 40, fill=VIOL + (int(255 * p3),))
        d.text(((W - tw) / 2, 1611), SUB, font=f3, fill=(255, 255, 255, int(255 * p3)))
    tw = d.textlength(HANDLE, font=FH); d.text((W - 60 - tw, H - 130), HANDLE, font=FH, fill=(255, 255, 255, 170))
    img.alpha_composite(lay)
    if 0 <= t - T_HIT < 0.12:  # destello corto en el golpe (no es fundido desde negro)
        img = Image.blend(img, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.5 * (1 - (t - T_HIT) / 0.12))
    return img.convert("RGB")

def sonido(path):
    SR = 44100; n = int(NF / FPS * SR); t = np.arange(n) / SR; r = np.random.default_rng(1)
    a = np.zeros(n)
    # subida antes del golpe
    m = t < T_HIT; a[m] += 0.25 * r.standard_normal(m.sum()) * (t[m] / T_HIT) ** 2 * np.sin(2 * np.pi * (200 + 1400 * t[m]) * t[m]) ** 2
    # golpe grave
    u = np.clip(t - T_HIT, 0, None); k = t >= T_HIT
    a[k] += 0.9 * np.sin(2 * np.pi * (45 + 80 * np.exp(-u[k] * 18)) * u[k]) * np.exp(-u[k] * 5)
    a[k] += 0.35 * r.standard_normal(k.sum()) * np.exp(-u[k] * 14)
    # acorde de sintetizador (La menor) después del golpe
    for fq in (220, 261.6, 329.6, 440):
        a[k] += 0.08 * np.sign(np.sin(2 * np.pi * fq * u[k])) * np.exp(-u[k] * 1.4) * np.clip(u[k] / 0.02, 0, 1)
    a /= np.max(np.abs(a)) / 0.9
    import wave
    st = np.stack([a, a], 1); st = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

tmp = tempfile.mkdtemp()
for f in range(NF):
    cuadro(f).save(os.path.join(tmp, f"{f:03d}.png"))
sonido(os.path.join(tmp, "a.wav"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "%03d.png"), "-i", os.path.join(tmp, "a.wav"),
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
shutil.rmtree(tmp)
print("intro lista:", OUT)
