"""ASCII night sky used by new_year.py. Every light is a character, placed with numpy.

Install:  pip install pygame-ce numpy
Run:      python new_year.py
by @pycode.hubb"""
import os
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import numpy as np
import pygame

W, H, LENGTH = 720, 740, 17.8
FADE = (16.7, 17.7)
HORIZON, WATER = 640, 712
HERE = Path(__file__).resolve().parent
CHARS = " .:'|!+*oxX#-~=2070HAPYNEWR@/\\,"
SIZES = (7, 9, 12)
S = 1

WARM = np.array([1.0, .90, .72])
GOLD = np.array([1.0, .68, .22])
AMBER = np.array([1.0, .38, .08])
WHITE = np.array([1.0, .97, .92])
COLORS = np.array([[1, .16, .28], [.16, .85, 1], [.25, 1, .45], [.75, .30, 1], [1, .72, .15], [1, .30, .75], [.30, .45, 1]])


def font(size, file, system):
    """the font file next to this script, or a similar one from your computer"""
    path = HERE / file
    return pygame.font.Font(str(path) if path.exists() else pygame.font.match_font(system), size)


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def clip(x):
    return np.clip(x, 0, 1)


def sphere(n):
    i = np.arange(n) + .5
    z, a = 1 - 2 * i / n, i * 2.399963
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), z, r * np.sin(a)], 1)


def text_points(text, size, step, cy):
    f = font(size, "impact.ttf", "impact,arialblack,dejavusansbold")
    gap = size * .06
    parts = [f.render(c, True, (255, 255, 255)) for c in text]
    total = sum(p.get_width() for p in parts) + gap * (len(parts) - 1)
    img = pygame.Surface((W, size * 2), pygame.SRCALPHA)
    x = (W - total) / 2
    for p in parts:
        img.blit(p, (x, size * .3))
        x += p.get_width() + gap
    m = pygame.surfarray.array_alpha(img) > 120
    ys = np.where(m.any(0))[0]
    mid = (ys[0] + ys[-1]) / 2
    gx, gy = np.meshgrid(np.arange(2, W - 2, step[0]), np.arange(ys[0] + step[1] / 2, ys[-1] + 1, step[1]))
    gx, gy = gx.ravel(), gy.ravel()
    k = m[gx.astype(int), gy.astype(int)]
    return np.stack([gx[k], gy[k] - mid + cy], 1).astype(float)


