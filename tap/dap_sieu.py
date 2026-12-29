"""Tập mẫu: Vì sao phải đập chiếc siêu trong tang lễ. 47,9 giây, 23 cảnh.
Lời thoại theo video https://www.tiktok.com/@blackstonestories/video/7674464353780894983; tiếng gốc không kèm trong repo."""
from stickman import *

# ---------- cảnh: (bắt đầu, nền tối, hàm(p, u=giây trong cảnh, t)) ; mốc cắt lấy từ video gốc ----------
def s_hook(p, u, t):
    curtain(p, 0, 1080); ground(p); wreath(p, 170, G, 1.25); wreath(p, 960, G, 1.05)
    x, y = smash(p, 720, u, 1.3); waves(p, x, G - 40, u - 1.3, pi, 2 * pi)
def s_leave(p, u, t):
    p.glow(430, 1160, 620, a=.28); ground(p, 1010); petals(p, 1060, 1330)
    p.cv.save(); p.cv.translate(330 + 95 * u, 505); p.cv.scale(.5, .5); carried(p, 540, t, y=1010); 
    for i in range(3): man(p, 50 - i * 150, 1010, .95, 1, "family", hands=PRAY, feet=gait(t * 6 + i, .7), nod=.25, mouth="sad")
    p.cv.restore(); shards(p, 430, 1200, 9, n=17, s=1.35)
def s_remind(p, u, t):
    ground(p); petals(p, G + 25, G + 90, 9); carried(p, 640 + 40 * u, t, .92)
    spirit(p, 165 + 14 * u, G, t, hands=((66, -18), (-14, -140)), mouth="sad", nod=-.12)
    if u > .5: mark(p, 215, 640, .8 * ease(u, .5, .75))
def s_pot(p, u, t):
    p.glow(540, 950, 560, a=.3); pot(p, 540, 960 + 8 * sin(t * 2), 3.5, rot=.06 * sin(t * 1.7), crack=ease(u, .25, 1.9))
def s_realms(p, u, t):
    ground(p); q = Pen(p.cv, int(t * FPS), True); q.n = 500
    q.line([(540, G + 4), (1140, G + 4)], w=8); q.glow(800, 560, 260, a=.4); q.oval(800, 560, 62, fill=GOLD, w=0)
    man(p, 215, G, 1.1, 1, "family", hands=PRAY, nod=.2, mouth="sad")
    man(p, 85, G, .72, 1, "family", hands=PRAY, nod=.2, mouth="sad")
    spirit(q, 870, G, t, s=1.1, d=-1, hands=((40, -110), (-14, -145)), nod=.1)
    p.line([(540, 380), (540, 850)], w=8, c=GOLD, dash=True); p.line([(540, 1130), (540, G)], w=8, c=GOLD, dash=True)
    pot(p, 540, 1000, 1.25, rot=.05 * sin(t * 2), crack=1)
def s_signal(p, u, t):
    ground(p); wreath(p, 985, G, 1.1); x, _ = smash(p, 830, u, .55)
    waves(p, x, G - 40, u - .55, pi, 1.62 * pi, n=4, reach=520)
    j = ease(u, .85, 1.05); spirit(p, 175, G, t, hands=(mix2((14, -145), (52, 48), j), (-14, -145)), nod=-.08 * j, mouth="o" if j > .5 else "flat")
def s_altar(p, u, t):
    curtain(p, 0, 1080); ground(p); altar(p, 800); wreath(p, 1040, G, .95)
    for i, (x, s) in enumerate(((455, 1.0), (300, .95), (150, .72))): man(p, x, G, s, 1, "family", kneel=True, hands=PRAY, lean=.10 + .12 * sin(t * 2 - i * .3) ** 2, nod=.25, mouth="closed")
    spirit(p, 330, G - 300, t, s=.85, hands=((40, -120), (-14, -145)), mouth="sad", nod=.2)
