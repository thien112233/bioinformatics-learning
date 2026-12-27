"""The 4 cities. Usage: python cities.py <city> <day|night> <out.png> [width] [samples]"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import *

GREEN = ['leaf#4F8A35', 'leaf#6BA23E', 'leaf#3F7A3A', 'leaf#86AE45']
PINE = ['leaf#2F6B45', 'leaf#3D7A4A', 'leaf#2A5E48']


def street_life(cars, scoot=()):
    for c in cars: car(*c)
    for x, y, a in scoot: scooter(x, y, a, kit.rnd.choice(['#D9342B', '#2B6CB0', '#F2F0EA', '#2FA58A', '#F0B429', '#30363C']))


CARS = [(0.8, 4.78, 'x', '#F2F0EA'), (2.4, 5.42, 'x', '#F6B818'), (4.78, 1.3, 'y', '#2E7F9E'), (5.42, 2.8, 'y', '#F6B818'), (7.2, 4.78, 'x', '#F6B818'), (5.42, 7.0, 'y', '#F2F0EA'), (4.78, 8.7, 'y', '#F6B818')]


def corner_lamps():
    for x, y, a in ((4.25, 4.25, (1, 0)), (5.95, 4.25, (-1, 0)), (4.25, 5.95, (1, 0)), (5.95, 5.95, (-1, 0)), (1.2, 5.95, (0, -1)), (8.6, 4.25, (0, 1)), (4.25, 1.2, (1, 0)), (5.95, 8.6, (-1, 0))):
        lamp(x, y, a)


def shophouse(x, y, w, d, h, wall, roof, floors, seed_sign, aw):
    box(x, y, w, d, h, wall, 0, 'card#E9E1D3')
    f0 = 0.42
    slab_on('L', y + d, x + 0.07, 0.03, x + w - 0.07, f0 - 0.08, 0.02, 'lit#4A6A80')
    windows(x, y, w, d, f0 + 0.03, h - f0 - 0.05, floors, 2, 2)
    awning('L', y + d, x + 0.03, w - 0.06, f0 + 0.02, aw)
    sign('L', y + d, x + w * 0.42, f0 + 0.1, 0.11, h - f0 - 0.25, seed_sign, 0.13)
    gable(x, y, w, d, h, 0.26, roof, wall)


def opera(x, y, w, d, h):
    """The opera house: hour-glass openings between curved walls, and a waved roof with round wells."""
    wall = 'card#EFE8DA'
    box(x + 0.12, y + 0.12, w - 0.24, d - 0.24, h - 0.1, 'lit#3F7C94')
    for z in (h * 0.36, h * 0.68):
        box(x + 0.1, y + 0.1, w - 0.2, d - 0.2, 0.035, 'card#D9E3E2', z)

    def gap(i, t, s, ln, n):
        """The opening right of pier i at the height t: its 2 edges. It is widest in the middle and swings a little."""
        w = ln / n; o = w * 0.5 * max(0.0, 0.62 - 0.75 * abs(2 * t - 1) ** 2.4)
        m = s + w * (i + 0.5) + 0.07 * math.sin(t * math.pi * 1.6 + i * 1.3) * (1 - abs(2 * t - 1))
        return m - o, m + o
    for side, at, s, ln, n in (('L', y + d, x, w, 5), ('R', x + w, y, d, 5)):
        P = (lambda u, o, z: (u, at + o, z)) if side == 'L' else (lambda u, o, z: (at + o, u, z))
        for i in range(n + 1):
            edge = lambda t: (gap(i - 1, t, s, ln, n)[1] if i else s, gap(i, t, s, ln, n)[0] if i < n else s + ln)
            for k in range(24):
                t0, t1 = k / 24, (k + 1) / 24
                (a0, b0), (a1, b1), z0, z1 = edge(t0), edge(t1), t0 * h, t1 * h
                face(wall, P(a0, 0, z0), P(b0, 0, z0), P(b1, 0, z1), P(a1, 0, z1))
                # the outer edge of a corner pier lies in the other wall, so it has no side of its own
                if i > 0: face(wall, P(a0, 0, z0), P(a1, 0, z1), P(a1, -0.13, z1), P(a0, -0.13, z0))
                if i < n: face(wall, P(b0, 0, z0), P(b1, 0, z1), P(b1, -0.13, z1), P(b0, -0.13, z0))
    wells = [(x + w * 0.38, y + d * 0.36, 0.5), (x + w * 0.7, y + d * 0.74, 0.32), (x + w * 0.8, y + d * 0.24, 0.24), (x + w * 0.24, y + d * 0.8, 0.24)]
    n = 72

    def roof(u, v):
        px, py = x + w * u, y + d * v
        e = min(u, v, 1 - u, 1 - v)
        z = h + 0.27 + 0.11 * math.sin(u * 7.5 + 0.6) * math.cos(v * 6.5) + 0.07 * math.sin((u + v) * 9)
        z += 0.10 * (1 - min(1, e / 0.12)) * math.sin((u * 5 + v * 5) * 2.4)
        for cx, cy, r in wells:
            q = math.hypot(px - cx, py - cy) / r
            if q < 1.5: z += 0.12 * max(0, 1 - abs(q - 1.12) / 0.4)
            if q < 1: z -= 0.42 * min(1, (1 - q) / 0.22)
        return (px, py, z)
    for i in range(n):
        for j in range(n):
            face(wall, roof(i / n, j / n), roof((i + 1) / n, j / n), roof((i + 1) / n, (j + 1) / n), roof(i / n, (j + 1) / n))
    for i in range(n):
        for a, b in ((roof(i / n, 1), roof((i + 1) / n, 1)), (roof(1, i / n), roof(1, (i + 1) / n))):
            face(wall, a, b, (b[0], b[1], h), (a[0], a[1], h))
    for cx, cy, r in wells[:2]:
        cyl(cx, cy, r * 0.8, 0.02, 'water#3FA7C4', h - 0.12)
    for cx, cy, r in wells[2:]:
        cyl(cx, cy, r * 0.8, 0.05, 'grass#7DAA45', h - 0.14)


def chapel(cx, y0, y1, z, H):
    """The tent chapel: 2 curved leaves with a lattice, glass between them."""
    half = lambda t: 1.0 * (1 - t) ** 1.75 + 0.055
    m, dark, N, R = 'card#E9CF96', 'card#B98F4E', 12, 14
    yy = lambda j, t: y0 - 0.12 * t + (y1 - y0 + 0.24 * t) * j / N
    for s in (-1, 1):
        for k in range(R):
            t0, t1 = k / R, (k + 1) / R
            for j in range(N):
                a, b, c, d = [(cx + s * half(t), yy(q, t), z + H * t) for t, q in ((t0, j), (t0, j + 1), (t1, j + 1), (t1, j))]
                mid = [sum(p[i] for p in (a, b, c, d)) / 4 for i in range(3)]
                inner = [tuple(p[i] + (mid[i] - p[i]) * 0.34 - (s * 0.05 if i == 0 else 0) for i in range(3)) for p in (a, b, c, d)]
                for p, q, r2, s2 in ((a, b, inner[1], inner[0]), (b, c, inner[2], inner[1]), (c, d, inner[3], inner[2]), (d, a, inner[0], inner[3])): face(m, p, q, r2, s2)
                face(dark, *inner)
        ends = [(cx + s * half(k / R), yy(N, k / R), z + H * k / R) for k in range(R + 1)]
        ins = [(p[0] - s * 0.09, p[1], p[2]) for p in ends]
        for k in range(R): face(m, ends[k], ends[k + 1], ins[k + 1], ins[k])
    for k in range(R):
        t0, t1 = k / R, (k + 1) / R
        g = lambda t, s: (cx + s * max(0.01, half(t) - 0.08), yy(N, t) - 0.07, z + H * t)
        face('lit#4E93A8', g(t0, -1), g(t0, 1), g(t1, 1), g(t1, -1))
    for t in (0.14, 0.28, 0.42, 0.58):
        rod((cx - half(t) + 0.06, y1 + 0.02, z + H * t), (cx + half(t) - 0.06, y1 + 0.02, z + H * t), 0.016, m)
    rod((cx, y1 + 0.02, z), (cx, y1 + 0.06, z + H * 0.8), 0.016, m)
    door('L', y1 - 0.02, cx - 0.16, 0.32, 0.4, z=z)


def tower(x, y, w, d, h, wall, floors, n, balcony=True, trim='card#F4EDE0'):
    box(x, y, w, d, h, wall)
    windows(x, y, w, d, 0.4, h - 0.5, floors, n, trim=trim, fill=(0.6, 0.6))
    slab_on('L', y + d, x + 0.1, 0.03, x + w - 0.1, 0.32, 0.02, 'lit#4A6A80'); slab_on('R', x + w, y + 0.1, 0.03, y + d - 0.1, 0.32, 0.02, 'lit#4A6A80')
    fh = (h - 0.5) / floors
    if balcony:
        for i in range(floors):
            z = 0.4 + fh * i + 0.02
            for j in (0, n - 1):
                a = x + w * j / n + 0.05
                box(a, y + d, w / n - 0.1, 0.1, 0.09, trim, z)
    rooftop(x, y, w, d, h)


def pavilion(x, y, z, r, roof, tiers=1, rib='plain#E8C35A'):
    cyl(x, y, r * 1.12, 0.08, 'stone#D9D0BC', z)
    z += 0.08
    for px, py in ngon(x, y, r * 0.78, 6, 0.26): cyl(px, py, 0.034, 0.52, 'gloss#B8322A', z, 12)
    for a, b in zip(ngon(x, y, r * 0.78, 6, 0.26), ngon(x, y, r * 0.78, 6, 0.26)[1:] + ngon(x, y, r * 0.78, 6, 0.26)[:1]):
        rod((*a, z + 0.48), (*b, z + 0.48), 0.03, 'plain#2F7F6A'); rod((*a, z + 0.13), (*b, z + 0.13), 0.014, 'gloss#B8322A')
    for t in range(tiers):
        k = 1 - 0.36 * t
        flared_roof(x, y, r * 1.3 * k, 0.42 * (1 if t == tiers - 1 else 0.6), roof, z + 0.5 + 0.32 * t, 6, 0.13 * k, r * 0.5 if t < tiers - 1 else 0, 0.26, rib)
        if t < tiers - 1: cyl(x, y, r * 0.55, 0.26, 'plain#C93A2C', z + 0.62 + 0.32 * t, 6, turn=0.26)
    top = z + 0.9 + 0.32 * (tiers - 1)
    turned(x, y, [(0.03, top), (0.05, top + 0.05), (0.02, top + 0.09), (0.0, top + 0.16)], 'gloss#E8C35A', 12)
    if kit.NIGHT: glow(x, y, z + 0.4, 3)


def bridge(x0, x1, y, w, rise, z=0.05, m='stone#DCD3C0', rail=None, n=16):
    zz = lambda t: z + rise * math.sin(math.pi * t)
    for i in range(n):
        a, b = i / n, (i + 1) / n; xa, xb = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
        pts = [(xa, zz(a)), (xb, zz(b)), (xb, zz(b) - 0.1), (xa, zz(a) - 0.1)]
        face(m, *[(p, y, q) for p, q in pts]); face(m, *[(p, y + w, q) for p, q in pts])
        for k in (0, 1): face(m, (pts[k * 2][0], y, pts[k * 2][1]), (pts[k * 2 + 1][0], y, pts[k * 2 + 1][1]), (pts[k * 2 + 1][0], y + w, pts[k * 2 + 1][1]), (pts[k * 2][0], y + w, pts[k * 2][1]))
        for yy in (y + 0.02, y + w - 0.02):
            rod((xa, yy, zz(a) + 0.13), (xb, yy, zz(b) + 0.13), 0.016, rail or m)
            rod((xa, yy, zz(a)), (xa, yy, zz(a) + 0.14), 0.016, rail or m)


def taichung():
    ground(); corner_lamps()
    street_life(CARS + [(8.7, 5.42, 'x', '#3E8F6B', 'bus')])
    # Back: the chapel on its green hill
    n = 40
    hill = lambda x, y: 0.02 + 0.5 * math.exp(-(((x - 2.2) / 1.55) ** 4 + ((y - 2.1) / 1.55) ** 4))
    g = lambda i, j: (0.08 + 4.25 * i / n, 0.08 + 4.25 * j / n)
    for i in range(n):
        for j in range(n): face('grass#7FAE45', *[(*g(*q), hill(*g(*q))) for q in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
    chapel(2.15, 1.15, 3.15, 0.42, 2.9)
    for i in range(7): box(2.0, 3.25 + i * 0.14, 0.34, 0.15, 0.05, 'stone#D9D0BC', hill(2.15, 3.3 + i * 0.14) - 0.02)
    near = lambda x, y: not (0.95 < x < 3.35 and 0.9 < y < 3.3) and abs(x - 2.17) > 0.22
    for i in range(900):
        x, y = kit.rnd.uniform(0.1, 4.3), kit.rnd.uniform(0.1, 4.3)
        if near(x, y): meadow(x - 0.06, y - 0.06, x + 0.06, y + 0.06, 1, z=hill(x, y))
    trees([(0.4, 0.4, 1.2), (0.35, 1.3, 1.1), (1.2, 0.35, 1.15), (2.2, 0.35), (3.2, 0.4, 1.1), (4, 0.45), (0.35, 2.2, 1.1), (0.4, 3.2), (0.5, 4.0), (1.2, 3.95, 0.9), (4, 1.4, 0.9), (4.02, 2.3), (3.95, 3.2, 0.9), (3.3, 3.95, 0.95), (4.0, 4.0, 0.8)], GREEN + ['leaf#E88FB0'])
    trees([(0.7, 0.9, 1.3), (0.8, 1.9, 1.1), (1.75, 0.6, 1.2), (3.7, 0.85, 1.1), (0.85, 2.8, 1)], PINE, kind='pine')
    # Left: the opera house and its plaza
    patch(0.07, 5.87, 4.33, 9.93, 'pave#DCD2BF')
    opera(0.75, 6.1, 2.6, 2.55, 1.85)
    for cx, cy, r in ((3.8, 7.6, 0.33), (1.9, 9.35, 0.36)):
        turned(cx, cy, [(r + 0.07, 0), (r + 0.07, 0.09), (r, 0.09), (r - 0.01, 0.05)], 'stone#E9E1CF', 40); cyl(cx, cy, r, 0.015, 'water#4FB3CF', 0.055, 40)
        for a in range(7): rod((cx + r * 0.55 * math.cos(a * 0.9), cy + r * 0.55 * math.sin(a * 0.9), 0.05), (cx + r * 0.4 * math.cos(a * 0.9), cy + r * 0.4 * math.sin(a * 0.9), 0.24), 0.008, 'gloss#F4FBFF')
    people([(3.7, 8.4), (3.9, 8.55), (3.5, 9.1), (2.9, 9.3), (3.1, 9.45), (1.0, 9.2), (3.95, 6.7), (3.75, 6.4), (2.6, 8.95), (4.0, 9.4)])
    box(0.12, 5.95, 0.5, 3.9, 0.03, 'grass#7DAA45', 0.01); meadow(0.12, 5.95, 0.6, 9.85, 160, z=0.03)
    trees([(0.36, 6.2), (0.36, 7.0, 0.9), (0.36, 7.8), (0.36, 8.6, 0.9), (0.38, 9.4)], GREEN)
    trees([(4.05, 9.75, 0.6), (3.2, 9.8, 0.6), (1.1, 9.78, 0.55)], ['leaf#E88FB0', 'leaf#86AE45'])
    # Right: towers, night market, shop houses
    patch(5.87, 0.07, 9.93, 4.33, 'pave#D6CCBB')
    tower(6.15, 0.35, 1.35, 1.25, 3.7, 'card#E3A98A', 8, 4); tower(8.2, 0.35, 1.4, 1.25, 3.0, 'card#A9C6D0', 7, 4)
    for i in range(5): stall(6.1 + i * 0.75, 1.98, [['card#D9452F', 'card#FFF4DC'], ['card#F0A92B', 'card#FFF4DC'], ['card#2F8F86', 'card#FFF4DC']][i % 3])
    for i in range(16):      # strings of lanterns over the market
        x = 6.05 + i * 0.25; put(proto('lan', lambda: join([(ico(0.05, 2, 0, 1, 1, 0.85), Matrix(), 0)], 'lan', ['lamp#E8442F'])), x, 2.62, 0.75 - 0.07 * math.sin((i % 5) / 4 * math.pi), 1)
    people([(6.3, 2.66), (6.9, 2.72), (7.5, 2.65), (8.1, 2.75), (8.7, 2.68), (9.3, 2.72), (9.7, 2.6)])
    H = [(6.0, 1.45, 'brick#D98A5C', 'tile#C2553C', 'card#D9452F'), (6.8, 1.2, 'card#F0CE7A', 'tile#7F9C7A', 'card#2F6FB4'), (7.6, 1.55, 'card#8FC4B4', 'tile#C2553C', 'card#F0A92B'), (8.4, 1.15, 'card#EBA39A', 'tile#8A6A5A', 'card#2F8F86'), (9.2, 1.4, 'card#F1E3C2', 'tile#C2553C', 'card#D9452F')]
    for i, (x, h, w, r, s) in enumerate(H): shophouse(x, 3.0, 0.74, 0.95, h, w, r, 2, s, [['card#D9452F', 'card#FFF4DC'], ['card#2F8F86', 'card#FFF4DC'], ['card#F0A92B', 'card#FFF4DC']][i % 3])
    for i in range(20): scooter(6.15 + i * 0.185, 4.52, 'y', ['#D9342B', '#2B6CB0', '#F2F0EA', '#2FA58A', '#F0B429', '#30363C'][i * 5 % 6])
    people([(6.4, 4.2), (7.3, 4.22), (8.2, 4.2), (9.3, 4.2)])
    # Front: the lake pavilion
    inside = pond(1.45, 7.95, 7.9, 0.1)
    meadow(5.9, 5.9, 9.9, 9.9, 1500, lambda x, y: not inside(x, y, 0.02) and not (6 < x < 9.9 and 7.72 < y < 8.12))
    bridge(6.3, 7.45, 7.78, 0.3, 0.22); bridge(8.45, 9.6, 7.78, 0.3, 0.22)
    pavilion(7.95, 7.93, 0.03, 0.55, 'tile#D2503A', 2)
    boat(7.4, 8.8, 0.5, '#B5653A', '#F0D9A8', 0.04); boat(8.7, 7.1, 0.45, '#3E7FA8', '#F0D9A8', 0.04)
    trees([(6.2, 6.2, 1.1), (7.0, 6.1), (7.9, 6.12, 0.9), (8.8, 6.1), (9.6, 6.2, 1.1), (6.1, 7.1), (6.15, 8.7), (6.3, 9.6, 1.1), (9.7, 7.1, 0.9), (9.65, 8.8, 0.9)], GREEN + ['leaf#E88FB0'])
    trees([(7.3, 9.7, 0.65), (8.6, 9.72, 0.6), (9.6, 9.6, 0.7)], ['leaf#E88FB0', 'leaf#6BA23E'])
    people([(6.9, 7.9), (9.2, 7.95)], 0.2); people([(6.6, 9.3), (8.1, 9.7), (9.3, 9.3)])


def taipei101(cx, cy):
    g, rib = 'glass#4FA79A', 'metal#9CCFC2'
    sq = lambda a, z: [(cx - a, cy - a, z), (cx + a, cy - a, z), (cx + a, cy + a, z), (cx - a, cy + a, z)]
    loft('lit#3E8F86', [sq(0.72, 0), sq(0.5, 1.25)])
    for i in range(9):
        t = i / 9; a = 0.72 - 0.22 * t + 0.008; z = 0.05 + 1.2 * t
        loft(rib, [sq(a, z), sq(a, z + 0.022)])
    z, H = 1.25, 0.43
    for i in range(8):
        loft('lit#3E8F86' if i % 2 else 'lit#4A9C90', [sq(0.40, z), sq(0.52, z + H - 0.05)])
        for k in range(4):
            q = k / 4; loft(rib, [sq(0.405 + 0.12 * q, z + (H - 0.05) * q), sq(0.41 + 0.12 * q, z + (H - 0.05) * q + 0.02)])
        for sgn in (-0.33, 0, 0.33):       # upright ribs
            rod((cx + sgn * 0.8, cy + 0.41, z), (cx + sgn, cy + 0.53, z + H - 0.05), 0.012, rib); rod((cx + 0.41, cy + sgn * 0.8, z), (cx + 0.53, cy + sgn, z + H - 0.05), 0.012, rib)
        loft(rib, [sq(0.55, z + H - 0.05), sq(0.55, z + H - 0.01), sq(0.4, z + H)])
        rod((cx, cy + 0.545, z + H - 0.09), (cx, cy + 0.575, z + H - 0.09), 0.06, 'gloss#E8C35A', 16); rod((cx + 0.545, cy, z + H - 0.09), (cx + 0.575, cy, z + H - 0.09), 0.06, 'gloss#E8C35A', 16)
        z += H
    loft(g, [sq(0.33, z), sq(0.3, z + 0.2)]); loft(rib, [sq(0.34, z + 0.2), sq(0.34, z + 0.23)]); loft(g, [sq(0.2, z + 0.23), sq(0.16, z + 0.42)])
    turned(cx, cy, [(0.07, z + 0.42), (0.05, z + 0.6), (0.03, z + 0.62), (0.02, z + 0.95), (0, z + 1.05)], 'metal#DDE6E4', 14)


def memorial(cx, cy):
    w, blue = 'card#F6F2EA', 'tile#2B5FA8'
    for i, a in enumerate((1.45, 1.22, 1.0)): box(cx - a, cy - a, 2 * a, 2 * a, 0.17, 'stone#D8D0C0' if i == 0 else 'stone#E4DDCE', 0.17 * i)
    for i in range(10): box(cx + 1.0 + 0.055 * i, cy - 0.3, 0.06, 0.6, 0.51 - 0.05 * i, 'stone#E6DFD0')
    z = 0.51; a = 0.74
    box(cx - a, cy - a, 2 * a, 2 * a, 1.0, w, z)
    for side, at, c in (('L', cy + a, cx), ('R', cx + a, cy)):
        slab_on(side, at, c - 0.17, z, c + 0.17, z + 0.72, 0.02, 'plank#8C3B2A')
        for k in (-0.62, -0.38, 0.32, 0.56): slab_on(side, at, c + k, z + 0.08, c + k + 0.07, z + 0.86, 0.03, 'card#E4DDCD')
        slab_on(side, at, c - a, z + 0.88, c + a, z + 1.0, 0.03, 'plain#D8B65A')
    flared_roof(cx, cy, 1.24, 0.42, blue, z + 1.02, 8, 0.13, 0.66, math.pi / 8, 'plain#274E88')
    cyl(cx, cy, 0.66, 0.24, w, z + 1.4, 8, turn=math.pi / 8)
    flared_roof(cx, cy, 0.95, 0.85, blue, z + 1.62, 8, 0.12, 0.0, math.pi / 8, 'plain#274E88')
    turned(cx, cy, [(0.05, z + 2.42), (0.07, z + 2.5), (0.03, z + 2.56), (0, z + 2.68)], 'gloss#E8C35A', 14)


def taipei():
    ground(); corner_lamps()
    street_life(CARS + [(8.75, 5.42, 'x', '#2F6FB4', 'bus')])
    # Back: the tower
    patch(0.07, 0.07, 4.33, 4.33, 'pave#D9D3C6')
    box(0.75, 2.35, 1.5, 1.3, 0.75, 'card#D9C7A6'); windows(0.75, 2.35, 1.5, 1.3, 0.08, 0.62, 2, 6, 5); rooftop(0.75, 2.35, 1.5, 1.3, 0.75, False)
    taipei101(2.85, 1.85)
    box(0.1, 0.1, 4.2, 0.55, 0.03, 'grass#7DAA45', 0.01); box(0.1, 0.65, 0.5, 3.6, 0.03, 'grass#7DAA45', 0.01)
    meadow(0.1, 0.1, 4.3, 0.65, 240, z=0.03); meadow(0.1, 0.65, 0.6, 4.25, 200, z=0.03)
    trees([(0.4, 0.4, 1.2), (1.2, 0.35, 1.1), (2.0, 0.38), (3.0, 0.35, 1.1), (3.9, 0.4), (0.35, 1.2, 1.1), (0.35, 2.0), (0.36, 2.9, 1.05), (0.36, 3.8)], GREEN)
    trees([(1.1, 4.0, 0.7), (2.0, 4.02, 0.7), (2.9, 4.0, 0.7), (4.0, 3.3, 0.7), (4.02, 2.4, 0.7), (4.0, 1.4, 0.75)], ['leaf#6BA23E', 'leaf#E88FB0'])
    people([(2.6, 3.4), (3.0, 3.6), (3.6, 3.0), (3.7, 3.8), (2.4, 3.9), (3.3, 4.1)])
    # Left: the memorial hall and its garden
    patch(0.07, 5.87, 4.33, 9.93, 'pave#D6CCBA'); memorial(1.95, 7.45)
    for a in ((0.1, 9.3, 1.6, 0.58), (2.3, 9.3, 1.9, 0.58), (0.1, 5.95, 0.36, 3.2)):
        box(*a, 0.03, 'grass#7DAA45', 0.01); meadow(a[0], a[1], a[0] + a[2], a[1] + a[3], int(420 * a[2] * a[3]), flowers=('plain#D9342B', 'plain#F2607A', 'plain#FFD23F'), z=0.03)
    trees([(0.28, 6.2, 0.9), (0.28, 7.1, 0.85), (0.28, 8.0, 0.9), (0.3, 8.8, 0.85), (0.4, 9.6, 0.9), (1.2, 9.6, 0.75), (2.7, 9.6, 0.75), (3.5, 9.62, 0.7), (4.05, 9.6, 0.6)], GREEN + ['leaf#E88FB0'])
    people([(3.8, 7.3), (3.9, 7.6), (3.7, 8.5), (3.9, 6.5), (2.0, 9.5), (2.0, 9.15), (3.4, 9.1), (4.0, 8.9)])
    # Right: flats, a night market, old houses
    patch(5.87, 0.07, 9.93, 4.33, 'pave#D6CCBB')
    tower(6.1, 0.35, 1.2, 1.25, 2.6, 'card#E8B27A', 6, 4); tower(7.55, 0.35, 0.95, 1.15, 1.9, 'card#EBDDB4', 4, 3); tower(8.7, 0.35, 1.05, 1.25, 3.0, 'card#9DB7D6', 7, 3)
    for i in range(5): stall(6.1 + i * 0.75, 1.98, [['card#2F6FB4', 'card#FFF4DC'], ['card#D9452F', 'card#FFF4DC'], ['card#F0A92B', 'card#FFF4DC']][i % 3])
    people([(6.3, 2.66), (6.9, 2.72), (7.5, 2.65), (8.1, 2.75), (8.7, 2.68), (9.3, 2.72)])
    H = [(6.0, 1.5, 'brick#C9694A', 'tile#6E7A86', 'card#F0A92B'), (6.8, 1.25, 'card#F3E2B8', 'tile#4F8F76', 'card#D9452F'), (7.6, 1.6, 'brick#D98A5C', 'tile#C2553C', 'card#2F6FB4'), (8.4, 1.2, 'card#A8CFC6', 'tile#6E7A86', 'card#D9452F'), (9.2, 1.45, 'card#EBA39A', 'tile#4F8F76', 'card#F0A92B')]
    for i, (x, h, w, r, s) in enumerate(H): shophouse(x, 3.0, 0.74, 0.95, h, w, r, 2, s, [['card#2F6FB4', 'card#FFF4DC'], ['card#D9452F', 'card#FFF4DC'], ['card#F0A92B', 'card#FFF4DC']][i % 3])
    for i in range(18): scooter(6.15 + i * 0.185, 4.52, 'y', ['#D9342B', '#2B6CB0', '#F2F0EA', '#2FA58A', '#F0B429', '#30363C'][i * 5 % 6])
    people([(6.4, 4.2), (7.3, 4.22), (8.2, 4.2), (9.3, 4.2)])
    # Front: the park, its pavilion and the raised metro
    inside = pond(1.2, 8.1, 8.35, 0.1)
    meadow(5.9, 5.9, 9.9, 9.9, 1500, lambda x, y: not inside(x, y, 0.02))
    bridge(6.7, 7.65, 8.25, 0.28, 0.18); pavilion(8.1, 8.38, 0.03, 0.5, 'tile#3E9A6B', 2)
    boat(8.75, 7.75, 0.42, '#D9452F', '#F6EAD0', 0.04)
    for x in (6.2, 7.5, 8.8, 9.75):
        cyl(x, 6.42, 0.085, 0.86, 'card#CFCCC4', 0, 18); box(x - 0.1, 6.2, 0.2, 0.44, 0.09, 'card#CFCCC4', 0.84)
    box(5.8, 6.2, 4.2, 0.44, 0.09, 'card#E3E0D8', 0.93); box(5.8, 6.2, 4.2, 0.03, 0.1, 'card#CFCCC4', 1.02); box(5.8, 6.61, 4.2, 0.03, 0.07, 'card#CFCCC4', 1.02)
    for i in range(4):
        x = 6.3 + i * 0.76; box(x, 6.27, 0.72, 0.29, 0.33, 'gloss#F4F5F3', 1.05); box(x + 0.02, 6.262, 0.68, 0.306, 0.12, 'lit#2C4256', 1.19); box(x, 6.266, 0.72, 0.298, 0.035, 'gloss#2F6FB4', 1.1)
    trees([(6.2, 7.1, 1.05), (7.1, 7.05, 0.9), (9.6, 7.2), (6.15, 7.9), (6.2, 8.8), (6.3, 9.6, 1.1), (9.7, 8.2, 0.9), (8.6, 7.05, 0.75)], GREEN + ['leaf#E88FB0'])
    trees([(7.3, 9.72, 0.65), (8.6, 9.74, 0.6), (9.6, 9.6, 0.7)], ['leaf#E88FB0', 'leaf#6BA23E'])
    people([(6.75, 9.3), (7.6, 9.75), (9.3, 9.45), (7.0, 7.5)]); people([(7.1, 8.38)], 0.18)


def cathedral_hanoi(x, y):
    m, dk = 'stone#A8A294', 'glass#33475A'
    box(x + 0.2, y, 1.3, 2.0, 1.5, m); gable(x + 0.2, y, 1.3, 2.0, 1.5, 0.75, 'tile#8C4A38', m)
    for i in range(5):
        b = y + 0.1 + i * 0.38; window('R', x + 1.5, b + 0.06, 0.45, 0.17, 0.72, trim='card#CFC8B8', glass='#4B6F86', bar=True); box(x + 1.5, b - 0.06, 0.12, 0.08, 1.2, m)
    f = y + 2.0
    box(x + 0.45, f, 0.8, 0.45, 2.15, m)
    for a in (x - 0.1, x + 1.15):
        box(a, f - 0.12, 0.65, 0.65, 2.95, m)
        for z in (0.95, 1.75, 2.6): box(a - 0.03, f - 0.15, 0.71, 0.71, 0.06, 'card#C4BDAD', z)
        for side, at, s in (('L', f + 0.53, a), ('R', a + 0.65, f - 0.12)):
            for z, h in ((0.3, 0.5), (1.12, 0.5)): window(side, at, s + 0.2, z, 0.25, h, trim='card#CFC8B8', glass='#33475A')
            for k in (0.1, 0.35): window(side, at, s + k, 1.92, 0.19, 0.55, trim='card#CFC8B8', glass='#33475A', bar=False)
        for p, q in ((0, 0), (0.55, 0), (0, 0.55), (0.55, 0.55)):
            box(a + p, f - 0.12 + q, 0.1, 0.1, 0.2, 'card#C4BDAD', 2.95)
        for k in (0.2, 0.38):
            box(a + k, f + 0.43, 0.08, 0.1, 0.11, 'card#C4BDAD', 2.95); box(a + 0.55, f - 0.12 + k, 0.1, 0.08, 0.11, 'card#C4BDAD', 2.95)
    door('L', f + 0.45, x + 0.68, 0.34, 0.62, 'plank#6B3A24', trim='card#CFC8B8')
    rod((x + 0.85, f + 0.44, 1.3), (x + 0.85, f + 0.475, 1.3), 0.2, 'card#CFC8B8', 28); rod((x + 0.85, f + 0.45, 1.3), (x + 0.85, f + 0.485, 1.3), 0.155, 'lit#5A86B8', 28)
    rod((x + 0.85, f + 0.2, 2.15), (x + 0.85, f + 0.2, 2.6), 0.022, 'card#E4DECF'); rod((x + 0.73, f + 0.2, 2.45), (x + 0.97, f + 0.2, 2.45), 0.022, 'card#E4DECF')


def flag_tower(cx, cy):
    b, trim = 'brick#B9774E', 'card#CFA277'
    for a, z, h in ((1.5, 0, 0.5), (1.1, 0.5, 0.5), (0.75, 1.0, 0.45)):
        prism(b, [(cx - a, cy - a), (cx + a, cy - a), (cx + a, cy + a), (cx - a, cy + a)], z, h)
        for q in ((cx - a, cy + a - 0.05, 2 * a, 0.05), (cx + a - 0.05, cy - a, 0.05, 2 * a - 0.05), (cx - a, cy - a, 2 * a - 0.05, 0.05), (cx - a, cy - a + 0.05, 0.05, 2 * a - 0.1)): box(*q, 0.08, trim, z + h)
        for side, at, c in (('L', cy + a, cx), ('R', cx + a, cy)):
            if a > 1: slab_on(side, at, c - 0.17, z, c + 0.17, z + 0.36, 0.02, trim); slab_on(side, at, c - 0.12, z, c + 0.12, z + 0.31, 0.03, 'plain#4A2E20')
    t = math.pi / 8
    turned(cx, cy, [(0.44, 1.45), (0.42, 1.55), (0.3, 3.0)], b, 8, t); turned(cx, cy, [(0.38, 3.0), (0.38, 3.06)], trim, 8, t)
    cyl(cx, cy, 0.3, 0.34, b, 3.06, 8, turn=t); turned(cx, cy, [(0.38, 3.4), (0.34, 3.46), (0.1, 3.56)], trim, 8, t)
    for k in range(8):
        a = t + (k + 0.5) * math.pi / 4; rod((cx + 0.27 * math.cos(a), cy + 0.27 * math.sin(a), 3.22), (cx + 0.285 * math.cos(a), cy + 0.285 * math.sin(a), 3.22), 0.06, 'lit#4A2E20', 10)
    rod((cx, cy, 3.5), (cx, cy, 5.15), 0.022, 'metal#E8E6E0')
    # The flag flies to the right of the picture: along x - y
    n, W, H = 14, 1.0, 0.68
    P = lambda i, z: (cx + 0.7071 * W * i / n + 0.05 * math.sin(i * 0.8) * i / n, cy - 0.7071 * W * i / n + 0.05 * math.sin(i * 0.8) * i / n, z + 0.03 * math.sin(i * 0.7))
    for i in range(n): face('flag#DA251D', P(i, 4.42), P(i + 1, 4.42), P(i + 1, 5.1), P(i, 5.1))
    c = P(n // 2, 4.76)
    star = []
    for k in range(10):
        a, q = math.pi / 2 + k * math.pi / 5, (0.2 if k % 2 == 0 else 0.08)
        star.append((c[0] + 0.7071 * q * math.cos(a) + 0.06, c[1] - 0.7071 * q * math.cos(a) + 0.06, c[2] + q * math.sin(a)))
    for k in range(10): face('flag#FFDF2B', (c[0] + 0.06, c[1] + 0.06, c[2]), star[k], star[(k + 1) % 10])


def tubes(y, d, items, wall_z=0.0):
    x = 5.98
    for i, (w, h, c, r, aw) in enumerate(items):
        box(x, y, w, d, h, 'card' + c)
        fl = max(1, round((h - 0.45) / 0.42)); sh = kit.rnd.choice(['card#2F6B57', 'card#3E7F6A', 'card#6B4A32', 'card#2F5F7A'])
        slab_on('L', y + d, x + 0.06, 0.03, x + w - 0.06, 0.34, 0.02, 'lit#4A5A60')
        awning('L', y + d, x + 0.02, w - 0.04, 0.45, [aw, 'card#FFF4DC'], 0.22)
        fh = (h - 0.48) / fl
        for k in range(fl):
            z = 0.48 + k * fh
            for side, at, s, ln, n in (('L', y + d, x, w, 2), ('R', x + w, y, d, 3)):
                for j in range(n):
                    ww = ln / n * 0.34; a = s + ln * (j + 0.5) / n - ww / 2
                    window(side, at, a, z + 0.09, ww, fh * 0.56, glass='#37505C')
                    slab_on(side, at, a - 0.055, z + 0.09, a - 0.02, z + 0.09 + fh * 0.56, 0.035, sh); slab_on(side, at, a + ww + 0.02, z + 0.09, a + ww + 0.055, z + 0.09 + fh * 0.56, 0.035, sh)
            box(x + 0.04, y + d, w - 0.08, 0.1, 0.03, 'card#F4EDE0', z)
            for q in range(6): rod((x + 0.06 + (w - 0.12) * q / 5, y + d + 0.09, z), (x + 0.06 + (w - 0.12) * q / 5, y + d + 0.09, z + 0.12), 0.007, 'metal#3E4A52', 6)
            rod((x + 0.05, y + d + 0.09, z + 0.12), (x + w - 0.05, y + d + 0.09, z + 0.12), 0.01, 'metal#3E4A52', 6)
        gable(x, y, w, d, h, 0.26, 'tile' + r, 'card' + c, over=0.05)
        x += w + 0.015


def hanoi():
    ground(); corner_lamps()
    street_life([c for c in CARS if c[0] != 7.2] + [(8.7, 5.42, 'x', '#D9342B', 'bus')], [(6.6, 4.8, 'x'), (7.0, 4.95, 'x'), (7.35, 4.72, 'x'), (7.8, 4.9, 'x'), (3.2, 4.7, 'x'), (5.35, 1.4, 'y'), (5.5, 1.9, 'y'), (4.7, 7.2, 'y'), (4.9, 7.6, 'y')])
    # Back: the cathedral on its square
    patch(0.07, 0.07, 4.33, 4.33, 'pave#CFC6B4'); cathedral_hanoi(1.3, 0.75)
    for a in ((0.1, 0.1, 4.2, 0.5), (0.1, 0.6, 0.75, 3.2), (3.55, 0.6, 0.75, 2.4)):
        box(*a, 0.03, 'grass#7DAA45', 0.01); meadow(a[0], a[1], a[0] + a[2], a[1] + a[3], int(320 * a[2] * a[3]), z=0.03)
    trees([(0.4, 0.4, 1.4), (1.3, 0.35, 1.2), (2.4, 0.3, 1.2), (3.4, 0.35, 1.2), (4, 0.6, 1.2), (0.4, 1.4, 1.3), (0.45, 2.3, 1.2), (0.42, 3.2, 1.2), (3.95, 1.6, 1.1), (3.9, 2.5, 1.05)], GREEN + ['leaf#D9A62E'])
    people([(1.6, 3.9), (2.0, 3.8), (2.5, 4.05), (3.0, 3.8), (3.4, 4.0), (3.7, 3.5), (1.0, 4.0), (2.2, 3.55)])
    # Left: the flag tower
    meadow(0.1, 5.9, 4.3, 9.9, 1500, lambda x, y: not (0.45 < x < 3.7 and 5.95 < y < 9.2) and not (1.75 < x < 2.35))
    patch(1.8, 9.1, 2.3, 9.93, 'stone#D9D0BC', 0.02); patch(3.5, 7.35, 4.33, 7.8, 'stone#D9D0BC', 0.02)
    flag_tower(2.05, 7.58)
    trees([(0.25, 6.1, 0.9), (0.25, 7.0), (0.25, 7.9, 0.95), (0.27, 8.7), (0.5, 9.6, 1.05), (1.35, 9.62, 0.85), (2.75, 9.6, 0.85), (3.6, 9.6), (4.05, 8.8, 0.9), (4.05, 6.7, 0.9), (4.05, 6.1, 0.8)], GREEN + ['leaf#D9A62E', 'leaf#D97B2E'])
    people([(2.05, 9.5), (3.95, 7.55), (3.3, 9.4), (2.2, 9.75)])
    # Right: the old quarter
    patch(5.87, 0.07, 9.93, 4.33, 'cobble#B5A68E')
    R = ['#B5523A', '#A3452F']; A = ['card#2F8F86', 'card#D9452F', 'card#F0A92B', 'card#2F6FB4']
    tubes(0.45, 1.35, [(0.68, 2.15, '#F0C95A', R[0], A[0]), (0.7, 2.75, '#A9D0CC', R[1], A[1]), (0.66, 1.9, '#EBA07E', R[0], A[2]), (0.68, 2.5, '#F6E9C4', R[1], A[3]), (0.62, 2.95, '#7FB8A4', R[0], A[1]), (0.5, 2.05, '#F0B95A', R[1], A[0])])
    for i in range(5): stall(6.15 + i * 0.74, 2.2, [['card#D9452F', 'card#FFF4DC'], ['card#2F8F86', 'card#FFF4DC'], ['card#F0A92B', 'card#FFF4DC']][i % 3], 0.5, 0.36)
    tubes(3.0, 1.0, [(0.68, 1.25, '#F0C95A', R[1], A[1]), (0.7, 1.65, '#F3DDC0', R[0], A[0]), (0.66, 1.15, '#9CCDB4', R[1], A[2]), (0.68, 1.6, '#F0A860', R[0], A[3]), (0.62, 1.2, '#E9B7B0', R[1], A[1]), (0.5, 1.5, '#A9C6E0', R[0], A[2])])
    people([(6.3, 2.75), (6.9, 2.8), (7.6, 2.75), (8.3, 2.8), (9.0, 2.76), (9.6, 2.8), (6.4, 4.2), (7.2, 4.22), (8.1, 4.2), (9.2, 4.2)])
    for i in range(8): scooter(6.3 + i * 0.42, 4.5, 'y', ['#D9342B', '#2B6CB0', '#F2F0EA', '#2FA58A'][i % 4])
    # Front: the lake with the turtle tower and the red bridge
    inside = pond(1.62, 7.9, 7.95, 0.08, color='water#3F9C86')
    meadow(5.9, 5.9, 9.9, 9.9, 1300, lambda x, y: not inside(x, y, 0.02))
    turned(7.35, 7.55, [(0.62, 0), (0.6, 0.06), (0.5, 0.1)], 'grass#7DAA45', 24); meadow(6.9, 7.1, 7.8, 8.0, 60, lambda x, y: 0.42 < math.hypot(x - 7.35, y - 7.55) < 0.55, z=0.08)
    m, z = 'stone#CFC2A0', 0.1
    for a, h in ((0.38, 0.42), (0.29, 0.34), (0.2, 0.26)):
        box(7.35 - a, 7.55 - a, 2 * a, 2 * a, h, m, z); box(7.35 - a - 0.03, 7.55 - a - 0.03, 2 * a + 0.06, 2 * a + 0.06, 0.035, 'card#E4D8B8', z + h)
        for side, at, c in (('L', 7.55 + a, 7.35), ('R', 7.35 + a, 7.55)):
            n = 3 if a > 0.3 else 2 if a > 0.25 else 1
            for j in range(n):
                u = c - a + 2 * a * (j + 0.5) / n; ww = min(0.13, a * 0.5); slab_on(side, at, u - ww / 2, z + 0.05, u + ww / 2, z + h * 0.72, 0.02, 'lit#5A4632')
        z += h + 0.035
    flared_roof(7.35, 7.55, 0.38, 0.22, 'tile#8A7A60', z, 4, 0.08, 0.0, None, 'card#E4D8B8')
    bridge(7.5, 9.4, 8.85, 0.3, 0.42, 0.06, 'plank#D2382A', 'gloss#E8402F', 18)
    for t in (0.2, 0.4, 0.6, 0.8):
        for yy in (8.9, 9.1): rod((7.5 + 1.9 * t, yy, 0), (7.5 + 1.9 * t, yy, 0.06 + 0.42 * math.sin(math.pi * t)), 0.022, 'gloss#C22F22')
    for i in range(26):      # lotus
        x, y = kit.rnd.uniform(8.2, 9.3), kit.rnd.uniform(6.8, 7.9)
        if inside(x, y, -0.25):
            cyl(x, y, 0.075, 0.008, 'plain#4F9A4A', 0.04, 14)
            if i % 2: turned(x, y, [(0.012, 0.05), (0.045, 0.09), (0.03, 0.12), (0, 0.13)], 'plain#F08FB4', 7)
    trees([(6.15, 6.2, 1.3), (7.0, 6.12, 1.1), (8.0, 6.1, 0.95), (8.9, 6.1, 1.05), (9.65, 6.3, 1.2), (6.1, 7.1, 1.1), (6.12, 8.5, 1.1), (6.3, 9.5, 1.25), (9.72, 7.4, 1)], GREEN + ['leaf#D9A62E'])
    trees([(7.3, 9.72, 0.7), (8.5, 9.75, 0.6), (9.65, 9.6, 0.75)], ['leaf#D97B2E', 'leaf#6BA23E'])
    people([(8.2, 9.0), (8.8, 9.02)], 0.44); people([(6.6, 9.75), (7.9, 9.8), (9.2, 9.7), (9.7, 8.6)])


def landmark(x, y):
    """A bundle of square tubes, each of its own height."""
    s = 0.52; Hs = [[2.3, 3.2, 2.7], [3.5, 5.0, 3.9], [2.5, 4.2, 3.0]]
    for i in range(3):
        for j in range(3):
            a, b, h = x + i * s, y + j * s, Hs[j][i]
            box(a, b, s - 0.012, s - 0.012, h, 'glass#5E93B8')
            n = int(h / 0.16)
            for k in range(n):
                z = 0.06 + k * 0.16
                for side, at, u in (('L', b + s - 0.012, a), ('R', a + s - 0.012, b)):
                    for q in range(3):
                        g = 'lit' if kit.rnd.random() < 0.55 else 'glass'
                        slab_on(side, at, u + 0.03 + q * 0.155, z, u + 0.03 + q * 0.155 + 0.135, z + 0.12, 0.008, g + ['#3F7CA6', '#4F8DB4', '#6BA6C8'][kit.rnd.randrange(3)])
            for u in (0, 1, 2, 3):
                slab_on('L', b + s - 0.012, a + 0.012 + u * 0.155, 0, a + 0.026 + u * 0.155, h, 0.022, 'metal#DCE8EE'); slab_on('R', a + s - 0.012, b + 0.012 + u * 0.155, 0, b + 0.026 + u * 0.155, h, 0.022, 'metal#DCE8EE')
            box(a - 0.01, b - 0.01, s + 0.01, s + 0.01, 0.05, 'metal#DCE8EE', h)
    cx, cy = x + 1.5 * s, y + 1.5 * s
    box(cx - 0.15, cy - 0.15, 0.3, 0.3, 0.2, 'glass#5E93B8', 5.05); turned(cx, cy, [(0.06, 5.25), (0.02, 5.6), (0, 5.75)], 'metal#E8EEF0', 12)


def notre_dame(x, y):
    m, w = 'brick#C4603F', 'card#EBD6C0'
    box(x + 0.3, y, 1.0, 2.05, 1.35, m); gable(x + 0.3, y, 1.0, 2.05, 1.35, 0.6, 'tile#A8432F', m)
    for s in (x, x + 1.3): box(s, y + 0.15, 0.3, 1.9, 0.75, m); 
    face('tile#A8432F', (x + 1.3, y + 0.1, 1.05), (x + 1.3, y + 2.05, 1.05), (x + 1.68, y + 2.05, 0.74), (x + 1.68, y + 0.1, 0.74))
    for i in range(6):
        b = y + 0.28 + i * 0.29; window('R', x + 1.6, b, 0.18, 0.13, 0.42, trim=w, glass='#5A7FA8', bar=False)
        window('R', x + 1.3, b, 1.1, 0.12, 0.18, trim=w, glass='#5A7FA8', bar=False, sill=False)
    f = y + 2.05
    box(x + 0.5, f, 0.6, 0.3, 1.7, m); gable(x + 0.5, f, 0.6, 0.3, 1.7, 0.3, 'card#D9CDBB', m, over=0.03)
    for a in (x - 0.05, x + 1.05):
        box(a, f - 0.2, 0.6, 0.6, 2.2, m)
        for z in (0.72, 1.36, 2.12): box(a - 0.025, f - 0.225, 0.65, 0.65, 0.05, w, z)
        for side, at, s in (('L', f + 0.4, a), ('R', a + 0.6, f - 0.2)):
            window(side, at, s + 0.2, 0.22, 0.2, 0.38, trim=w, glass='#4A3A3A'); window(side, at, s + 0.2, 0.86, 0.2, 0.38, trim=w, glass='#4A3A3A')
            for k in (0.09, 0.33): window(side, at, s + k, 1.5, 0.17, 0.48, trim=w, glass='#4A3A3A', bar=False)
        cx, cy = a + 0.3, f + 0.1
        for p, q in ((-0.27, -0.27), (0.27, -0.27), (-0.27, 0.27), (0.27, 0.27)): cone(cx + p, cy + q, 0.05, 0.22, w, 2.2, 8)
        cone(cx, cy, 0.33, 1.05, 'tile#7F95A0', 2.17, 8, math.pi / 8)
        rod((cx, cy, 3.18), (cx, cy, 3.45), 0.014, 'gloss#E8C35A'); rod((cx - 0.05, cy + 0.0, 3.36), (cx + 0.05, cy, 3.36), 0.012, 'gloss#E8C35A')
    door('L', f + 0.3, x + 0.66, 0.28, 0.5, 'plank#6B3A24', trim=w)
    rod((x + 0.8, f + 0.29, 1.15), (x + 0.8, f + 0.325, 1.15), 0.18, w, 28); rod((x + 0.8, f + 0.3, 1.15), (x + 0.8, f + 0.335, 1.15), 0.14, 'lit#5A86B8', 28)


def ben_thanh(x, y):
    m, w, r = 'card#F0D68F', 'card#FBF1D6', 'tile#C2503A'
    W, D = 3.5, 1.55
    box(x, y, W, D, 0.72, m); hip(x, y, W, D, 0.75, 0.62, r, 0.1)
    box(x + 0.9, y + 0.47, W - 1.8, 0.6, 0.34, w, 1.1); hip(x + 0.9, y + 0.47, W - 1.8, 0.6, 1.44, 0.26, r, 0.08)
    for i in range(7): window('L', y + D, x + 0.12 + i * 0.5, 0.36, 0.26, 0.2, trim=w, glass='#6B5A3A') if i not in (3,) else None
    for i in range(4): window('R', x + W, y + 0.13 + i * 0.37, 0.12, 0.2, 0.42, trim=w, glass='#6B5A3A')
    for i in range(6):
        if i in (2, 3): continue
        awning('L', y + D, x + 0.08 + i * 0.58, 0.5, 0.33, [['card#D9452F', 'card#FFF4DC'], ['card#2F8F86', 'card#FFF4DC']][i % 2], 0.2, 0.08)
    cx = x + W / 2; f = y + D
    box(cx - 0.55, f, 1.1, 0.25, 0.95, m); box(cx - 0.6, f - 0.02, 1.2, 0.3, 0.06, w, 0.95)
    box(cx - 0.36, f - 0.25, 0.72, 0.6, 1.75, m)
    for z in (1.02, 1.7): box(cx - 0.4, f - 0.29, 0.8, 0.68, 0.055, w, z)
    slab_on('L', f + 0.35, cx - 0.22, 0, cx + 0.22, 0.62, 0.02, w); slab_on('L', f + 0.35, cx - 0.17, 0, cx + 0.17, 0.56, 0.03, 'lit#5A4632')
    for side, at, c in (('L', f + 0.35, cx), ('R', cx + 0.36, f + 0.05)):
        P = (lambda u, o, z: (u, at + o, z)) if side == 'L' else (lambda u, o, z: (at + o, u, z))
        rod(P(c, -0.01, 1.38), P(c, 0.025, 1.38), 0.22, 'plain#6B4A2A', 30); rod(P(c, 0, 1.38), P(c, 0.035, 1.38), 0.185, 'lamp#FFF8E8' if kit.NIGHT else 'card#FFFFFF', 30)
        rod(P(c, 0.045, 1.38), P(c, 0.045, 1.52), 0.012, 'plain#22252A'); rod(P(c, 0.045, 1.38), P(c + 0.09, 0.045, 1.34), 0.014, 'plain#22252A')
    hip(cx - 0.36, f - 0.25, 0.72, 0.6, 1.78, 0.42, r, 0.1, 0.38)
    rod((cx, f + 0.05, 2.15), (cx, f + 0.05, 2.45), 0.015, 'gloss#E8C35A')


def saigon():
    river = [(0, 0), (10, 0), (10, 6.55), (6.55, 6.55), (6.55, 10), (0, 10)]
    ground(river); corner_lamps()
    prism('soil#8C6A48', [(6.55, 6.55), (10, 6.55), (10, 10), (6.55, 10)], -SLAB, 0.42); prism('water#3A8FB0', [(6.55, 6.55), (10, 6.55), (10, 10), (6.55, 10)], -0.38, 0.27)
    street_life(CARS + [(8.75, 5.42, 'x', '#2FA05A', 'bus')], [(6.6, 4.95, 'x'), (6.95, 4.72, 'x'), (7.9, 4.9, 'x'), (3.2, 4.7, 'x'), (5.35, 1.4, 'y'), (5.5, 1.9, 'y'), (4.7, 7.2, 'y'), (4.95, 7.6, 'y'), (1.6, 4.95, 'x')])
    # Back: the tall tower and its park
    patch(0.07, 0.07, 4.33, 4.33, 'pave#D9D3C6'); landmark(2.0, 0.85)
    box(0.8, 2.6, 1.6, 1.1, 0.6, 'card#E4D8C4'); windows(0.8, 2.6, 1.6, 1.1, 0.08, 0.46, 1, 7, 4); rooftop(0.8, 2.6, 1.6, 1.1, 0.6, False)
    for a in ((0.1, 0.1, 4.2, 0.55), (0.1, 0.65, 0.5, 3.6), (2.6, 2.9, 1.3, 0.7)):
        box(*a, 0.03, 'grass#7DAA45', 0.01); meadow(a[0], a[1], a[0] + a[2], a[1] + a[3], int(320 * a[2] * a[3]), z=0.03)
    trees([(0.4, 0.4, 1.2), (1.3, 0.35, 1.1), (3.0, 0.35), (3.95, 0.4, 1.1), (0.35, 1.3, 1.1), (0.35, 2.2), (0.36, 3.2, 1.1), (0.4, 4.0)], GREEN)
    trees([(1.0, 4.0, 0.9), (1.9, 4.02), (2.8, 3.95, 0.95), (3.7, 4.0), (4.0, 3.0, 0.95), (4.0, 2.0)], ['leaf#4F9A45', 'leaf#6BA23E'], kind='palm')
    people([(2.7, 3.75), (3.3, 3.8), (3.7, 3.7), (1.4, 4.15), (2.3, 4.1)])
    # Left: the brick cathedral
    patch(0.07, 5.87, 4.33, 9.93, 'cobble#CDBFA6'); notre_dame(1.0, 6.1)
    for a in ((0.1, 5.95, 0.5, 3.9), (0.6, 9.3, 1.0, 0.58), (2.2, 9.3, 2.05, 0.58)):
        box(*a, 0.03, 'grass#7DAA45', 0.01); meadow(a[0], a[1], a[0] + a[2], a[1] + a[3], int(380 * a[2] * a[3]), flowers=('plain#FFC61A', 'plain#F2607A', 'plain#D9342B'), z=0.03)
    trees([(0.33, 6.2), (0.33, 7.1, 0.95), (0.33, 8.0), (0.35, 8.9, 0.95), (0.4, 9.65), (1.3, 9.65, 0.75), (2.6, 9.62, 0.8), (3.4, 9.65, 0.75), (4.05, 9.6, 0.75), (4.0, 6.2, 0.9), (4.0, 7.6, 0.8)], GREEN + ['leaf#E8B92E'])
    turned(1.9, 9.05, [(0.16, 0), (0.16, 0.1), (0.09, 0.12), (0.08, 0.3)], 'stone#D9D0BC', 16); person(1.9, 9.05, 0.3, 0.9)
    people([(1.2, 9.0), (2.6, 8.95), (3.2, 8.8), (3.4, 8.2), (3.6, 7.0), (3.7, 8.9), (1.5, 9.15), (2.3, 9.2)])
    # Right: the market in front of tall houses
    patch(5.87, 0.07, 9.93, 4.33, 'pave#D6CCBB')
    for x, w, h, c, f in ((6.1, 0.85, 2.3, '#F0C95A', 5), (7.05, 0.85, 1.8, '#A9D0CC', 4), (8.0, 0.8, 2.8, '#EBA39A', 6), (8.9, 0.9, 2.1, '#B9B4DC', 4)): tower(x, 0.35, w, 1.1, h, 'card' + c, f, 3)
    ben_thanh(6.2, 1.95)
    people([(6.4, 4.1), (7.0, 4.15), (7.5, 4.2), (8.5, 4.15), (9.0, 4.1), (9.5, 4.2), (9.8, 3.2), (9.82, 2.4), (6.0, 3.9)])
    # Front: the quay and the river
    patch(5.87, 5.87, 10, 6.55, 'pave#E0D3B8', 0.02); patch(5.87, 6.55, 6.55, 10, 'pave#E0D3B8', 0.02)
    for i in range(11):
        a = 6.55 + i * 0.34; rod((a, 6.52, 0), (a, 6.52, 0.17), 0.013, 'metal#E8E6E0', 6); rod((6.52, a, 0), (6.52, a, 0.17), 0.013, 'metal#E8E6E0', 6)
    rod((6.52, 6.52, 0.17), (9.98, 6.52, 0.17), 0.014, 'metal#E8E6E0', 6); rod((6.52, 6.52, 0.17), (6.52, 9.98, 0.17), 0.014, 'metal#E8E6E0', 6)
    trees([(6.1, 6.1), (6.9, 6.12, 0.95), (7.7, 6.1), (8.5, 6.12, 0.95), (9.3, 6.1), (6.1, 7.0, 0.95), (6.12, 7.9), (6.1, 8.8, 0.95), (6.12, 9.6)], ['leaf#4F9A45', 'leaf#6BA23E'], kind='palm')
    for i in range(9): bush(6.5 + i * 0.4, 6.0, 0.6, 'leaf#E8B92E' if i % 3 == 0 else 'leaf#6FA83F'); bush(6.0, 6.5 + i * 0.4, 0.6, 'leaf#E77FA2' if i % 3 == 0 else 'leaf#6FA83F')
    people([(6.35, 6.35), (7.3, 6.36), (8.1, 6.35), (9.0, 6.36), (9.6, 6.35), (6.35, 7.4), (6.36, 8.3), (6.35, 9.2)])
    boat(8.3, 7.5, 1.45, '#B5523A', '#E8A92E', -0.1); boat(7.6, 9.0, 1.05, '#3E7FA8', '#D9452F', -0.1); boat(9.2, 8.7, 0.7, '#4F9A5A', '#F6EAD0', -0.1)


def clouds(which):
    kit.cloud(0, 0, 0, 2.2, 5 if which == '1' else 12)


CITIES = {'taichung': taichung, 'taipei': taipei, 'hanoi': hanoi, 'saigon': saigon}

if __name__ == '__main__':
    city, mode, out = sys.argv[1:4]
    reset(mode == 'night')
    if city.startswith('cloud'):
        clouds(city[-1]); kit.CANVAS_W, kit.CANVAS_H, kit.TOP = 6.0, 4.0, 2.7
    else:
        CITIES[city]()
    render(os.path.abspath(out), int(sys.argv[4]) if len(sys.argv) > 4 else 960, int(sys.argv[5]) if len(sys.argv) > 5 else 96, not city.startswith('cloud'))
