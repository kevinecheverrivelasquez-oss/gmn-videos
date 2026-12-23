
# =====================================================================
# Parte que cambia con cada episodio: lee episodio.json y arma tomas,
# gestos, jugador y confeti. Todo lo de arriba (estadio, Luna, Tinto,
# jugador, balón) es la plantilla fija.
# =====================================================================
EP = json.load(open(WD + '/episodio.json'))
LINES = EP['lineas']
def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
J = EP.get('jugador', {})
def setcol(m_, h):
    m_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*hexc(h), 1)
setcol(JER, J.get('camiseta', '#FBE10F')); setcol(NAV, J.get('detalle', '#0A2A8C'))
setcol(RED, J.get('medias', '#D21E2D')); setcol(SK, J.get('piel', '#A0785A')); setcol(HA, J.get('pelo', '#1A1410'))
num.data.body = str(J.get('numero', '10'))
# ---- rasgos del jugador: peinado, barba y contextura ----
PEI = J.get('peinado', 'corto' if J.get('pelo_corto') else 'rizos')
curls = [o_ for o_ in D.objects if o_.name.startswith('curl')]
if PEI in ('corto', 'rapado', 'mono'):
    for o_ in curls:
        if PEI != 'mono' or o_.location.z < 0.36: o_.hide_render = True; o_.hide_viewport = True
    if PEI == 'rapado':
        pk = hexc(J.get('piel', '#A0785A')); HM = mat('hairShave', tuple(c * 0.28 for c in pk), 0.95); th = 0.022
    else:
        HM = HA; th = 0.06
    box('hairCap', (0.36, 0.33, th), (0, 0.006, 0.36 + th / 2 - 0.012), HM, headL, bevel=0.01)
    box('hairBack', (0.36, 0.03, 0.22), (0, 0.158, 0.26), HM, headL)
    for s_ in (-1, 1):
        box('hairSide', (0.025, 0.24, 0.12 if PEI != 'rapado' else 0.1), (s_ * 0.173, 0.03, 0.29), HM, headL)
    if PEI == 'mono':
        ico('hairBun', 0.085, (0, 0.13, 0.47), HA, headL, sub=1)
        for k_ in range(6):
            a_ = k_ * 1.05
            box('bunCurl', (0.07, 0.07, 0.07), (0.07 * math.cos(a_), 0.13 + 0.06 * math.sin(a_), 0.47 + 0.03 * math.sin(2 * a_)), HA, headL, rot=(a_, a_ * 0.7, 0.3))
BAR = J.get('barba', '')
if BAR:
    big = BAR == 'poblada'
    box('beardChin', (0.24 if big else 0.18, 0.05 if big else 0.035, 0.1 if big else 0.06), (0, -0.16, 0.0 if big else 0.02), HA, headL, bevel=0.008)
    for s_ in (-1, 1):
        box('beardJaw', (0.03, 0.2, 0.15 if big else 0.13), (s_ * 0.172, -0.045, 0.075 if big else 0.08), HA, headL)
        box('beardCheek', (0.05, 0.03, 0.08 if big else 0.05), (s_ * 0.13, -0.158, 0.06 if big else 0.07), HA, headL)
    box('mustache', (0.13, 0.025, 0.022), (0, -0.163, 0.1), HA, headL)
CX = float(J.get('contextura', 1.0))
if CX != 1.0: lucho.scale = (CX, CX, 1 + (CX - 1) * 0.5)

def kf(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)
def pose(o, frames_vals, path='rotation_euler', flipy=False):
    if flipy: frames_vals = [(f, (v[0], -v[1], v[2])) for f, v in frames_vals]
    for f, v in sorted(frames_vals, key=lambda x: x[0]):
        setattr(o, path, v); o.keyframe_insert(path, frame=int(f))
def constant(o):
    for fc in fcurves(o):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# --- lip sync, idle, steam ---