def s_hear(p, u, t):
    ground(p); hit = .5; y = mix(430, G - 90, clamp(u / hit) ** 2)
    if u < hit:
        pot(p, 540, y, 1.7, rot=u * 2.4)
        for i in (-1, 0, 1): p.line([(540 + i * 95, y - 330), (540 + i * 95, y - 210)], w=7, a=.5)
    else: shards(p, 540, G - 20, u - hit, n=17, s=1.35); burst(p, 540, G - 30, u - hit, 260); waves(p, 540, G - 40, u - hit, pi, 2 * pi, reach=620)
def s_startle(p, u, t):
    ground(p); carried(p, 690 + 50 * u, t, .92, moving=True)
    j = ease(u, .3, .45) * (1 - ease(u, .8, 1.1)); go = ease(u, 1.0, 2.2)
    x, y = 190 + 60 * go, G - 110 * j
    spirit(p, x, y, t, lean=.14 * go, hands=(mix2((14, -145), (95, 75), j), mix2((-14, -145), (-95, 75), j)) if j else ((60 * go + 14, -110), (-14, -145)), mouth="o" if .3 < u < 1.05 else "flat")
    if .32 < u < 1.05:
        for a in (-2.3, -1.9, -1.25, -.85): p.line([(x + 80 * cos(a), y - 460 + 80 * sin(a)), (x + 135 * cos(a), y - 460 + 135 * sin(a))], w=9, c=GOLD)
def s_rest(p, u, t):
    p.glow(930, 560, 430, a=.55); p.line([(560, G), (760, 1010), (930, 930), (1140, 1020)], w=8, a=.6)
    lotus(p, 930, 915, 1.05); ground(p); petals(p, G + 25, G + 90, 9, 8)
    ph = t * 5.4; x = 660 + 38 * u
    p.cv.save(); p.cv.translate(-60 + 38 * u, 387); p.cv.scale(.7, .7); carried(p, 440, t, y=G); p.cv.restore()
    man(p, x + 30, G, .95, 1, "monk", hands=PRAY, feet=gait(ph, .7), mouth="closed")
    h, _ = man(p, x - 105, G, .95, 1, "staff", hands=((62, 96), (-14, -145)), feet=gait(ph + 1, .8))
    top = h[1] - 175; p.line([h, (h[0] + 15, top)], w=8)
    p.line([(h[0] - 155, top + 58), (h[0] - 90, top - 22), (h[0] + 15, top - 56), (h[0] + 120, top - 22), (h[0] + 185, top + 58)], closed=True, fill=SLATE, w=8)
    spirit(p, 235 + 38 * u, 760, t, s=.62, lean=.12, hands=((50, -90), (-20, -140)), mouth="smile")
def s_under(p, u, t):
    curtain(p, 0, 1080); ground(p); wreath(p, 95, G, 1.0); wreath(p, 990, G, 1.0)
    for x in (320, 760):
        p.line([(x - 48, G), (x - 26, G - 250), (x + 26, G - 250), (x + 48, G)], w=13, c=SLATE); p.line([(x - 40, G - 90), (x + 40, G - 90)], w=9, c=SLATE)
    coffin(p, 540, G - 252, 1.08); k = ease(u, .1, .7)
    p.glow(540, G - 60, 230, a=.6 * k); pot(p, mix(80, 540, k), G - 62, .85)
    if u > .7:
        b = 12 * sin(t * 7); p.line([(690, G + 100), (640, G + 70 + b * .3), (600, G + 20)], w=10, c=GOLD); p.line([(606, G + 52), (598, G + 18), (634, G + 26)], w=10, c=GOLD)
def s_last(p, u, t):
    p.line([(690, 440), (690, G)], w=9, a=.5); p.line([(690, 440), (1140, 440)], w=9, a=.5); curtain(p, 700, 1080, 440); ground(p)
    p.cv.save(); p.cv.translate(-40 - 75 * u, 516); p.cv.scale(.6, .6); carried(p, 380, t, d=-1); p.cv.restore()
    hit = 2.55; k = ease(u, .1, 1.1)
    if u < 1.55:
        b = ease(u, 1.05, 1.3) * (1 - ease(u, 1.33, 1.55)); got = u > 1.32
        q, _ = man(p, mix(1010, 800, k), G, 1.15, -1, "staff", feet=gait(t * 7, .9) if u < 1.1 else ((44, 0), (-36, 0)), hands=((mix(48, 100, b), mix(-60 if got else -145, -112, b)), (mix(40 if got else -14, 92, b), mix(-64 if got else -145, -116, b))), lean=.75 * b, hip=mix(182, 120, b))
        pot(p, *((q[0] - 22, q[1] - 30) if got else (640, G - 60)), .82)
    else: x, _ = smash(p, 800, u, hit); waves(p, x, G - 40, u - hit, pi, 2 * pi)
