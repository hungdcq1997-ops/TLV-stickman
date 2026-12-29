"""Bộ vẽ người que TLV. Mỗi tập là một file trong tap/ khai báo SCENES và CAPS.

  stickman.py tap/<tập>.py --sheet xem.png [giây ...]     xem thử vài khung
  stickman.py tap/<tập>.py <tiếng.wav|m4a|mp4> <ra.mp4>   xuất video"""
import math, random, runpy, subprocess, sys
from multiprocessing import Pool
from pathlib import Path
import skia

W, H, FPS = 1080, 1920, 30
NAVY, IVORY, SLATE, CORAL, GOLD = "#052037", "#F7F5F0", "#2D4555", "#FF6D29", "#D4AF37"
G = 1290  # mặt đất
LIGHT, DARK, SPLIT = 0, 1, 2  # nền kem, nền tối, chia đôi hai cõi
sin, cos, pi = math.sin, math.cos, math.pi


def col(h, a=1.0):
    return skia.Color(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), int(255 * a))

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease(u, a, b):  # 0→1 mềm trong khoảng a..b
    x = clamp((u - a) / (b - a)); return x * x * (3 - 2 * x)
def mix(a, b, k): return a + (b - a) * k
def mix2(p, q, k): return (mix(p[0], q[0], k), mix(p[1], q[1], k))