M = T['mouth']
lid_objs = [D.objects[e['lid']] for e in D.objects if e.name.startswith('leye')]
for f in range(1, N + 1):
    ml = M['L'][f - 1]; mt_ = M['T'][f - 1]
    mouthL.scale = (1, 1, 0.05 + 0.95 * ml); mouthL.keyframe_insert('scale', frame=f)
    mouthT.scale = (1, 1, 0.25 + 1.6 * mt_); mouthT.keyframe_insert('scale', frame=f)
    if f % 3 == 1:
        t = f / FPS
        lhead.rotation_euler = (0.05 * math.sin(t * 2.1) + 0.12 * ml, 0, 0.06 * math.sin(t * 0.9)); lhead.keyframe_insert('rotation_euler', frame=f)
        lbody.location = (0, 0, 0.004 * math.sin(t * 2.4)); lbody.keyframe_insert('location', frame=f)
        tb.rotation_euler = (0, 0.025 * math.sin(t * 1.7) + 0.04 * mt_ * math.sin(t * 9), 0.05 * math.sin(t * 0.8)); tb.keyframe_insert('rotation_euler', frame=f)
        for i, s_ in enumerate(steams):
            ph = ((t * 0.55 + i / 3) % 1.0)
            s_.location = (-0.05 + i * 0.05 + 0.02 * math.sin(t * 3 + i), 0.0, 0.29 + ph * 0.22)
            k_ = math.sin(ph * math.pi); s_.scale = (k_, k_, k_)
            s_.keyframe_insert('location', frame=f); s_.keyframe_insert('scale', frame=f)
for o_ in lid_objs:
    for bf in range(25, N, 97):
        for (df, v) in [(0, 0.0), (2, 1.0), (4, 1.0), (6, 0.0)]:
            o_.scale = (1, 1, v); o_.keyframe_insert('scale', frame=bf + df)
for o_ in [o for o in D.objects if o.name.startswith('teye')]:
    for bf in range(60, N, 83):
        for (df, v) in [(0, 1.0), (2, 0.1), (4, 0.1), (6, 1.0)]:
            o_.scale = (1, 1, v); o_.keyframe_insert('scale', frame=bf + df)

STARTS = [F(s) for s in ST]
ENDS = [F(ST[i] + DU[i]) for i in range(len(ST))]
def emph(i): return '!' in LINES[i]['texto'] or LINES[i].get('gesto') in ('salto', 'grande')

# --- gestos de los narradores ---
wv_r = [(1, (0, 0.1, 0))]; wv_l = [(1, (0, -0.1, 0))]
ar_r = [(1, (0, 0, 0))]; ar_l = [(1, (0, 0, 0))]; jump = []; brows = []
for i, ln_ in enumerate(LINES):
    s, e = STARTS[i], ENDS[i]
    if ln_['quien'] == 'L':
        big = emph(i) or i % 2 == 1
        a = (-0.3, 2.1, 0) if big else (-0.8, 0.8, 0)
        wv_r += [(s + 2, (0, 0.1, 0)), (s + 12, a), (max(s + 14, e - 8), a), (e + 4, (0, 0.1, 0))]
        if big: wv_l += [(s + 2, (0, -0.1, 0)), (s + 12, (a[0], -a[1], 0)), (max(s + 14, e - 8), (a[0], -a[1], 0)), (e + 4, (0, -0.1, 0))]
    else:
        if ln_.get('cierre'):
            ar_r += [(s - 3, (0, 0, 0)), (s + 6, (0, -1.3, 0.3)), (s + 40, (0, -1.2, 0.3)), (s + 52, (0, 0, 0))]
            ar_l += [(s - 3, (0, 0, 0)), (s + 6, (0, 1.3, -0.3)), (s + 40, (0, 1.2, -0.3)), (s + 52, (0, 0, 0))]
        elif emph(i):
            ar_r += [(s - 2, (0, 0, 0)), (s + 5, (0, -2.4, 0)), (max(s + 8, e - 6), (0, -2.4, 0)), (e + 4, (0, 0, 0))]
            ar_l += [(s - 2, (0, 0, 0)), (s + 5, (0, 2.4, 0)), (max(s + 8, e - 6), (0, 2.4, 0)), (e + 4, (0, 0, 0))]
            jump.append(s)
        else:
            ar_r += [(s, (0, 0, 0)), (s + 8, (0, -0.9, 0)), (max(s + 10, e - 6), (0, -0.8, 0)), (e + 4, (0, 0, 0))]
        brows.append((s, e))