def s_pieces(p, u, t):
    p.glow(540, 1050, 520, a=.3); petals(p, 760, 1330, 14, 11); p.cv.save(); p.cv.translate(0, -160); shards(p, 540, 1210, 9, n=19, s=1.75, seed=9); p.cv.restore()
def s_monk(p, u, t):
    curtain(p, 0, 1080); ground(p)
    for x in (640, 960): p.line([(x - 40, G), (x - 20, G - 200), (x + 20, G - 200), (x + 40, G)], w=12, c=SLATE)
    coffin(p, 800, G - 202, .85); wreath(p, 60, G, .95)
    man(p, 355, G, 1.15, 1, "monk", hands=PRAY, nod=.15 + .05 * sin(t * 4), mouth="closed")
    for i in range(3): p.oval(420, 880, 60 + 70 * ((u * .8 + i / 3) % 1), a0=-1, a1=.4, w=6, c=GOLD, a=1 - (u * .8 + i / 3) % 1)
    man(p, 165, G, .95, 1, "family", hands=PRAY, nod=.3, mouth="closed")
def s_release(p, u, t):
    k = ease(u, .1, 2.2); ground(p); p.glow(540, 420, 640, a=.55)
    for i in range(9):
        a = pi * (i + .5) / 9; p.line([(540 + 330 * cos(a), 330 + 330 * sin(a) * .9), (540 + 430 * cos(a), 330 + 430 * sin(a) * .9)], w=7, c=GOLD, a=.7)
    for x in (430, 650): p.line([(x - 40, G), (x - 20, G - 150), (x + 20, G - 150), (x + 40, G)], w=12, c=SLATE)
    coffin(p, 540, G - 152, .72)
    b = .15 + .6 * ease(u, .1, .8)
    man(p, 120, G, .95, 1, "family", hands=PRAY, lean=b, nod=.15, mouth="closed"); man(p, 960, G, .95, -1, "staff", lean=b, nod=.15, mouth="closed", hands=((20, -140), (10, -145)))
    y = mix(1080, 860, k); lotus(p, 540, y - 20, .95); spirit(p, 540, y - 60, t, s=.95, hands=PRAY, mouth="smile")
def s_accept(p, u, t):
    p.glow(890, 700, 520, a=.5); ground(p); n = int(mix(6, 26, ease(u, 0, 1.3)))
    shards(p, 330, G - 16, 9, n=n, s=1.05, seed=21)
    go = ease(u, 1.9, 3); nodk = .22 * max(0, sin((u - .8) * 6)) if .8 < u < 1.9 else 0
    spirit(p, 690 + 170 * go, G - 60 - 90 * go, t, s=1.15, d=-1 if u < 2.0 else 1, nod=nodk, mouth="smile", hands=((100 + 22 * sin(t * 9), 78), (-14, -145)) if u > 1.5 else DOWN, a=1 - .45 * go)
def s_unbroken(p, u, t):
    ground(p); wreath(p, 960, G, 1.1)
    q, _ = man(p, 440, G, 1.35, 1, "staff", hands=((112, 20), (100, 10)), nod=.05 + .1 * sin(t * 2.5), feet=((34, 0), (-30, 0)))
    pot(p, q[0] + 60, q[1] - 42, 1.1, rot=.28 * sin(t * 2.5))
    if u > .7: mark(p, 800, 560, 1.35 * ease(u, .7, .95))