class World:
    """Everything random is decided once, so frame t is always the same."""

    def __init__(self):
        pygame.font.init()
        r = np.random.default_rng(2027)
        self.glyph = {}
        for s in SIZES:
            f = font(int(s * S * 1.25), "CascadiaMono-Regular.ttf", "consolas,menlo,dejavusansmono,couriernew")
            gw, gh = f.size("0")
            g = np.zeros((len(CHARS), gh * gw), np.float32)
            for i, c in enumerate(CHARS):
                a = pygame.surfarray.array_alpha(f.render(c, True, (255, 255, 255))).T[:gh, :gw] / 255.
                cell = np.zeros((gh, gw), np.float32)
                cell[:a.shape[0], :a.shape[1]] = a
                g[i] = cell.ravel()
            oy, ox = np.mgrid[0:gh, 0:gw]
            self.glyph[s] = g, ox.ravel() - gw // 2, oy.ravel() - gh // 2
        self.stars = np.stack([r.uniform(0, W, 190), r.uniform(0, 600, 190)], 1), r.uniform(.05, .4, 190), r.uniform(0, 6.3, 190)
        self.city = self.make_city(r)
        self.dirs = sphere(430)
        self.tw = r.uniform(0, 6.3, 20000)
        self.rnd = r.uniform(0, 1, (20000, 4))
        self.shells = self.make_shells(r)
        n = 1900
        a, q = r.uniform(0, 6.283, n), np.sqrt(r.uniform(0, 1, n)) * 205
        self.rain = np.stack([q * np.cos(a) * 1.05, q * np.sin(a)], 1)
        self.text = {"2027": text_points("2027", 215, (6, 8), 345), "HAPPY NEW YEAR": text_points("HAPPY NEW YEAR", 78, (4, 5), 503)}
        self.digits = {d: text_points(str(d), 250, (7, 9), 345) for d in (1, 2, 3)}
        self.water = [(x, y) for y in range(HORIZON + 8, WATER, 7) for x in np.arange(3, W, 7.)]
        self.water = np.array(self.water) + r.uniform(-1.5, 1.5, (len(self.water), 2))

    def make_city(self, r):
        P, C, K = [], [], []
        x = -4
        while x < W:
            w = r.integers(16, 38)
            far = abs(x + w / 2 - 360) / 360
            h = r.uniform(20, 52) + 26 * r.random() ** 3
            if far > .82: h += r.uniform(8, 34)
            for yy in np.arange(HORIZON - 4, HORIZON - h, -6):
                for xx in np.arange(x + 3, x + w - 2, 5):
                    if r.random() < .5:
                        P.append((xx, yy)); K.append(".:'"[r.integers(3)])
                        C.append((GOLD if r.random() < .7 else np.array([.5, .75, 1])) * r.uniform(.3, .95))
            if h > 52:
                P.append((x + w / 2, HORIZON - h - 6)); K.append("*"); C.append(np.array([1, .1, .08]) * .8)
            x += w + 2
        blue = np.array([.32, .55, .85])
        T = (150, 570)                                  # suspension bridge
        for tx in T:
            for yy in np.arange(HORIZON - 2, HORIZON - 88, -5):
                for dx in (-5, 5):
                    P.append((tx + dx, yy)); K.append("|"); C.append(blue * .75)
            for yy in (HORIZON - 88, HORIZON - 58, HORIZON - 28):
                for dx in (-5, 0, 5): P.append((tx + dx, yy)); K.append("="); C.append(blue * .75)
            P.append((tx, HORIZON - 95)); K.append("*"); C.append(np.array([1, .12, .1]) * 1.1)
        for xx in np.arange(0, W, 5.):
            u = (xx - 360) / 210
            sag = 14 + 72 * u * u if abs(u) <= 1 else 86 - 74 * clip((abs(u) - 1) * 210 / 150)
            P.append((xx, HORIZON - sag)); K.append("."); C.append(blue * .95)
            if int(xx) % 15 == 0:
                for yy in np.arange(HORIZON - 10, HORIZON - sag, -7): P.append((xx, yy)); K.append("'"); C.append(blue * .33)
        for xx in np.arange(2, W, 6.):
            P.append((xx, HORIZON)); K.append("-"); C.append(blue * .6)
            if int(xx) % 24 == 2: P.append((xx, HORIZON - 4)); K.append("+"); C.append(WARM * .9)
        return np.array(P, float), np.array(C), "".join(K)

    def make_shells(self, r):
        out = []
        def add(x, y, delay, size, color, life=1.5, n=80):
            d = sphere(n) @ np.linalg.qr(r.normal(size=(3, 3)))[0]
            out.append(SimpleNamespace(x=x, y=y, delay=delay, size=size, color=color, life=life, dirs=d, seed=int(r.integers(0, 9000))))
        for i in range(8):                               # colour in the middle
            a, q = i * 2.4 + .4, 35 + 75 * ((i * 5 % 8) / 8)
            add(360 + q * np.cos(a), 345 + q * np.sin(a), .55 + i * .12, 46, COLORS[i % 7])
        for i in range(24):                              # white crackle around it
            a, q = i * 2.39996, 200 * np.sqrt((i + 3) / 27)
            add(360 + q * np.cos(a), 345 + q * np.sin(a), 1.7 + 1.5 * r.random(), r.uniform(38, 58), WARM * 1.05, 1.2, 70)
        side = [(110, 198, 6.09, 1), (610, 198, 6.95, 0), (360, 190, 7.37, 3), (82, 345, 7.8, 2), (638, 345, 8.23, 5),
                (215, 192, 8.65, 4), (505, 192, 9.08, 6), (360, 190, 9.51, 5), (105, 198, 9.93, 0), (615, 198, 9.93, 1),
                (235, 192, 10.79, 2), (485, 192, 10.79, 3), (360, 190, 11.22, 4), (82, 345, 11.64, 1), (638, 345, 11.64, 0)]      # on the beat
        for x, y, d, c in side: add(x, y, d, 54 if y < 300 else 44, COLORS[c] * 1.25, 1.7, 110)
        return out


WORLD = None