pose(wings[1], wv_r, flipy=True); pose(wings[-1], wv_l, flipy=True)
pose(arms[1], ar_r); pose(arms[-1], ar_l)
tl = tinto.location.copy(); tj = [(1, tuple(tl))]
for s in jump:
    tj += [(s - 2, tuple(tl)), (s + 5, (tl.x, tl.y, tl.z + 0.28)), (s + 11, tuple(tl)), (s + 17, (tl.x, tl.y, tl.z + 0.16)), (s + 22, tuple(tl))]
pose(tinto, tj, 'location')
for b in tbrows:
    p0 = tuple(b.location); up = (p0[0], p0[1], p0[2] + 0.022); fr = [(1, p0)]
    for s, e in brows: fr += [(s, p0), (s + 4, up), (max(s + 6, e - 4), up), (e + 2, p0)]
    pose(b, fr, 'location')

# --- tomas ---
# cada línea elige su toma: narrador que habla, pantalla gigante, o plano abierto
SHOTS = []
prev = None; npant = 0; en_cierre = False
for i, ln_ in enumerate(LINES):
    if en_cierre: continue          # el cierre es una sola toma hasta el final
    if ln_.get('cierre'):
        SHOTS.append((STARTS[i] - 4, 'cierre', i)); en_cierre = True; continue
    f0 = 1 if i == 0 else STARTS[i] - 4
    if ln_.get('pantalla'):
        kind = 'pant' if npant % 2 == 0 else 'pant2'; npant += 1
    elif ln_.get('toma') == 'ancha':
        kind = 'wide'
    else:
        kind = 'L' if ln_['quien'] == 'L' else 'T'
        if prev in (kind, kind + '2'): kind = 'wide' if prev == kind else kind
        if prev == kind: kind = kind + '2'
    if i == len(LINES) - 1 and not ln_.get('pantalla'): kind = 'final' + ln_['quien']
    SHOTS.append((f0, kind, i)); prev = kind
SHOTS = [(f0, k, i, SHOTS[j + 1][0] if j + 1 < len(SHOTS) else N) for j, (f0, k, i) in enumerate(SHOTS)]

# ---------------- cámaras con dinamismo ----------------
# Cada toma se parte en subtomas cortas (cada ~1,6 s) que cambian de ángulo,
# con zoom de golpe al cortar, movimientos grandes (empuje, órbita, grúa)
# y más sacudón en las frases con "!". En el episodio:
#   "dinamismo": 0 a 1.5 (1 por defecto; 0 = tomas largas y quietas de antes)
#   "corte": cuadros por subtoma (48 por defecto)
DIN = float(EP.get('dinamismo', 1.0)); SEG = int(EP.get('corte', 48))
# ---- transiciones (23 dic 2026, Kevin: "tienen muchos zoom en las transiciones") ----
# Ya no todas entran con zoom de golpe. Se mezclan:
#   corte   = corte seco, cuadrado al golpe de la música (124 BPM), sin zoom
#   barrido = la cámara llega girando rápido desde un lado (whip pan) con desenfoque y un whoosh
#   zoom    = zoom de golpe con sacudón, SOLO en momentos fuertes (frases con "!", el número o la jugada
#             que se revela en la pantalla gigante, goles con confeti)
# En el episodio: "transiciones": "mezcla" (por defecto) o "zoom" (todas con zoom, como antes del 23 dic).
TRMODO = EP.get('transiciones', 'mezcla')
PATRON = ['corte', 'barrido', 'corte', 'corte', 'barrido', 'corte']
TRN = [0]; TRANS = []          # TRANS se guarda en transiciones.json para post.sh y mezcla.py
BEATF = 60 / 124 * FPS
def elige(f0, f1, fuerte):
    if f0 <= 1: return 'nada'
    if TRMODO == 'zoom': return 'zoom'
    if fuerte: return 'zoom'
    if DIN < 0.5: return 'corte'
    t = PATRON[TRN[0] % len(PATRON)]; TRN[0] += 1
    if t == 'barrido' and f1 - f0 < 24: t = 'corte'
    return t