def s_three(p, u, t):
    curtain(p, 0, 1080); ground(p); wreath(p, 960, G, 1.05)
    k = min(2, int(u / .44)); v = u - k * .44; hit = .26
    h = mix2((22, 138), (105, -95), clamp(v / .2)) if v < .32 or k == 2 else mix2((105, -95), (22, 138), clamp((v - .32) / .12))
    q, _ = man(p, 700, G, 1.15, -1, "staff", hands=(h, (h[0] - 8, h[1] - 4)), lean=mix(-.08, .4, clamp((138 - h[1]) / 233)), feet=((44, 0), (-36, 0)), hip=180, mouth="o" if k == 2 else "flat")
    if v < .16: pot(p, q[0] - 22, q[1] - 30, .82)
    else:
        b = clamp((v - .16) / .1) if v < hit else 1; hop = 70 * abs(sin((v - hit) * 12)) * math.exp(-(v - hit) * 6) if v >= hit else 0
        pot(p, mix(q[0], 430, b), mix(q[1], G - 60, b) - hop, .82, rot=-.3 * hop / 70)
        burst(p, 430, G - 10, v - hit, 110)
    for i in range(k + (v > hit)): p.line([(400 + i * 95, 520), (384 + i * 95, 650)], w=20, c=GOLD)
def s_miss(p, u, t):
    ground(p); altar(p, 955); man(p, 660, G, 1.0, 1, "family", kneel=True, hands=PRAY, nod=.3, mouth="sad"); man(p, 515, G, .72, 1, "family", kneel=True, hands=PRAY, nod=.3, mouth="sad")
    k = ease(u, .3, 1.2); spirit(p, 215, G, t, s=1.1, hands=(mix2((14, -145), (128, -30), k), (-14, -145)), lean=.08 * k, nod=.12, mouth="sad")
def s_love(p, u, t):
    ground(p); p.glow(520, 900, 560, a=.35)
    man(p, 800, G, 1.05, -1, "family", hands=((96, -70), (-14, -145)), nod=.12, mouth="sad"); man(p, 545, G, .66, -1, "family", hands=((92, 40), (-90, 0)), nod=-.25, mouth="sad")
    spirit(p, 300, G, t, s=1.1, hands=((125, -92), (-14, -145)), nod=.25, lean=.08, mouth="smile" if u < 1 else "sad")
    for i in range(3):
        v = (u * .6 + i / 3) % 1; heart(p, 430 + i * 65 + 14 * sin(t * 3 + i), 800 - 230 * v, 2.3, a=sin(pi * v))
def s_staff(p, u, t):
    curtain(p, 0, 1080); ground(p)
    g = 18 * sin(t * 5); man(p, 300, G, 1.25, 1, "staff", hands=((96, -30 + g), (60, -70)), nod=.06 * sin(t * 4)); 
    man(p, 760, G, 1.2, -1, "family", hands=((56, -62), (50, -66)), nod=.1 + .1 * max(0, sin(t * 3)), mouth="sad"); man(p, 960, G, 1.0, -1, "family", hands=PRAY, nod=.15, mouth="sad")
    pot(p, 535, G - 58, .8); k = ease(u, .15, .45)
    if k > .05:
        P = [(200, 700), (200, 500), (640, 500), (640, 700), (430, 700), (370, 765), (375, 700)]
        p.line([mix2((370, 765), q, k) for q in P], closed=True, fill="#FFFFFF", w=8)
        if k > .95:
            pot(p, 318, 607, .62); [p.cv.drawCircle(450 + i * 55, 607 - 14 * max(0, sin(t * 7 - i * .8)), 13, skia.Paint(Color=col(NAVY), AntiAlias=True)) for i in range(3)]
def s_what(p, u, t):
    ground(p); wreath(p, 130, G, 1.1); pot(p, 330, G - 60, .85)
    man(p, 620, G, 1.25, -1, "staff", hands=((34 + 9 * sin(t * 14), 84), (-46, -80)), nod=.14)
    for i in range(3): p.line([(790 + i * 80, 560), (776 + i * 80, 680)], w=18, c=GOLD)
    for i, (x, y) in enumerate(((400, 700), (270, 830), (480, 560))):
        if u > .5 + i * .3: mark(p, x, y + 8 * sin(t * 3 + i), ease(u, .5 + i * .3, .7 + i * .3))
