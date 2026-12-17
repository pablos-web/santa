import os, sys, time, math, shutil
import subprocess, tempfile, wave
import numpy as np

TRUECOLOR = (os.environ.get("COLORTERM") in ("truecolor", "24bit")
             or os.environ.get("TERM_PROGRAM") != "Apple_Terminal")

RED, DRED, GOLD = (215, 35, 45), (135, 15, 30), (250, 195, 50)
WHITE, SKIN, BLACK = (245, 245, 250), (245, 180, 145), (30, 25, 35)
FUR, DFUR, TAN, GREEN = (175, 100, 50), (110, 60, 32), (225, 180, 125), (40, 165, 80)
COLORS = [GOLD, (255, 90, 190), (90, 220, 255), (110, 235, 125), (255, 90, 80)]


class Canvas:
    """Kanvas 160 x 90 satuan, otomatis diskalakan ke ukuran terminal."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.s = min(w / 160, h / 90)
        self.ox, self.oy = (w - 160 * self.s) / 2, h - 90 * self.s
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.x, self.y = (xx - self.ox) / self.s, (yy - self.oy) / self.s
        k = np.linspace(0, 1, h)[:, None, None]
        self.sky = np.repeat((1 - k) * np.array([5, 8, 25]) + k * np.array([30, 40, 85]), w, 1)
        self.img = self.sky.copy()

    def oval(self, cx, cy, rx, ry, col):
        self.img[((self.x - cx) / rx) ** 2 + ((self.y - cy) / ry) ** 2 <= 1] = col

    def poly(self, pts, col):
        inside = np.zeros((self.h, self.w), bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if y0 != y1:
                cross = (self.y >= min(y0, y1)) & (self.y < max(y0, y1))
                inside ^= cross & (self.x < x0 + (self.y - y0) * (x1 - x0) / (y1 - y0))
        self.img[inside] = col

    def line(self, x0, y0, x1, y1, col, thick=1.0):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((self.x - x0) * dx + (self.y - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
        r = max(thick / 2, 0.55 / self.s)
        self.img[np.hypot(self.x - x0 - t * dx, self.y - y0 - t * dy) <= r] = col

    def dot(self, x, y, col):
        px, py = int(self.ox + x * self.s), int(self.oy + y * self.s)
        if 0 <= px < self.w and 0 <= py < self.h:
            self.img[py, px] = col


def reindeer(c, x, y, t, phase):
    y += math.sin(t * 7 + phase) * 1.5
    sw = math.sin(t * 9 + phase) * 4
    for hx, d, col in ((-7, -1, DFUR), (7, 1, DFUR), (-5, -1, FUR), (5, 1, FUR)):
        k = sw if col == FUR else -sw
        kx, ky = x + hx + d * 3 + k * .5, y + 7
        c.line(x + hx, y + 2, kx, ky, col, 2.2)
        c.line(kx, ky, kx + d * 2 + k * .5, ky + 4, col, 1.4)
        c.dot(kx + d * 2 + k * .5, ky + 4.5, TAN)
    c.oval(x, y, 10, 4.8, FUR)
    c.oval(x + 1, y + 2.3, 7, 2, TAN)
    c.poly([(x - 9, y - 2), (x - 13, y - 6), (x - 8, y - 4)], TAN)
    c.poly([(x + 5, y - 2), (x + 10, y - 11), (x + 14, y - 9), (x + 10, y + 1)], FUR)
    c.oval(x + 14, y - 11, 4.5, 3, FUR)
    c.oval(x + 17.5, y - 10, 2.8, 2, TAN)
    c.oval(x + 19.8, y - 10.5, 1.3, 1.3, (255, 45, 45))
    c.dot(x + 14.5, y - 12, BLACK)
    c.poly([(x + 11, y - 12), (x + 8, y - 16), (x + 13, y - 14)], DFUR)
    for ax, ay, bx, by in ((13, -14, 11, -20), (11, -20, 13, -23), (12, -17, 8, -19),
                           (15, -14, 17, -20), (17, -20, 21, -21), (16, -17, 20, -17)):
        c.line(x + ax, y + ay, x + bx, y + by, TAN, 1.0)
    c.line(x + 6, y - 2, x + 12, y - 5, RED, 1.6)
    c.dot(x + 10, y - 2, GOLD)


def sleigh(c, x, y, t):
    y += math.sin(t * 3) * 1.5
    # karung dan kado
    c.oval(x - 15, y - 7, 8, 8, (120, 75, 40))
    c.poly([(x - 21, y - 17), (x - 15, y - 19), (x - 14, y - 12), (x - 20, y - 11)], GREEN)
    c.line(x - 18, y - 18, x - 17, y - 11, GOLD, 1.0)
    # badan Santa
    c.oval(x - 1, y - 7, 8, 9, RED)
    c.line(x - 8, y - 5, x + 7, y - 5, BLACK, 2.2)
    c.oval(x + 3, y - 5, 1.6, 1.4, GOLD)
    # kepala, janggut, topi
    c.oval(x + 1, y - 18, 4.5, 4.5, SKIN)
    c.oval(x + 2, y - 14.5, 5.5, 4, WHITE)
    c.oval(x + 4, y - 16.5, 3, 1, WHITE)
    c.oval(x + 5.3, y - 18, 1.2, 1, (235, 130, 120))
    c.dot(x + 3, y - 19.5, BLACK)
    flap = math.sin(t * 6) * 1.5
    c.poly([(x - 3, y - 21), (x + 5, y - 21), (x - 2, y - 28), (x - 10, y - 24 + flap)], RED)
    c.line(x - 3, y - 21, x + 5.5, y - 21, WHITE, 2.0)
    c.oval(x - 10, y - 23 + flap, 2.2, 2.2, WHITE)
    # lengan dan sarung tangan
    c.line(x + 2, y - 11, x + 11, y - 9, DRED, 3.5)
    c.oval(x + 12, y - 9, 2, 2, GREEN)
    # badan kereta
    c.poly([(x - 26, y - 11), (x - 21, y - 10), (x - 17, y - 4), (x + 9, y - 3), (x + 15, y - 9),
            (x + 20, y - 8), (x + 17, y + 5), (x + 10, y + 8), (x - 18, y + 8), (x - 24, y + 2)], RED)
    c.poly([(x - 20, y + 2), (x + 13, y + 2), (x + 9, y + 6), (x - 17, y + 6)], DRED)
    for ax, ay, bx, by in ((-26, -11, -21, -10), (-21, -10, -17, -4), (-17, -4, 9, -3),
                           (9, -3, 15, -9), (15, -9, 20, -8), (-20, 1, 14, 1)):
        c.line(x + ax, y + ay, x + bx, y + by, GOLD, 1.3)
    # rel luncur
    for ax, ay, bx, by in ((-12, 8, -14, 13), (8, 8, 10, 13), (-24, 13, 17, 13),
                           (17, 13, 23, 10), (23, 10, 23, 6), (23, 6, 20, 6)):
        c.line(x + ax, y + ay, x + bx, y + by, GOLD, 1.5)
    return x + 12, y - 9


def draw(c, t, stars, snow):
    c.img[:] = c.sky
    W, H = c.w, c.h
    for u, v, p in stars:
        if math.sin(t * 3 + p) > -0.3:
            c.img[int(v * H * .75), int(u * W)] = (190, 200, 240)
    # bulan
    c.oval(20, 17, 11, 11, (250, 240, 200))
    for mx, my, r in ((16, 14, 2.5), (24, 20, 3), (22, 11, 1.5)):
        c.oval(mx, my, r, r, (225, 212, 170))
    # kembang api
    for i in range(2):
        n, age = divmod(t + i * 1.4, 2.8)
        if age < 1.8:
            fx, fy = 40 + (n * 47 + i * 61) % 105, 12 + (n * 13 + i * 9) % 20
            col = np.array(COLORS[int(n + i * 2) % len(COLORS)]) * (1 - age / 2)
            for k in range(20):
                for tail in (1.0, .86, .72):
                    r = 16 * (1 - math.exp(-2.5 * age)) * tail * (1 if k % 2 else .65)
                    a = k * math.tau / 20
                    c.dot(fx + math.cos(a) * r, fy + math.sin(a) * r + 2 * age * age, col * tail)
    # bukit salju dua lapis
    for base, amp, speed, edge, fill in ((76, 5, 6, (120, 140, 190), (60, 75, 125)),
                                         (83, 3, 14, (240, 245, 255), (150, 170, 215))):
        xx = c.x + t * speed
        top = base - amp * np.sin(xx * .07) - amp * .5 * np.cos(xx * .17 + base)
        c.img[c.y >= top] = fill
        c.img[(c.y >= top) & (c.y < top + 1.8)] = edge
    # tali kekang, rusa, kereta
    hx, hy = 70, 46 + math.sin(t * 3) * 1.5
    for x, y, ph in ((106, 45, 1.8), (135, 40, 0)):
        c.line(hx, hy, x + 9, y - 3 + math.sin(t * 7 + ph) * 1.5, GOLD, .7)
    reindeer(c, 106, 45, t, 1.8)
    reindeer(c, 135, 40, t, 0)
    sleigh(c, 58, 55, t)
    # kado jatuh
    for i in range(3):
        n, age = divmod(t + i * .8, 2.4)
        gx, gy = 36 - age * 9, 56 + age * 5 + age * age * 4
        col = COLORS[int(n + i) % len(COLORS)]
        c.poly([(gx - 2, gy - 2), (gx + 2, gy - 2), (gx + 2, gy + 2), (gx - 2, gy + 2)], col)
        c.line(gx, gy - 2, gx, gy + 2, WHITE, .7)
        c.line(gx - 2, gy, gx + 2, gy, WHITE, .7)
    # salju turun
    for u, v, p in snow:
        px = int((u * W + math.sin(t + p) * 3 - t * 4) % W)
        py = int((v * H + t * (4 + p)) % H)
        c.img[py, px] = WHITE


def to_index(img):
    """Ubah gambar RGB jadi kode warna (truecolor atau 256 warna)."""
    d = np.clip(img, 0, 255).astype(np.int32)
    if TRUECOLOR:
        return (d[..., 0] << 16) | (d[..., 1] << 8) | d[..., 2]
    levels = np.array([0, 95, 135, 175, 215, 255])
    q = np.abs(d[..., None] - levels).argmin(-1)
    cube = 16 + 36 * q[..., 0] + 6 * q[..., 1] + q[..., 2]
    gi = np.clip((d.mean(-1) - 8 + 5) // 10, 0, 23).astype(np.int32)
    cube_err = ((levels[q] - d) ** 2).sum(-1)
    gray_err = (((8 + 10 * gi)[..., None] - d) ** 2).sum(-1)
    return np.where(gray_err < cube_err, 232 + gi, cube)


def esc(v, layer):
    if TRUECOLOR:
        return f"\033[{layer};2;{v >> 16};{(v >> 8) & 255};{v & 255}m"
    return f"\033[{layer};5;{v}m"


def render(img, prev):
    """Hanya kirim sel yang berubah, supaya gerakannya mulus."""
    ix = to_index(img)
    top, bot = ix[0::2], ix[1::2]
    if prev is None:
        changed = np.ones(top.shape, bool)
    else:
        changed = (top != prev[0]) | (bot != prev[1])
    out, cursor, fg, bg = [], None, None, None
    rows, cols = np.nonzero(changed)
    for r, col, t, b in zip(rows.tolist(), cols.tolist(), top[changed].tolist(), bot[changed].tolist()):
        if cursor != (r, col):
            out.append(f"\033[{r + 1};{col + 1}H")
        if b != bg:
            out.append(esc(b, 48)); bg = b
        if t == b:
            out.append(" ")  # blok penuh tanpa garis celah
        else:
            if t != fg:
                out.append(esc(t, 38)); fg = t
            out.append("\u2580")
        cursor = (r, col + 1)
    return "".join(out) + "\033[0m", (top, bot)


def make_music():
    """Buat lagu Jingle Bells + gemerincing lonceng jadi file WAV."""
    sr, beat = 22050, 0.27
    f = {"C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23, "G": 392.0}
    song = ("E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 "
            "F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 E1 D1 D1 E1 D2 G2 "
            "E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 "
            "F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 G1 G1 F1 D1 C4")
    rng = np.random.default_rng(1)
    parts = []
    for note in song.split():
        t = np.arange(int(sr * beat * float(note[1:]))) / sr
        hz = f[note[0]] * 2
        tone = sum(a * np.sin(math.tau * hz * k * t) for k, a in ((1, 1), (2, .4), (3, .15)))
        env = np.minimum(t * 200, 1) * np.exp(-3 * t) * np.minimum((t[-1] - t) * 60, 1)
        parts.append(tone * env * 0.3)
    x = np.concatenate(parts)
    step = int(sr * beat)
    n = np.arange(int(sr * .12)) / sr
    for i in range(0, len(x) - len(n), step):  # lonceng kereta tiap ketukan
        noise = np.diff(rng.standard_normal(len(n) + 1))
        ring = np.sin(math.tau * 5200 * n) + np.sin(math.tau * 6700 * n)
        x[i:i + len(n)] += (noise * .5 + ring) * np.exp(-35 * n) * .06
    path = os.path.join(tempfile.gettempdir(), "santa_jingle.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32000).astype("<i2").tobytes())
    return path


def main():
    rng = np.random.default_rng(7)
    stars, snow = rng.random((90, 3)) * (1, 1, 6), rng.random((70, 3)) * (1, 1, 6)
    size, t0 = None, time.perf_counter()
    sys.stdout.write("\033[8;50;160t\033[?1049h\033[?25l")  # perbesar jendela
    sys.stdout.flush()
    time.sleep(0.3)
    prev = None
    player = shutil.which("afplay")
    music = make_music() if player else None
    song = None
    try:
        while True:
            if music and (song is None or song.poll() is not None):  # ulangi lagu
                song = subprocess.Popen([player, music])
            start = time.perf_counter()
            s = shutil.get_terminal_size()
            new = (max(s.columns, 40), max(s.lines, 12) * 2)
            if new != size:
                size, c, prev = new, Canvas(*new), None
                if not TRUECOLOR:
                    c.sky[:] = (0, 0, 95)  # langit polos, tanpa belang
                sys.stdout.write("\033[2J")
            draw(c, start - t0, stars, snow)
            frame, prev = render(c.img, prev)
            sys.stdout.write("\033[?2026h" + frame + "\033[?2026l")
            sys.stdout.flush()
            time.sleep(max(0, 1 / 30 - (time.perf_counter() - start)))
    except KeyboardInterrupt:
        pass
    finally:
        if song:
            song.terminate()
        sys.stdout.write("\033[0m\033[?25h\033[?1049l")


if __name__ == "__main__":
    main()