def _lerp(a, b, x): return tuple(a[k] + (b[k] - a[k]) * x for k in range(3))
def cam(name, f0, f1, p0, p1, t0, t1, lens, fstop, focus, shake=0.004, punch=0.0, lens1=None, trans='zoom'):
    cd = D.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.aperture_blades = 7
    co = D.objects.new(name, cd); link(co)
    fo = empty(name + '_f', focus); cd.dof.focus_object = fo
    keys = [(f0, p0, t0), (f1, p1, t1)]
    if trans == 'barrido' and f1 - f0 >= 12:   # whip pan: llega girando desde un lado en 6 cuadros
        fm = f0 + 6; x = (fm - f0) / (f1 - f0)
        pm = _lerp(p0, p1, x); tm = _lerp(t0, t1, x)
        vx, vy = tm[0] - pm[0], tm[1] - pm[1]; nv = math.hypot(vx, vy) or 1.0
        sg = 1 if (len(TRANS) % 2 == 0) else -1; off = 0.85 * nv * sg
        ts = (t0[0] - vy / nv * off, t0[1] + vx / nv * off, t0[2])
        keys = [(f0, p0, ts), (fm, pm, tm), (f1, p1, t1)]
    prev = None
    for fr, p, t in keys:
        co.location = p; look_at(co, t)
        if prev is not None: co.rotation_euler = co.rotation_euler.to_matrix().to_euler('XYZ', prev)
        prev = co.rotation_euler.copy()
        co.keyframe_insert('location', frame=fr); co.keyframe_insert('rotation_euler', frame=fr)
    for fc in fcurves(co):
        for k in fc.keyframe_points: k.interpolation = 'SINE'; k.easing = 'EASE_IN_OUT' if DIN < 0.5 else 'EASE_OUT'
        md = fc.modifiers.new('NOISE'); md.strength = shake if fc.data_path == 'rotation_euler' else shake * 3; md.scale = 35 if shake < 0.008 else 18; md.phase = R.uniform(0, 100)
    if trans == 'zoom' and (punch > 0 or lens1):      # zoom de golpe al entrar y zoom lento después
        l1 = lens1 or lens * (1 + 0.12 * DIN)
        for fr, v in [(f0, lens * (1 - punch)), (f0 + 6, lens), (max(f0 + 7, f1), l1)]:
            cd.lens = v; cd.keyframe_insert('lens', frame=fr)
        cd.lens = lens
    if trans != 'nada': TRANS.append({'f': int(f0), 'tipo': trans})
    m = sc.timeline_markers.new(name, frame=f0); m.camera = co

# ángulos de cada narrador: (desde, hasta, mira desde, mira hasta, lente, fstop)
LUNA = [((-0.3, -42.6, 2.25), (-0.55, -40.9, 2.05), (-0.8, -36.5, 1.95), (-0.8, -36.5, 2.0), 40, 1.0),
        ((-0.6, -41.0, 2.05), (-0.75, -40.7, 2.0), (-0.8, -36.5, 2.05), (-0.8, -36.5, 2.05), 72, 1.2),
        ((-3.0, -41.2, 1.7), (-1.9, -40.5, 2.1), (-0.8, -36.5, 1.9), (-0.75, -36.5, 1.95), 46, 1.0),
        ((-0.4, -40.4, 1.35), (-0.9, -40.2, 1.55), (-0.8, -36.5, 2.15), (-0.8, -36.5, 2.1), 34, 1.0)]
TINTO = [((1.6, -42.4, 2.0), (1.2, -40.8, 1.85), (0.95, -36.5, 1.75), (0.95, -36.5, 1.8), 40, 1.0),
         ((1.0, -41.0, 1.85), (0.9, -40.7, 1.85), (0.95, -36.5, 1.85), (0.95, -36.5, 1.85), 72, 1.2),
         ((3.0, -40.0, 1.75), (2.2, -39.8, 2.0), (0.95, -36.5, 1.8), (0.9, -36.5, 1.85), 44, 1.0),
         ((1.2, -40.4, 1.3), (0.7, -40.2, 1.5), (0.95, -36.5, 2.0), (0.95, -36.5, 1.95), 34, 1.0)]