def s_cta(p, u, t):
    ground(p); k = ease(u, .15, .5); shards(p, 250, G - 16, 9, n=9, s=.9, seed=6)
    man(p, 760, G, 1.25, -1, "staff", hands=((92, 40 + 16 * sin(t * 6)), (-14, -145)), nod=.05)
    P = [(110, 520), (640, 520), (640, 780), (560, 780), (600, 850), (470, 780), (110, 780)]
    if k > .05:
        p.line([mix2((600, 850), q, k) for q in P], closed=True, fill=CORAL, w=9)
        if k > .95:
            for i in range(3): p.cv.drawCircle(265 + i * 110, 650 - 22 * max(0, sin(t * 7 - i * .8)), 24, skia.Paint(Color=col("#FFFFFF"), AntiAlias=True))

SCENES = [(0, LIGHT, s_hook), (2.6, DARK, s_leave), (4.1666, LIGHT, s_remind), (6.2666, LIGHT, s_pot), (8.4, SPLIT, s_realms), (9.9666, LIGHT, s_signal),
          (11.8666, LIGHT, s_altar), (13.2, LIGHT, s_hear), (14.5333, LIGHT, s_startle), (16.7666, LIGHT, s_rest), (19.1333, LIGHT, s_under), (20.9, LIGHT, s_last),
          (24.3666, DARK, s_pieces), (25.7333, LIGHT, s_monk), (27.2666, DARK, s_release), (29.5333, LIGHT, s_accept), (32.5333, LIGHT, s_unbroken),
          (34.7, LIGHT, s_three), (36.3333, LIGHT, s_miss), (38.3, LIGHT, s_love), (40.4666, LIGHT, s_staff), (43.1, LIGHT, s_what), (45.5333, LIGHT, s_cta), (1436 / FPS, 0, None)]
CAPS = [(0, "Đập chiếc siêu này"), (.8, "để tiếng vỡ của nó phát lên thật to"), (2.4, "sau khi đoàn di quan rời đi"), (4.0, "để nhắc cho người mất nhớ rằng"), (5.4, "họ đã ra đi"),
        (6.22, "Tiếng vỡ của chiếc siêu"), (7.16, "tượng trưng cho sự dứt khoát"), (8.46, "và dừng lại giữa hai cõi"), (9.88, "Đập siêu như tín hiệu"), (10.92, "báo cho hương linh biết"),
        (11.78, "rằng họ đã không còn nữa"), (13.16, "Khi nghe tiếng vỡ của chiếc siêu"), (14.5, "người mất sẽ giật mình"), (15.44, "và rời đi theo thân xác"), (16.7, "cùng với đoàn di quan"),
        (17.7, "để về nơi an nghỉ cuối cùng"), (19.12, "Chiếc siêu được đặt ở phía dưới áo quan"), (20.86, "Khi động quan"), (21.5, "thì người đi cuối cùng"), (22.38, "sẽ cầm chiếc siêu và đập vỡ ở giữa sân"),
        (24.26, "Chiếc siêu sau khi bị vỡ ra"), (25.56, "thì nó cũng mang theo một ý nghĩa"), (27.2, "là cầu mong cho hương linh"), (28.38, "sớm siêu sinh, siêu thoát"), (29.5, "Siêu vỡ càng nhiều"),
        (30.28, "thì đồng nghĩa với hương linh"), (31.5, "đã chấp nhận rời đi"), (32.48, "Vậy chiếc siêu không vỡ thì sao?"), (33.94, "Theo dân gian,"), (34.62, "chiếc siêu đập 3 lần mà không vỡ"),
        (36.18, "thì nó có nghĩa"), (37.06, "rằng người mất còn luyến tiếc"), (38.28, "còn nhớ thương con cháu"), (39.38, "nên không muốn rời đi"), (40.4, "Lúc này cần xử lý theo chủ tang"),
        (42.0, "và nhân viên tang lễ"), (43.02, "Các bạn có muốn biết"), (43.9, "sau khi đập 3 lần mà không bể"), (45.36, "thì phải làm sao không?"), (46.36, "Hãy comment cho mình biết nha!")]