class Pen:
    def __init__(s, cv, frame, dark):
        s.cv, s.n, s.boil = cv, 0, frame // 4  # nét rung 7,5 lần/giây như vẽ tay
        s.fg, s.bg = (IVORY, NAVY) if dark else (NAVY, IVORY)

    def line(s, pts, w=9, c=None, closed=False, fill=None, dash=False, a=1.0, amp=2.0, sharp=False):
        s.n += 1
        r = random.Random(s.boil * 7919 + s.n)
        src = pts + [pts[0]] if closed else pts
        out = []
        for p, q in zip(src, src[1:]):
            k = max(1, int(math.dist(p, q) // 45))
            out += [mix2(p, q, i / k) for i in range(k)]
        if not closed: out.append(src[-1])
        out = [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in out]
        path = skia.Path()
        if sharp: path.addPoly([skia.Point(*q) for q in out], closed)
        elif closed:
            m = mix2(out[-1], out[0], .5); path.moveTo(*m)
            for i, p in enumerate(out): path.quadTo(*p, *mix2(p, out[(i + 1) % len(out)], .5))
            path.close()
        else:
            path.moveTo(*out[0])
            for i in range(1, len(out) - 1): path.quadTo(*out[i], *mix2(out[i], out[i + 1], .5))
            path.lineTo(*out[-1])
        if fill: s.cv.drawPath(path, skia.Paint(Color=col(fill, a), AntiAlias=True))
        if w:
            p = skia.Paint(Color=col(c or s.fg, a), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                           StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
            if dash: p.setPathEffect(skia.DashPathEffect.Make([20, 17], 0))
            s.cv.drawPath(path, p)

    def oval(s, x, y, rx, ry=None, rot=0, a0=0, a1=2 * pi, **k):
        ry = ry or rx; full = a1 - a0 >= 2 * pi - .01; n = max(8, int(max(rx, ry) / 6))
        P = []
        for i in range(n if full else n + 1):
            t = a0 + (a1 - a0) * i / n; u, v = rx * cos(t), ry * sin(t)
            P.append((x + u * cos(rot) - v * sin(rot), y + u * sin(rot) + v * cos(rot)))
        s.line(P, closed=full, **k)

    def glow(s, x, y, r, c=GOLD, a=.5):
        sh = skia.GradientShader.MakeRadial((x, y), r, [col(c, a), col(c, 0)])
        s.cv.drawCircle(x, y, r, skia.Paint(Shader=sh, AntiAlias=True))


FONT = skia.Typeface.MakeFromFile(str(Path(__file__).parent / "assets/Roboto-XB.ttf"))  # Roboto wght 800, tách từ font variable của Google Fonts
def font(size):
    f = skia.Font(FONT, size); f.setEdging(skia.Font.Edging.kAntiAlias); return f

def text(cv, s, x, y, size, c, halo=None):
    f = font(size); x -= f.measureText(s) / 2
    if halo: cv.drawString(s, x, y, f, skia.Paint(Color=col(halo), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=16, StrokeJoin=skia.Paint.kRound_Join))
    cv.drawString(s, x, y, f, skia.Paint(Color=col(c), AntiAlias=True))


# ---------- nhân vật ----------
def ik(a, b, l1, l2, sign):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = clamp(math.hypot(dx, dy), 1, l1 + l2 - .5)
    base = math.atan2(dy, dx); k = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    j = (a[0] + l1 * cos(base + sign * k), a[1] + l1 * sin(base + sign * k))
    e = math.atan2(b[1] - j[1], b[0] - j[0])
    return j, (j[0] + l2 * cos(e), j[1] + l2 * sin(e))

DOWN = ((14, -150), (-14, -150))
PRAY = ((62, -52), (58, -58))

def man(p, x, y, s=1.0, d=1, kind="staff", hands=DOWN, feet=((24, 0), (-24, 0)), hip=192, lean=0.0, nod=0.0,
        kneel=False, mouth="flat", a=1.0):
    """x,y = điểm chân; d = hướng mặt; hands tính từ vai (trước, lên). Trả về vị trí 2 bàn tay."""
    T = lambda u, v: (x + d * s * u, y - s * v)
    c = {"spirit": SLATE if p.fg == NAVY else IVORY}.get(kind, p.fg)
    dash = kind == "spirit"; w = (13 if kind == "staff" else 10) * max(s, .75); k = dict(w=w, c=c, dash=dash, a=a)
    if kneel: hip = 78
    hx, hy = 0, hip
    sx, sy = hx + 165 * sin(lean), hy + 165 * cos(lean)
    if dash: p.glow(*T(sx * .6, 200), 330 * s, a=.42 * a)
    def leg(f):
        if kneel: P = [T(hx, hy), T(hx + 62, 4), T(hx - 34, 4)]
        else:
            j, e = ik((hx, -hy), (f[0], -f[1]), 98, 98, -1); P = [T(hx, hy), T(j[0], -j[1]), T(e[0], -e[1]), T(e[0] + 22, -e[1])]
        p.line(P, **k)
    def arm(h):
        j, e = ik((sx, -sy + 8), (sx + h[0], -sy - h[1]), 80, 80, 1)
        q = T(e[0], -e[1]); p.line([T(sx, sy - 8), T(j[0], -j[1]), q], **k); return q
    h2 = arm(hands[1])
    leg(feet[1]); leg(feet[0])
    p.line([T(hx, hy), T(sx, sy + 12)], **k)
    if kind != "spirit":
        t, b, low = {"staff": (27, 25, hip - 12), "family": (25, 50, hip * .42), "monk": (28, 72, 22), "plain": (0, 0, 0)}[kind]
        if kneel: low = 14
        if t:
            nx, ny = cos(lean), -sin(lean)
            bx = hx - (hip - low) * sin(lean) * .3
            if kneel: bx += 14
            p.line([T(sx - t * nx, sy - t * ny), T(sx + t * nx, sy + t * ny), T(bx + b, low), T(bx - b, low)], closed=True,
                   fill={"staff": NAVY if p.fg == NAVY else SLATE, "family": "#FFFFFF", "monk": GOLD}[kind], w=7 * max(s, .75), c=c, a=a)
            if kind == "monk": p.line([T(sx + t * nx, sy), T(bx - b * .6, mix(sy, low, .75))], w=5 * s, c=c, a=a)
    h1 = arm(hands[0])
    # đầu
    ang = lean + nod; cx, cy = sx + 62 * sin(ang), sy + 60 * cos(ang); R = 47
    X, Y = T(cx, cy)
    p.oval(X, Y, R * s, fill=p.bg if not dash else None, **k)
    F = lambda u, v: T(cx + u * cos(ang) + v * sin(ang), cy - u * sin(ang) + v * cos(ang))
    if kind == "staff": p.line([F(-44, 14), F(-30, 42), F(4, 50), F(38, 28), F(14, 26)], closed=True, fill=c, w=4, c=c, a=a)
    if kind == "family":
        p.line([F(-46, 8), F(44, 14), F(40, 30), F(-42, 25)], closed=True, fill="#FFFFFF", w=6 * s, c=c, a=a)
        p.line([F(-46, 16), F(-72, -14), F(-66, -58)], w=7 * s, c=c, a=a)
    for ex in (6, 28):
        q = F(ex, 0)
        if mouth in ("closed", "smile"): p.oval(*q, 7 * s, 4 * s, a0=pi if mouth == "smile" else 0, a1=2 * pi if mouth == "smile" else pi, w=4.5 * s, c=c, a=a, amp=.5)
        else: p.cv.drawCircle(*q, (7.5 if mouth == "o" else 5.5) * s, skia.Paint(Color=col(c, a), AntiAlias=True))
    if mouth == "o": p.oval(*F(17, -22), 8 * s, 10 * s, w=5 * s, c=c, a=a, amp=.7)
    else:
        m = {"sad": -6, "smile": 7}.get(mouth, 0)
        p.line([F(6, -20 + m), F(17, -20 - m), F(28, -20 + m)], w=5 * s, c=c, a=a, amp=.7)
    return h1, h2

def gait(ph, k=1.0):
    f = lambda q: (52 * k * cos(q), max(0, sin(q)) * 30 * k)
    return (f(ph), f(ph + pi))
def swing(ph): return ((45 * cos(ph + pi), -138), (45 * cos(ph), -138))

def spirit(p, x, y, t, **k):
    man(p, x, y - 46 + 9 * sin(t * 2.6), kind="spirit", **{**dict(feet=((16, 8), (-12, -4)), hip=184), **k})


# ---------- đạo cụ ----------
def pot(p, x, y, s=1.0, rot=0.0, crack=0.0):
    """Chiếc siêu: thân tròn, vòi, tay cầm ngang. (x,y) = tâm thân."""
    cv = p.cv; cv.save(); cv.translate(x, y); cv.rotate(math.degrees(rot)); cv.scale(s, s)
    w = 8 / max(s, .55) ** .55; c = p.fg
    p.line([(58, -22), (128, -72), (142, -52), (74, 10)], closed=True, fill=GOLD, w=w)
    p.line([(-60, -4), (-116, -48), (-104, -64), (-46, -36)], closed=True, fill=GOLD, w=w)
    p.oval(0, 0, 84, 70, fill=GOLD, w=w)
    p.line([(-44, -58), (-40, -80), (40, -80), (44, -58)], closed=True, fill=GOLD, w=w)
    p.oval(0, -82, 45, 12, fill=IVORY, w=w)
    p.oval(0, 0, 60, 46, a0=.5, a1=1.5, w=w * .6, c=IVORY)
    if crack:
        P = [(-30, -50), (-8, -22), (-26, 0), (6, 22), (-8, 60)]; n = 1 + crack * 4
        Q = P[:int(n) + 1]
        if int(n) < 4: Q.append(mix2(P[int(n)], P[int(n) + 1], n % 1))
        p.line(Q, w=w * .8, c=NAVY)
        if crack > .6: p.line([(-26, 0), (-58, 14), (-70, 6)], w=w * .7, c=NAVY); p.line([(-8, -22), (30, -30), (52, -10)], w=w * .7, c=NAVY)
    cv.restore()

def shards(p, x, y, u, n=13, s=1.0, seed=3):
    """Mảnh vỡ văng ra từ (x,y) sau u giây rồi nằm yên trên đất."""
    r = random.Random(seed)
    for i in range(n):
        vx, vy, size, r0, vr = r.uniform(-430, 430), r.uniform(-620, -180), r.uniform(18, 44), r.uniform(0, 6), r.uniform(-9, 9)
        dy = r.uniform(-14, 34); m = r.choice((3, 4, 4, 5)); q = [(r.uniform(.55, 1.25), (j + r.uniform(-.28, .28)) * 6.283 / m) for j in range(m)]; inner = r.random() < .25
        tl = -2 * vy / 2300; v = min(u, tl)
        X, Y, A = x + vx * v * s, y + (vy * v + 1150 * v * v + dy * v / tl) * s, r0 + vr * v
        P = [(X + size * s * k * cos(A + b), Y + size * s * .72 * k * sin(A + b)) for k, b in q]
        p.line(P, closed=True, fill=IVORY if inner else GOLD, w=6 * s ** .5, c=NAVY, amp=1, sharp=True)

def burst(p, x, y, u, r=150):
    if not 0 <= u < .45: return
    k = u / .45
    for i in range(11):
        an = pi + i * pi / 10; a, b = r * (.45 + k), r * (.9 + 1.5 * k)
        p.line([(x + a * cos(an), y + a * sin(an)), (x + b * cos(an), y + b * sin(an))], w=9 * (1 - k) + 1)

def waves(p, x, y, u, a0, a1, n=3, gap=.28, reach=420):
    for i in range(n):
        v = u - i * gap
        if 0 < v < 1.1: p.oval(x, y, 90 + reach * v, a0=a0, a1=a1, w=9, c=GOLD, a=1 - v / 1.1)

def coffin(p, x, y, s=1.0):
    """(x,y) = giữa đáy áo quan."""
    T = lambda u, v: (x + u * s, y - v * s)
    p.line([T(-300, 0), T(-316, 92), T(316, 92), T(300, 0)], closed=True, fill=SLATE, w=9)
    p.line([T(-324, 92), T(-280, 146), T(280, 146), T(324, 92)], closed=True, fill=SLATE, w=9)
    p.line([T(-318, 92), T(318, 92)], w=10, c=GOLD); p.line([T(-296, 14), T(296, 14)], w=6, c=GOLD)
    for u in (-190, 0, 190): p.line([T(u - 38, 66), T(u - 32, 42), T(u + 32, 42), T(u + 38, 66)], w=8, c=GOLD)

def carried(p, x, t, s=1.0, d=1, moving=True, y=G):
    ph = t * 6.2 if moving else pi / 2; bob = 5 * abs(sin(ph)) * moving
    top = y - 356 * s - bob
    def crew(off, up, a):
        for i, u in enumerate((-235, -80, 80, 235)):
            q = ph + i * .5
            man(p, x + (u + off) * s, y - up, s, d, "staff", hands=((38, 62), (-20, -140)), feet=gait(q, .8) if moving else ((24, 0), (-24, 0)), hip=181, a=a)
    p.cv.saveLayerAlpha(None, 105); crew(36, 22, 1); p.cv.restore()
    coffin(p, x, top, s); p.line([(x - 370 * s, top + 3), (x + 370 * s, top + 3)], w=15, c=GOLD); crew(0, 0, 1)

def wreath(p, x, y, s=1.0):
    p.line([(x - 60 * s, y), (x, y - 330 * s), (x + 60 * s, y)], w=8)
    n0 = p.n
    for i in (*range(11), *range(30)):
        a, q = i * 2.4, (112 - 3.6 * i) * s; X, Y = x + q * cos(a), y - 330 * s + q * sin(a) * 1.15
        first = p.n - n0 < 11
        if first:
            L = lambda k, b: (x + k * s * cos(a + b), y - 330 * s + k * s * sin(a + b) * 1.12)
            p.line([L(80, -.2), L(128, -.14), L(158, 0), L(128, .14), L(80, .2)], closed=True, fill=SLATE, w=4)
        else:
            p.oval(X, Y, 25 * s, fill="#FFFFFF" if i % 4 else GOLD, w=5); p.oval(X, Y, 8 * s, w=4)

def ground(p, y=G):
    p.line([(-60, y + 4), (W + 60, y + 4)], w=8)
def curtain(p, x0, x1, y0=430, y1=G - 6):
    p.line([(x0, y0), (x1, y0)], w=7, a=.35)
    n = int((x1 - x0) / 62)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; p.line([(x, y0), (x + 6, (y0 + y1) / 2), (x, y1)], w=4, a=.18)
def petals(p, y0, y1, n=16, seed=5):
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.uniform(40, 1040), r.uniform(y0, y1); p.oval(x, y, 11, 5, rot=r.uniform(0, 3), fill="#FFFFFF", w=3.5, a=.75, amp=.8)
def lotus(p, x, y, s=1.0):
    for a in (-1.15, 1.15, -.6, .6, 0):
        q = lambda u, v: (x + s * (u * cos(a) + v * sin(a)), y + s * (u * sin(a) - v * cos(a)))
        p.line([q(0, 0), q(-32, 62), q(0, 126), q(32, 62)], closed=True, fill=IVORY if a else GOLD, w=6)
def mark(p, x, y, s=1.0, c=GOLD):  # dấu hỏi vẽ tay
    p.line([(x - 34 * s, y - 50 * s), (x - 20 * s, y - 86 * s), (x + 18 * s, y - 90 * s), (x + 36 * s, y - 56 * s), (x + 14 * s, y - 22 * s), (x, y + 8 * s)], w=15 * s, c=c)
    p.cv.drawCircle(x, y + 40 * s, 10 * s, skia.Paint(Color=col(c), AntiAlias=True))
def heart(p, x, y, s=1.0, a=1.0):
    P = [(x + s * 16 * sin(t) ** 3, y - s * (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t))) for t in [i * 2 * pi / 22 for i in range(22)]]
    p.line(P, closed=True, fill=GOLD, w=6, a=a, amp=1)
def altar(p, x, y=G):
    p.glow(x, y - 330, 380, a=.35)
    p.line([(x - 190, y), (x - 190, y - 250), (x + 190, y - 250), (x + 190, y)], closed=True, fill="#FFFFFF", w=8)
    p.line([(x - 190, y - 205), (x - 95, y - 185), (x, y - 205), (x + 95, y - 185), (x + 190, y - 205)], w=6, c=GOLD)
    p.line([(x - 72, y - 330), (x - 72, y - 520), (x + 72, y - 520), (x + 72, y - 330)], closed=True, fill=IVORY, w=10, c=GOLD)
    lotus(p, x, y - 375, .85)   # khung ảnh để hoa sen, không vẽ mặt người mất
    p.line([(x - 40, y - 256), (x - 30, y - 300), (x + 30, y - 300), (x + 40, y - 256)], closed=True, fill=GOLD, w=6)
    for u in (-145, 145):
        p.line([(x + u, y - 254), (x + u, y - 330)], w=16, c=GOLD); p.glow(x + u, y - 356, 70, a=.7); p.oval(x + u, y - 352, 8, 17, fill=GOLD, w=4)

def smash(p, x, u, hit, d=-1, broke=True, **k):
    """Nhân viên giơ siêu lên cao rồi đập xuống tại thời điểm hit. Trả True khi đã đập."""
    up, dn = (22, 138), (105, -95)
    h = mix2((48, -60), up, ease(u, hit - .95, hit - .42)) if u < hit - .3 else mix2(up, dn, clamp((u - hit + .3) / .16) ** 1.6)
    ln = mix(-.10, .42, clamp((u - hit + .3) / .2)) if u > hit - .3 else -.10 * ease(u, hit - .9, hit - .4)
    back = ease(u, hit + .55, hit + 1.2); h = mix2(h, (14, -145), back); ln *= 1 - back
    q, _ = man(p, x, G, 1.15, d, "staff", hands=(h, (h[0] - 8, h[1] - 4)), lean=ln, feet=((44, 0), (-36, 0)), hip=180, **k)
    tx, ty = x + d * 265, G - 60
    if u < hit - .14: pot(p, q[0] + d * 22, q[1] - 30, .82, rot=d * .15)
    elif u < hit: k2 = (u - hit + .14) / .14; pot(p, mix(q[0], tx, k2), mix(q[1], ty, k2 ** 1.5), .82, rot=d * k2 * 1.2)
    elif broke: shards(p, tx, G - 10, u - hit); burst(p, tx, G - 20, u - hit)
    return tx, ty


SCENES = CAPS = None
def load(path):  # chạy lại trong từng tiến trình con
    global SCENES, CAPS
    ep = runpy.run_path(path); SCENES, CAPS = ep["SCENES"], ep["CAPS"]
    for name, rows in (("SCENES", SCENES), ("CAPS", CAPS)):
        ts = [x[0] for x in rows]
        if ts[0] != 0 or ts != sorted(ts): sys.exit(f"{path}: {name} phải bắt đầu từ 0 và tăng dần")
    thieu = {ch for _, c in CAPS for ch in c if not font(58).unicharToGlyph(ord(ch))}
    if thieu: sys.exit(f"{path}: font thiếu chữ {thieu}")

def frame(f):
    t = f / FPS; i = max(k for k, s in enumerate(SCENES[:-1]) if t >= s[0] - 1e-3)
    t0, dark, fn = SCENES[i]; u = t - t0; dur = SCENES[i + 1][0] - t0
    sf = skia.Surface(W, H); cv = sf.getCanvas(); split = dark == SPLIT; cv.clear(col(NAVY if dark == DARK else IVORY)); p = Pen(cv, f, dark == DARK)
    if split: cv.drawRect(skia.Rect(W / 2, 0, W, H), skia.Paint(Color=col(NAVY)))
    z = 1 + .035 * u / dur + .03 * (1 - ease(u, 0, .22)); cv.save(); cv.translate(540, 1000); cv.scale(z, z); cv.translate(-540, -1000)
    fn(p, u, t); cv.restore()
    cap = [c for s, c in CAPS if t >= s - 1e-3][-1]; size = 58; words, lines = cap.split(), [""]
    if font(size).measureText(cap) <= 900: lines = [cap]
    else:  # chia 2 dòng cân nhau
        j = min(range(1, len(words)), key=lambda j: abs(len(" ".join(words[:j])) - len(" ".join(words[j:])))); lines = [" ".join(words[:j]), " ".join(words[j:])]
    for j, l in enumerate(lines):
        if split:  # chữ đổi màu theo hai nửa nền
            for x0, a, b in ((0, NAVY, IVORY), (540, IVORY, NAVY)):
                cv.save(); cv.clipRect(skia.Rect(x0, 0, x0 + 540, H)); text(cv, l, 540, 1492 + j * 74, size, a, b); cv.restore()
        else: text(cv, l, 540, 1492 + j * 74, size, p.fg, p.bg)
    return sf.makeImageSnapshot()

def raw(f): return frame(f).tobytes()

def main():
    ep, args = sys.argv[1], sys.argv[2:]; load(ep)
    if args[0] == "--sheet":
        ts = [float(x) for x in args[2:]] or [mix(a[0], b[0], k) for a, b in zip(SCENES, SCENES[1:]) for k in (.4, .85)]
        cols = 6; w, h = 360, 640; sf = skia.Surface(w * cols, h * math.ceil(len(ts) / cols)); c = sf.getCanvas()
        for i, t in enumerate(ts): c.drawImageRect(frame(int(t * FPS)), skia.Rect.MakeXYWH(i % cols * w, i // cols * h, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        sf.makeImageSnapshot().save(args[1], skia.kPNG); return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", args[0],
                           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                           "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", args[1]], stdin=subprocess.PIPE)
    with Pool(8, load, (ep,)) as pool:
        for b in pool.imap(raw, range(round(SCENES[-1][0] * FPS)), chunksize=6): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())

if __name__ == "__main__":
    sys.modules["stickman"] = sys.modules["__main__"]  # để file tập import đúng bản đang chạy
    main()