ANCHA = [((-1.6, -42.6, 2.2), (1.3, -42.5, 2.0), (0.1, -36.5, 1.7), (0.0, -36.5, 1.75), 28, 2.2),
         ((1.8, -43.0, 3.2), (-0.6, -42.0, 2.3), (0.0, -36.5, 1.6), (0.0, -36.5, 1.8), 26, 2.2)]
def pant_ang(px, py, v):   # ángulos de la pantalla gigante alrededor del jugador
    return [((px - 3.6, py + 0.8, 0.5), (px - 4.4, py + 0.6, 1.3), (67, 0, 11.5), (67, 0, 13.0), 20, 11),   # bajo, de frente
            ((px - 3.2, py - 3.0, 0.8), (px - 3.6, py + 2.4, 1.0), (54, 0, 6.5), (54, 0, 7.0), 20, 11),     # barrido lateral
            ((px - 1.2, py + 1.6, 1.4), (px + 6.0, py + 1.0, 4.5), (67, 0, 12), (67, 0, 12.5), 22, 11),     # empuje a la pantalla
            ((px - 2.8, py - 1.7, 0.3), (px - 3.2, py - 1.4, 0.45), (56, 0, 8.5), (57, 0, 9.5), 17, 11)][v]  # desde el piso
def cortes(f0, f1, fijos=()):
    """Divide [f0, f1) en subtomas de ~SEG cuadros, respetando cortes fijos."""
    if DIN < 0.5: return [f0, f1]
    seg = max(24, int(SEG / max(DIN, 0.5)))
    cs = sorted(set([f0, f1] + [c for c in fijos if f0 + 20 <= c <= f1 - 20]))
    out = [cs[0]]
    for a_, b_ in zip(cs, cs[1:]):
        n_ = max(1, round((b_ - a_) / seg))
        for k in range(1, n_ + 1):
            c_ = a_ + round((b_ - a_) * k / n_)
            if k < n_:   # cortes internos: al golpe de la música más cercano
                bt = 1 + round(round((c_ - 1) / BEATF) * BEATF)
                if abs(bt - c_) <= 7 and bt - out[-1] >= 20 and b_ - bt >= 20: c_ = bt
            out.append(c_)
    return out
NC = [0]
def sub(f0, f1, ang, shake, punch, focus, fuerte=False):
    p0, p1, t0, t1, lens, fs = ang; NC[0] += 1
    tr = elige(f0, f1, fuerte)
    if tr != 'zoom': shake = shake * (0.7 if tr == 'corte' else 1.0)
    cam('c%d' % NC[0], f0, f1, p0, p1, t0, t1, lens, fs, focus, shake, punch * DIN, trans=tr)