class NightSky:
    def __init__(self, t):
        global WORLD
        WORLD = WORLD or World()
        self.w, self.t, self.batch = WORLD, t, []
        self.shells = WORLD.shells
        self.end = float(1 - ease((t - FADE[0]) / (FADE[1] - FADE[0])))
        p, a, ph = WORLD.stars
        self.put(p, "." * 170 + "+" * 20, (a * (.6 + .4 * np.sin(t * 2 + ph)))[:, None] * np.array([.75, .85, 1]), 7, light=False)

    def put(self, xy, chars, color, size=9, light=True):
        """xy (n,2) · chars = one string per point · color (n,3), brighter than 1 glows"""
        idx = np.array([CHARS.index(c) for c in chars]) if isinstance(chars, str) else np.asarray(chars)
        if len(idx) == 1: idx = np.repeat(idx, len(xy))
        color = np.broadcast_to(color, (len(xy), 3))
        k = color.max(1) > .02
        if k.any(): self.batch.append((np.asarray(xy, float)[k], idx[k], color[k], size, light))

    def pick(self, chars, n, speed=9, seed=0):
        """characters that keep changing, like sparks"""
        ids = np.array([CHARS.index(c) for c in chars])
        q = self.w.rnd[(np.arange(n) + seed) % 20000, 0]
        return ids[((q * 97 + np.floor(self.t * speed + q * 5)) % len(ids)).astype(int)]

    def city_lights(self):
        p, c, k = self.w.city
        tw = .85 + .15 * np.sin(self.t * 3 + self.w.tw[:len(p)])
        self.put(p, k, c * tw[:, None], 7, light=False)

    def countdown(self, start, progress):
        x = progress * start
        n, u = start - int(x), x % 1
        p = self.w.digits[n]
        q = self.w.rnd[:len(p)]
        inn, out = ease(u / .16 - q[:, 1] * .3) if x >= 1 else np.ones(len(p)), ease((u - .78) / .22)
        away = (p - [360, 345]) * (.35 * out + .0)
        glow = (.95 + .8 * np.exp(-5 * u)) * inn * (1 - out)
        tw = .75 + .25 * np.sin(self.t * 11 + self.w.tw[:len(p)])
        self.put(p + away, self.pick(str(n) if n != 1 and n != 3 else "*+", len(p), 6), (glow * tw)[:, None] * GOLD * 1.15, 9)

    def rocket(self, target, progress):
        y0, y1 = HORIZON - 6, target[1]
        pos = lambda u: y0 + (y1 - y0) * (1 - (1 - np.clip(u, 0, 1)) ** 1.35)
        n = 46
        u = progress - np.arange(n) * .0042
        k = np.arange(n) / n
        wob = np.sin(self.t * 30 + np.arange(n) * 1.7) * k * 5
        xy = np.stack([target[0] + wob, pos(u) + k * 34], 1)
        self.put(xy, self.pick("|!:.+'", n, 20), ((1 - k) ** 1.4 * 1.8 * (xy[:, 1] < HORIZON - 4))[:, None] * (WARM * (1 - k[:, None]) + AMBER * k[:, None]), 9)
        self.put(np.array([[target[0], pos(progress)]]), "*", WHITE[None] * 4, 12)

    def flash(self, center, age):
        a = np.exp(-age * 7)
        if a > .02:
            self.glow = (center, 3.2 * a)

    def burst(self, center, spread, age):
        life = 1 - ease((age - 1.5) / 1.3)
        if life <= 0: return
        d, J = self.w.dirs, 20
        a = .35 * age
        x = d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a)
        base = np.stack([x, d[:, 1]], 1)
        n = len(base)
        speed = (.86 + .14 * self.w.rnd[:n, :1])
        for j in range(J):
            r = 215 * speed * spread * (1 - .74 * j / J)
            xy = center + base * r + [0, 7 * age * age * (1 - j / J * .5)]
            tw = .7 + .3 * np.sin(self.t * 14 + self.w.tw[j * n:(j + 1) * n])
            f = j / J
            c = WARM * (1 - f) + GOLD * f if j else WHITE
            b = (1.5 if j == 0 else 1.15 * (1 - f) ** .8) * life
            self.put(xy, "*" if j == 0 else self.pick(".:+'", n, 12, j * 31), (b * tw)[:, None] * c, 12 if j == 0 else 7)

    def bloom(self, shell, dt):
        if dt > shell.life: return
        n, sp = len(shell.dirs), 1 - np.exp(-3.2 * dt)
        fade = (1 - ease((dt - shell.life * .45) / (shell.life * .55)))
        tw = .65 + .35 * np.sin(self.t * 22 + self.w.tw[shell.seed:shell.seed + n])
        for j in range(7):
            xy = np.array([shell.x, shell.y]) + shell.dirs[:, :2] * shell.size * sp * (.8 + .2 * self.w.rnd[shell.seed:shell.seed + n, :1]) * (1 - .12 * j) + [0, 16 * dt * dt]
            c = shell.color * (1.25 if j == 0 else .85 * (1 - j / 7)) + (WHITE * np.exp(-6 * dt) * .5)
            self.put(xy, self.pick("*xo+" if j == 0 else ".:'", n, 8, shell.seed), (fade * tw)[:, None] * c, 9 if j == 0 else 7)
        if dt < .25: self.put(np.array([[shell.x, shell.y]]), "*", WHITE[None] * 5 * (1 - dt / .25), 12)

    def golden_rain(self, center, age):
        if age <= -1.2: return
        p, n = self.w.rain, len(self.w.rain)
        q = self.w.rnd[:n]
        on = ease((age + 1.2) / 1.3 - q[:, 1] * .3)
        off = 1 - ease((age - 1.9 - q[:, 2] * 1.5) / .9)
        a = max(age + .6, 0)
        fall = (a - (1 - np.exp(-.9 * a)) / .9) * (62 + 26 * q[:, 3])
        x = center[0] + p[:, 0] * (1 + .05 * a)
        y = center[1] + p[:, 1] + fall
        air = clip((HORIZON - 8 - y) / 30)
        for j in range(8):
            f = j / 8
            tw = .55 + .45 * np.sin(self.t * 13 + self.w.tw[:n] + j)
            b = (1.9 * (q[:, 0] > .75) + .7 if j == 0 else .95 * (1 - f)) * on * off * air
            c = WARM if j == 0 else GOLD * (1 - f) + AMBER * f
            self.put(np.stack([x, y - j * (3 + 3.2 * clip(a / 2))], 1), self.pick("*+" if j == 0 else "|:'.", n, 10, j * 17), (b * tw)[:, None] * c, 9 if j == 0 else 7)

    def write(self, text, dt):
        if dt <= 0: return
        p = self.w.text[text]
        n, big = len(p), text == "2027"
        q = self.w.rnd[np.arange(n) + (0 if big else 5000)]
        g = ease((dt - q[:, 1] * .35) / .75)                              # gold sparks fly into the letters
        src = np.stack([360 + np.sqrt(q[:, 0]) * 235 * np.cos(q[:, 2] * 6.283), 395 + np.sqrt(q[:, 0]) * 190 * np.sin(q[:, 2] * 6.283)], 1) if big else np.stack([p[:, 0] + (q[:, 0] - .5) * 90, 400 + q[:, 2] * 110], 1)
        curl = np.sin(g * np.pi)[:, None] * np.stack([np.cos(q[:, 3] * 6.3), np.sin(q[:, 3] * 6.3)], 1) * 26
        out = 1 - self.end
        xy = src + (p - src) * g[:, None] + curl + np.stack([(q[:, 0] - .5) * 24 * out, out ** 2 * (30 + 80 * q[:, 3])], 1)
        hit = np.exp(-max(dt - 1.1, 0) * 3) if dt > 1.05 else 0
        wave = np.exp(-((p[:, 0] - (dt * 420 % 1500 - 150)) / 45) ** 2) * .9     # light running over the letters
        tw = .82 + .18 * np.sin(self.t * 9 + self.w.tw[:n])
        b = (.35 + .65 * g) * tw * (1.05 + .9 * hit + wave) * ease(dt / .25) * self.end
        c = GOLD * .75 + WARM * .25 if big else WARM
        chars = np.where(g > .97, self.pick("2027", n, 2.5), self.pick("*+.", n, 12)) if big else np.where(g > .97, self.pick("#*+", n, 5), self.pick("+.", n, 12))
        self.put(xy, chars, b[:, None] * c * (1.0 if big else .95), 9 if big else 7)

    def reflect(self):
        """the water shows the light that is above it"""
        p = self.w.water
        n = len(p)
        lit = np.zeros((W // 8 + 1, 3))
        for xy, _, c, size, light in self.batch:
            if light:
                b = np.clip(xy[:, 0] // 8, 0, W // 8).astype(int)
                for k in range(3): lit[:, k] += np.bincount(b, c[:, k] * size, W // 8 + 1)
        ker = np.exp(-np.linspace(-2, 2, 25) ** 2); ker /= ker.sum()
        lit = np.stack([np.convolve(np.pad(lit[:, k], 12, mode="edge"), ker, "valid") for k in range(3)], 1) / 330
        g = getattr(self, "glow", None)
        if g: lit += WARM * g[1] * .3
        lit = lit / (1 + lit.max(1, keepdims=True) * .9)
        wob = .5 + .5 * np.sin(self.t * 3.2 + self.w.tw[:n] + p[:, 0] * .05)
        depth = 1 - .55 * (p[:, 1] - HORIZON) / (WATER - HORIZON)
        c = (np.array([.10, .15, .22]) + lit[np.clip(p[:, 0] // 8, 0, W // 8).astype(int)] * 1.9) * ((.35 + .65 * wob) * depth)[:, None]
        self.put(p, self.pick("-~=-", n, 3), c, 9, light=False)

    def show(self):
        w, h = W * S, H * S
        buf = np.zeros((h * w, 3), np.float32)
        for size in SIZES:
            B = [b for b in self.batch if b[3] == size]
            if not B: continue
            xy, idx, col = (np.concatenate([b[i] for b in B]) for i in range(3))
            g, ox, oy = self.w.glyph[size]
            x, y = np.rint(xy[:, 0] * S).astype(int), np.rint(xy[:, 1] * S).astype(int)
            for a in range(0, len(x), 4000):
                X, Y = x[a:a + 4000, None] + ox, y[a:a + 4000, None] + oy
                v = g[idx[a:a + 4000]]
                k = (v > .02) & (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
                pos, row = (Y * w + X)[k], np.nonzero(k)[0]
                for ch in range(3): buf[:, ch] += np.bincount(pos, v[k] * col[a:a + 4000][row, ch], h * w).astype(np.float32)
        buf = buf.reshape(h, w, 3)
        for div, amt, r in ((4, .85, 5), (8, .55, 9)):                      # glow: small tight one + wide soft one
            small = buf[:h // div * div, :w // div * div].reshape(h // div, div, w // div, div, 3).mean((1, 3))
            small = blur(small, r)
            buf[:h // div * div, :w // div * div] += grow(small, div) * amt
        g = getattr(self, "glow", None)
        if g:
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / S
            d = np.hypot(xx - g[0][0], yy - g[0][1])
            buf += (np.exp(-(d / 60) ** 2) * g[1] + np.exp(-(d / 220) ** 2) * g[1] * .12)[..., None].astype(np.float32) * WARM.astype(np.float32)
        img = 1 - np.exp(-buf * 1.25)
        yy = np.linspace(0, 1, h)[:, None, None]
        sky = np.array([5, 7, 14]) / 255 * (1 - yy) + np.array([8, 12, 24]) / 255 * yy
        img = sky + img * (1 - sky)
        edge = clip((H - np.arange(h) / S) / 28)[:, None, None]             # melts into the page under it
        img = img * edge + np.array([5, 7, 14]) / 255 * (1 - edge)
        return pygame.surfarray.make_surface((clip(img) * 255 + .5).astype(np.uint8).swapaxes(0, 1))


def blur(a, r):
    k = np.exp(-np.linspace(-2.2, 2.2, 2 * r + 1) ** 2); k /= k.sum()
    for ax in (0, 1):
        pad = [(0, 0)] * 3; pad[ax] = (r, r)
        b = np.pad(a, pad, mode="edge")
        a = sum(k[i] * np.take(b, range(i, i + a.shape[ax]), ax) for i in range(2 * r + 1))
    return a.astype(np.float32)


def grow(a, d):
    """bilinear x d"""
    for ax in (0, 1):
        n = a.shape[ax]
        x = np.clip((np.arange(n * d) + .5) / d - .5, 0, n - 1)
        i = np.minimum(x.astype(int), n - 2); f = (x - i).astype(np.float32)
        s = [1, 1, 1]; s[ax] = -1; f = f.reshape(s)
        a = np.take(a, i, ax) * (1 - f) + np.take(a, i + 1, ax) * f
    return a


def play(scene):
    pygame.init()
    win = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Happy New Year 2027")
    t0 = pygame.time.get_ticks()
    while not any(e.type == pygame.QUIT for e in pygame.event.get()):
        t = (pygame.time.get_ticks() - t0) / 1000 % LENGTH
        win.blit(scene(t), (0, 0))
        pygame.display.flip()
    pygame.quit()