# jugador: escondido salvo en tomas de pantalla
PL_HIDE = (0, 0, -60)
plk = [(1, PL_HIDE, 0.0)]
arm_r = [(1, (0, 0.12, 0))]; arm_l = [(1, (0, -0.12, 0))]; hop = [(1, (0, 0, 0))]
conf_at = []
FOC_L = (-0.8, -36.9, 2.0); FOC_T = (0.95, -37.0, 1.8); FOC_W = (0.0, -37.0, 1.75)
for j, (f0, kind, i, f1) in enumerate(SHOTS):
    sk = (0.011 if emph(i) else 0.005) * max(DIN, 0.4)
    if kind in ('L', 'L2', 'T', 'T2', 'wide'):
        quien = 'W' if kind == 'wide' else kind[0]
        pool = {'L': LUNA, 'T': TINTO, 'W': ANCHA}[quien]
        foc = {'L': FOC_L, 'T': FOC_T, 'W': FOC_W}[quien]
        if quien != 'W' and DIN >= 0.5:   # un plano abierto de reacción en las líneas largas
            pool = pool + [ANCHA[i % 2]]
        cs = cortes(f0, f1); st0 = (i * 3 + (1 if kind.endswith('2') else 0)) % len(pool)
        for k, (a_, b_) in enumerate(zip(cs, cs[1:])):
            ang = pool[(st0 + k) % len(pool)]
            sub(a_, b_, ang, sk, 0.32 if (k == 0 and emph(i)) else 0.18, FOC_W if ang in ANCHA else foc, fuerte=(k == 0 and emph(i)))
    elif kind == 'cierre' or kind.startswith('final'):   # cierre: cortes y al final la cámara se aleja
        quien = kind[-1] if kind.startswith('final') else None
        fin = max(f0 + 30, f1 - 100)
        cs = cortes(f0, fin)
        pool = {'L': LUNA, 'T': TINTO}.get(quien, [ANCHA[0], LUNA[0], TINTO[0], ANCHA[1]])
        for k, (a_, b_) in enumerate(zip(cs, cs[1:])):
            ang = pool[k % len(pool)]
            sub(a_, b_, ang, 0.006, 0.2, FOC_L if ang in LUNA else FOC_T if ang in TINTO else FOC_W)
        NC[0] += 1
        cam('c%d' % NC[0], fin, f1, (0.1, -41.6, 2.05), (0.0, -44.2, 4.4), (0.05, -36.5, 1.8), (0, -30, 2.6), 30, 2.0, FOC_W, 0.004, trans='corte')
    else:   # pantalla gigante: el jugador en el piso del estadio
        px, py, rz = (45.0, 0.0, -math.pi / 2 - 0.1) if kind == 'pant' else (48.0, -2.4, -math.pi / 2 + 0.15)
        plk += [(f0, (px, py, 0.0), rz), (f1 - 1, (px, py, 0.0), rz), (f1, PL_HIDE, 0.0)]
        s = STARTS[i]; rv = s + 50
        cs = cortes(f0, f1, (s + 22, rv - 6))
        orden = [0, 3, 2, 1] if kind == 'pant' else [1, 3, 2, 0]
        for k, (a_, b_) in enumerate(zip(cs, cs[1:])):
            v = 2 if (a_ == rv - 6 and DIN >= 0.5) else orden[k % 4]
            if DIN < 0.5: v = 0 if kind == 'pant' else 1
            fuerte = a_ == rv - 6
            sub(a_, b_, pant_ang(px, py, v), (0.012 if fuerte else 0.005) * max(DIN, 0.4), 0.35 if fuerte else 0.18, (px, py, 1.4), fuerte=fuerte)
    if kind.startswith('pant'):
        s = STARTS[i]; rv = s + 50
        arm_r += [(f0, (0, 0.15, 0)), (rv - 4, (0, 0.15, 0)), (rv + 4, (0, 2.8, 0)), (f1 - 1, (0, 2.7, 0)), (f1, (0, 0.12, 0))]
        arm_l += [(f0, (0, -0.15, 0)), (rv - 4, (0, -0.15, 0)), (rv + 4, (0, -2.8, 0)), (f1 - 1, (0, -2.7, 0)), (f1, (0, -0.12, 0))]
        hop += [(rv, (0, 0, 0)), (rv + 6, (0, 0, 0.22)), (rv + 12, (0, 0, 0)), (rv + 18, (0, 0, 0.16)), (rv + 24, (0, 0, 0))]
        if LINES[i].get('confeti'): conf_at.append((rv - 8, kind))
    # cambio de camiseta desde esta línea
    if LINES[i].get('camiseta'):
        jc = JER.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        jc.keyframe_insert('default_value', frame=f0 - 1)
        jc.default_value = (*hexc(LINES[i]['camiseta']), 1); jc.keyframe_insert('default_value', frame=f0)
        if LINES[i].get('pantaloneta'):
            nv = NAV.node_tree.nodes['Principled BSDF'].inputs['Base Color']
            nv.keyframe_insert('default_value', frame=f0 - 1)
            nv.default_value = (*hexc(LINES[i]['pantaloneta']), 1); nv.keyframe_insert('default_value', frame=f0)
        if LINES[i].get('medias'):
            md_ = RED.node_tree.nodes['Principled BSDF'].inputs['Base Color']
            md_.keyframe_insert('default_value', frame=f0 - 1)
            md_.default_value = (*hexc(LINES[i]['medias']), 1); md_.keyframe_insert('default_value', frame=f0)
        if LINES[i].get('sin_numero'):
            num.hide_render = False; num.keyframe_insert('hide_render', frame=f0 - 1); num.hide_render = True; num.keyframe_insert('hide_render', frame=f0)
for m_ in (JER, NAV, RED):
    if m_.node_tree.animation_data: constant(m_.node_tree)
for f, loc, rz in plk:
    lucho.location = loc; lucho.rotation_euler = (0, 0, rz); lucho.keyframe_insert('location', frame=f); lucho.keyframe_insert('rotation_euler', frame=f)
constant(lucho)
pose(armsL[1], arm_r, flipy=True); pose(armsL[-1], arm_l, flipy=True); pose(lb, hop, 'location')
ball.location = (100, 100, -5)

# confeti
CC = [mat('cf%d' % i, c, 0.4, emit=c, es=0.6) for i, c in enumerate([(0.98, 0.78, 0.02), (0.02, 0.1, 0.6), (0.8, 0.02, 0.06), (0.21, 0.88, 1.0), (0.55, 0.24, 1.0), (1, 1, 1)])]
for (c0, kind) in conf_at:
    for i in range(220):
        cx, cy = 45 + R.uniform(-3, 6), R.uniform(-5, 5)
        p_ = plane('conf', 0.07, 0.11, (cx, cy, 30), (0, 0, 0), R.choice(CC))
        p_.hide_render = True; p_.keyframe_insert('hide_render', frame=c0)
        p_.hide_render = False; p_.keyframe_insert('hide_render', frame=c0 + 1)
        z0 = R.uniform(5, 9); dur = R.uniform(70, 110)
        for j, fr in enumerate([c0 + 1, c0 + 1 + dur * 0.5, c0 + 1 + dur]):
            t = j / 2
            p_.location = (cx + 0.6 * math.sin(i + t * 5), cy + 0.4 * math.cos(i * 1.3 + t * 4), max(0.02, z0 * (1 - t)))
            p_.rotation_euler = (R.uniform(0, 6) + t * 9, R.uniform(0, 6) + t * 7, R.uniform(0, 6))
            p_.keyframe_insert('location', frame=int(fr)); p_.keyframe_insert('rotation_euler', frame=int(fr))
        for fc in fcurves(p_):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

json.dump({'fps': FPS, 'trans': TRANS}, open(WD + '/transiciones.json', 'w'))
print('TRANSICIONES', {t: sum(1 for x in TRANS if x['tipo'] == t) for t in ('corte', 'barrido', 'zoom')})

# ---------------- render ----------------
sc.frame_start = 1; sc.frame_end = N; sc.render.fps = FPS
r = sc.render
r.engine = 'CYCLES'; r.resolution_x = 1080; r.resolution_y = 1920
r.resolution_percentage = int(ARGS[0]) if ARGS else 55
cy = sc.cycles; cy.samples = int(ARGS[1]) if len(ARGS) > 1 else 10; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04
cy.use_denoising = True; cy.denoising_prefilter = 'FAST'
cy.use_light_tree = False; cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 8
cy.sample_clamp_indirect = 3.0; cy.blur_glossy = 1.0
r.use_persistent_data = True
for m_ in D.materials:
    try: m_.cycles.emission_sampling = 'NONE'
    except Exception: pass
r.use_motion_blur = True; r.motion_blur_shutter = 0.45
try:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
except Exception:
    pass
sc.view_settings.exposure = -0.4
r.image_settings.file_format = 'PNG'
r.filepath = WD + '/frames/'
bpy.ops.wm.save_as_mainfile(filepath=WD + '/scene.blend')
print('BUILT', N, 'tomas', len(SHOTS), 'subtomas', NC[0])
