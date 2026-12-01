"""15 isometric miniature dioramas, drawn back-to-front on a 14×11 plate."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from iso import Scene, C, shade

def nanputuo(s):
    s.plate(C["grass"])
    s.ground([(0, 0), (14, 0), (14, 3.2), (0, 3.2)], C["hill"])                       # 五老峰 slope behind
    for x in (1.2, 3.0, 5.2, 7.6, 10, 12.4): s.tree(x, 1.2, 1.15, C["tree2"])
    s.ground([(3, 3.4), (11.5, 3.4), (11.5, 8.2), (3, 8.2)], C["stone"])              # stone terrace
    s.box(3, 3.4, 0, 8.5, 4.8, .55, C["stone"])
    s.box(4.4, 4.0, .55, 5.6, 3.0, 1.9, C["red"])                                    # main hall
    s.windows(4.4, 4.0, .55, 5.6, 3.0, 1.9, 1, 3, col="#7A2E24", ww=.9, wh=1.2)
    s.cnroof(4.4, 4.0, 2.45, 5.6, 3.0, 1.45, C["gtile"])
    for i in range(5): s.box(6.2 + i * .0, 8.2 + i * .35, 0, 2.2, .35, .55 - i * .11, C["stone"])  # steps
    s.rail((3, 8.2), (6.2, 8.2), .55, n=6); s.rail((8.4, 8.2), (11.5, 8.2), .55, n=6)
    s.water([(1, 8.8), (5.6, 8.8), (5.6, 10.6), (1, 10.6)], n=6)                      # 放生池
    s.water([(9.2, 8.8), (13.4, 8.8), (13.4, 10.6), (9.2, 10.6)], n=6)
    s.tree(1.2, 6, 1.2); s.tree(12.8, 6.2, 1.2); s.bush(2.2, 7.6); s.bush(12.4, 8.2, col=C["pink"])

def shapowei(s):
    s.plate(C["pave"])
    s.box(9.6, .4, 0, 1.7, 1.7, 9.5, C["glass"]); s.windows(9.6, .4, 0, 1.7, 1.7, 9.5, 12, 2, col="#7FA3A8", ww=.5, wh=.3)  # twin towers
    s.box(12, .9, 0, 1.6, 1.6, 9.0, C["glass"]); s.windows(12, .9, 0, 1.6, 1.6, 9.0, 11, 2, col="#7FA3A8", ww=.5, wh=.3)
    cols = ["#E7C9A9", "#CFE0DC", "#E9D3C2", "#D7C6E0", "#F1E2C0"]
    for i, x in enumerate((0.4, 2.2, 4.0, 5.8, 7.6)):
        h = 2.2 + (i % 3) * .7; s.box(x, 1.0, 0, 1.7, 2.0, h, cols[i]); s.windows(x, 1.0, 0, 1.7, 2.0, h, int(h), 2, ww=.35, wh=.4)
    s.ground([(0.3, 3.8), (13.7, 3.8), (13.7, 9.6), (0.3, 9.6)], shade(C["stone"], .95))
    s.box(.6, 4.2, -.35, 12.8, 5.0, .35, shade(C["stone"], .9))
    s.water([(.6, 4.2), (13.4, 4.2), (13.4, 9.2), (.6, 9.2)], z=-.35, n=14)         # 避风坞
    for (x, y, c, t) in [(1.2, 4.8, "#4F8FB5", C["tarp"]), (3.6, 5.0, "#D9A441", "#E07B4F"), (6.2, 4.7, "#E07B4F", C["tarp"]),
                         (1.8, 6.6, "#6FA88A", "#F1E2C0"), (4.6, 6.9, "#4F8FB5", "#E07B4F"), (8.4, 6.2, "#D9A441", C["tarp"]),
                         (10.6, 5.2, "#E07B4F", "#F1E2C0"), (10.8, 7.4, "#6FA88A", C["tarp"])]:
        s.boat(x, y, c, t, z=-.35)
    s.rail((.6, 9.6), (13.4, 9.6), 0, n=16)
    s.tree(1, 10.3, .9); s.tree(12.9, 10.3, .9); s.person(5, 10.2); s.person(8.6, 10.4, "#B8473A")

def yanwu(s):
    s.plate(C["water"])
    s.water([(0, 0), (14, 0), (14, 11), (0, 11)], n=26)
    s.ground([(0, 0), (6, 0), (3.5, 3), (0, 3.4)], C["pave"])
    s.box(.6, .3, 0, 1.4, 1.4, 8.6, C["glass"]); s.windows(.6, .3, 0, 1.4, 1.4, 8.6, 11, 2, col="#7FA3A8", ww=.45, wh=.3)
    s.box(2.6, .2, 0, 1.4, 1.4, 8.2, C["glass"]); s.windows(2.6, .2, 0, 1.4, 1.4, 8.2, 10, 2, col="#7FA3A8", ww=.45, wh=.3)
    # bridge deck sweeping across, low over the sea
    for i in range(9):
        x = 3.4 + i * 1.15; y = 3.6 + i * .55
        s.box(x + .4, y + .3, 0, .25, .25, .9, C["white"])
    seg = [(3.2, 3.2), (13.8, 8.2)]
    s.poly([(3.2, 3.2, .9), (13.8, 8.2, .9), (13.8, 9.2, .9), (3.2, 4.2, .9)], C["white"])
    s.poly([(3.2, 4.2, .9), (13.8, 9.2, .9), (13.8, 9.2, .65), (3.2, 4.2, .65)], shade(C["white"], .82))
    s.rail((3.2, 4.2), (13.8, 9.2), .9, n=16)
    # viewing platform pier
    s.poly([(4.5, 6.5, .45), (8.5, 6.5, .45), (9.6, 9.0, .45), (7.0, 10.4, .45), (4.0, 9.2, .45)], C["pave"])
    s.poly([(4.0, 9.2, .45), (7.0, 10.4, .45), (7.0, 10.4, .1), (4.0, 9.2, .1)], shade(C["pave"], .8))
    s.rail((4.0, 9.2), (7.0, 10.4), .45, n=6); s.rail((7.0, 10.4), (9.6, 9.0), .45, n=6)
    for x, y in [(5.4, 8.2), (6.6, 9.1), (7.8, 8.4), (6.0, 7.2)]: s.person(x, y, "#D9A441", .45)

def wanshi(s):
    s.plate(C["grass"])
    s.ground([(0, 0), (7, 0), (5, 3.5), (0, 4.2)], C["hill"])
    s.water([(7.5, .3), (13.6, .3), (13.6, 3.8), (9.5, 4.4)], n=8)                   # 上李水库
    for x, y, k in [(1, 1, 1.2), (2.6, 2.6, 1.1), (4.4, 1.2, 1.2), (6, 3, 1), (12.8, 5.6, 1.2), (11.2, 8.4, 1.1), (1.4, 8.6, 1.2), (3, 10, 1)]:
        s.tree(x, y, k, C["tree2"] if k > 1.1 else C["tree"])
    cx, cy = 5.2, 6.2
    s.cyl(cx, cy, 0, 5.4, 1.25, C["white"])
    for z in (1.0, 2.0, 3.0, 4.0, 5.0): s.ring(cx, cy, z, 1.32, "#7FA3A8", 2.2)
    s.box(cx - .5, cy - .5, 5.4, 1.0, 1.0, .7, C["white"])
    # elevated walkway off to the right
    s.poly([(cx + 1.2, cy - .3, 4.2), (13.6, cy + 2.4, 4.2), (13.6, cy + 3.2, 4.2), (cx + 1.2, cy + .5, 4.2)], C["pave"])
    s.poly([(cx + 1.2, cy + .5, 4.2), (13.6, cy + 3.2, 4.2), (13.6, cy + 3.2, 3.85), (cx + 1.2, cy + .5, 3.85)], shade(C["pave"], .8))
    s.rail((cx + 1.2, cy + .5), (13.6, cy + 3.2), 4.2, n=12)
    for x in (8, 10.6, 13): s.box(x, cy + .5 + (x - cx - 1.2) * .33, 0, .3, .3, 3.85, C["white"])
    s.person(9, cy + 1.1 + 1.3, "#B8473A", 4.2)

def huangcuo(s):
    s.plate(C["sand"])
    s.water([(6.5, 0), (14, 0), (14, 11), (9, 11)], n=18)
    s.ground([(0, 0), (2.2, 0), (2.2, 11), (0, 11)], C["road"])                       # 环岛路
    for y in range(1, 11, 2): s.line((1.1, y, 0), (1.1, y + .8, 0), 1.4, C["white"])
    s.ground([(2.2, 0), (3.0, 0), (3.0, 11), (2.2, 11)], "#C9746A")                   # red cycle lane
    for y in (1, 3.6, 6.2, 8.8): s.palm(3.6, y, 2.8)
    for x, y in [(10.2, 3), (11.6, 6.4), (12.6, 4.4)]: s.rock(x, y, .8)
    s.box(5.0, 6.0, 0, 1.2, .7, .25, C["white"]); s.box(5.0, 7.4, 0, 1.2, .7, .25, C["white"])
    s.line((6.6, 6.8, 0), (6.6, 6.8, 2.2), 1.6)
    s.path("", fill="none")
    p = s.P(6.6, 6.8, 2.4); s.out.append(f'<path d="M{p[0]-22},{p[1]+6} Q{p[0]},{p[1]-12} {p[0]+22},{p[1]+6} Z" fill="#E07B4F" stroke="#2E4A4A" stroke-width="1.1"/>')
    for x, y in [(7.4, 3.2), (8, 8.6), (6.2, 9.8)]: s.person(x, y, "#5B9BC2")

def guanyinshan(s):
    s.plate(C["sand"])
    s.ground([(0, 0), (14, 0), (14, 3), (0, 3)], C["pave"])
    for i, (x, h) in enumerate([(.4, 7.5), (2.2, 9.5), (4.2, 6.5), (6.0, 8.6), (8.0, 7.0), (10.0, 9.0), (12.0, 6.8)]):
        s.box(x, .6, 0, 1.5, 1.6, h, C["glass"] if i % 2 else C["beige"]); s.windows(x, .6, 0, 1.5, 1.6, h, int(h), 2, col="#7FA3A8", ww=.45, wh=.3)
    for x in (1, 4, 7, 10, 13): s.palm(x, 3.6, 2.4)
    s.water([(0, 8), (14, 6.4), (14, 11), (0, 11)], n=14)
    s.poly([(9, 7.4, .5), (14, 6.8, .5), (14, 7.3, .5), (9, 7.9, .5)], C["white"])      # 厦金大桥 stub on the horizon
    s.line((7, 5.2, 0), (7, 5.2, 1.4)); s.line((10, 5.2, 0), (10, 5.2, 1.4)); s.line((7, 5.2, 1.3), (10, 5.2, 1.3), 1.4)  # volleyball net
    for x, y in [(8, 5.6), (9, 4.9), (4, 6), (12, 4.6)]: s.person(x, y, "#B8473A")

def bashi(s):
    s.plate(C["pave"])
    cols = ["#E9D3C2", "#D8C9B4", "#E7C9A9", "#CFE0DC"]
    for i, y in enumerate((.3, 3.0, 5.7, 8.4)):                                         # left row of arcade houses
        s.box(.3, y, 0, 3.0, 2.5, 3.6, cols[i % 4]); s.windows(.3, y, 1.4, 3.0, 2.5, 2.2, 2, 2, face="right", ww=.6, wh=.6)
        for k in range(3): s.poly([(3.3, y + .4 + k * .75, 0), (3.3, y + .9 + k * .75, 0), (3.3, y + .9 + k * .75, 1.1), (3.3, y + .4 + k * .75, 1.1)], "#6B5446", stroke=False)
    for i, x in enumerate((6.4, 9.2, 12.0)):                                            # back row
        s.box(x, .3, 0, 2.6, 3.0, 3.4, cols[(i + 1) % 4]); s.windows(x, .3, 1.2, 2.6, 3.0, 2.2, 2, 2, ww=.6, wh=.6)
    for x, y, c in [(5, 5, "#B8473A"), (8, 6.8, "#5B9BC2"), (11, 5.4, "#D9A441"), (6.6, 9, "#6FA88A"), (10.6, 8.6, "#B8473A")]:
        s.box(x - .7, y - .5, 0, 1.4, 1.0, .7, "#C9B79C")                               # stalls
        s.box(x - .55, y - .35, .7, 1.1, .7, .18, C["water"])                           # ice/fish trays
        p = s.P(x, y, 2.1); s.line((x, y, .7), (x, y, 2.1), 1.2)
        s.out.append(f'<path d="M{p[0]-16},{p[1]+5} Q{p[0]},{p[1]-9} {p[0]+16},{p[1]+5} Z" fill="{c}" stroke="#2E4A4A" stroke-width="1.1"/>')
    for x, y in [(7, 4.2), (9.6, 7.6), (12.4, 7.2), (8.2, 10)]: s.person(x, y, "#5B9BC2")

def zhongshan(s):
    s.plate(C["grass"])
    for x, y in [(1, 1), (3.4, .8), (10.8, .8), (13, 1.4), (12.6, 4)]: s.tree(x, y, 1.2, C["tree2"])
    s.water([(.6, 3.2), (5, 3.2), (5, 7), (.6, 7)], n=6)
    s.box(2.2, 4.6, .2, 1.2, 1.2, .4, C["stone"]); s.cnroof(2.2, 4.6, .9, 1.2, 1.2, .8, C["gtile"], e=.3, lift=.2)  # pavilion
    for x, y in [(2.3, 4.7), (3.3, 4.7), (2.3, 5.7), (3.3, 5.7)]: s.line((x, y, .6), (x, y, .9), 1.4)
    s.ground([(6, 0), (8.6, 0), (8.6, 11), (6, 11)], C["pave"])
    # triple-arch south gate
    gx, gy = 4.6, 7.4
    s.box(gx, gy, 0, 5.6, 1.1, 2.9, C["white"])
    for cx, w in [(gx + 1.0, .9), (gx + 2.8, 1.3), (gx + 4.6, .9)]:
        a, b = s.P(cx - w / 2, gy + 1.1, 0), s.P(cx + w / 2, gy + 1.1, 0); top = s.P(cx, gy + 1.1, 1.6 if w > 1 else 1.3)
        s.path(f"M{a[0]},{a[1]} L{a[0]},{a[1] - (a[1] - top[1]) * .62} Q{top[0]},{top[1] - 6} {b[0]},{b[1] - (b[1] - top[1]) * .62} L{b[0]},{b[1]} Z", fill="#5E7F7A")
    s.box(gx, gy, 2.9, 5.6, 1.1, .25, C["gtile"])
    s.cnroof(gx + .3, gy + .1, 3.15, 5.0, .9, .9, C["gtile"], e=.35, lift=.25)
    s.tree(11.4, 7.2, 1.1); s.bush(12.8, 9.4, col=C["pink"]); s.bush(2, 9.6); s.person(7.3, 9.8); s.person(6.8, 10.4, "#B8473A")

def huaxin(s):
    s.plate(C["grass"])
    s.tree(1.4, 1.2, 1.5, C["tree2"]); s.tree(12.4, 1.4, 1.4, C["tree2"])
    s.box(3.2, 2.2, 0, 7.2, 4.6, 2.0, C["brick"])                                      # 2-storey brick villa
    s.box(3.2, 2.2, 2.0, 7.2, 4.6, 1.9, C["brick"])
    s.windows(3.2, 2.2, 0, 7.2, 4.6, 3.9, 2, 4, col="#F3EEE6", ww=.7, wh=.9)
    s.windows(3.2, 2.2, 0, 7.2, 4.6, 3.9, 2, 3, face="right", col="#F3EEE6", ww=.7, wh=.9)
    s.box(3.2, 6.8, 0, 3.6, 1.0, 1.95, C["white"]); s.box(3.2, 6.8, 1.95, 3.6, 1.0, .25, C["white"])   # veranda
    for k in range(4):
        a, b = s.P(3.45 + k * .85, 7.8, 0), s.P(4.05 + k * .85, 7.8, 0); t = s.P(3.75 + k * .85, 7.8, 1.5)
        s.path(f"M{a[0]},{a[1]} L{a[0]},{t[1]+4} Q{t[0]},{t[1]-4} {b[0]},{t[1]+4} L{b[0]},{b[1]} Z", fill="#9C5B45")
    s.hip(3.2, 2.2, 3.9, 7.2, 4.6, 1.6, C["rtile"])
    s.box(.4, 9.2, 0, 13.2, .35, .9, C["brick"])                                       # garden wall
    s.box(.4, .4, 0, .35, 8.8, .9, C["brick"])
    for x, y in [(11.6, 6), (12.6, 8), (1.6, 6.6)]: s.bush(x, y, 1.1, C["pink"])
    s.tree(11.6, 4.2, 1.1); s.bush(8.4, 8.4); s.person(9.6, 10.3, "#5B9BC2")

def haiwan(s):
    s.plate(C["water"])
    s.water([(0, 0), (14, 0), (14, 11), (0, 11)], n=22)
    # Haicang suspension bridge along the back
    s.poly([(0, 1.2, 1.6), (14, 1.2, 1.6), (14, 1.8, 1.6), (0, 1.8, 1.6)], C["white"])
    for tx in (3.5, 10.5):
        s.box(tx, 1.2, 0, .35, .6, 4.4, C["white"])
    A, B, Cc, D = s.P(0, 1.5, 2.2), s.P(3.6, 1.5, 4.4), s.P(10.6, 1.5, 4.4), s.P(14, 1.5, 2.2)
    mid = s.P(7, 1.5, 1.9)
    s.path(f"M{A[0]},{A[1]} Q{(A[0]+B[0])/2},{(A[1]+B[1])/2+6} {B[0]},{B[1]} Q{mid[0]},{mid[1]+10} {Cc[0]},{Cc[1]} Q{(Cc[0]+D[0])/2},{(Cc[1]+D[1])/2+6} {D[0]},{D[1]}", w=1.4)
    # park lawn with the little pyramid mound
    s.ground([(0, 5), (8, 4.2), (14, 6), (14, 11), (0, 11)], C["grass"])
    s.ground([(0, 9.4), (14, 9.4), (14, 11), (0, 11)], C["pave"])
    s.poly([(3, 6.2, 0), (6.4, 6.2, 0), (4.7, 7.6, 1.4)], C["grass2"]); s.poly([(6.4, 6.2, 0), (6.4, 9.0, 0), (4.7, 7.6, 1.4)], shade(C["grass2"], .8))
    s.poly([(3, 9.0, 0), (6.4, 9.0, 0), (4.7, 7.6, 1.4)], shade(C["grass2"], .92))
    for x, y in [(8.6, 6.6), (10.4, 7.6), (12.4, 6.8), (1.4, 7.4)]: s.palm(x, y, 2.6)
    s.rail((0, 9.4), (14, 9.4), 0, n=18)
    for x, y in [(8, 10.2), (9.2, 10.4), (11.6, 10.1)]: s.person(x, y, "#D9A441")

def bishan(s):
    s.plate(C["grass"])
    s.box(0, 0, 0, 14, 5.2, 1.2, C["hill"])                                              # upper terrace
    for x, y in [(1, 1), (12.6, 1.2), (12.8, 3.8)]: s.tree(x, y, 1.2, C["tree2"], 1.2)
    vx, vy, vz = 3.4, .9, 1.2
    s.box(vx, vy, vz, 7.0, 3.6, 2.2, C["beige"]); s.box(vx, vy, vz + 2.2, 7.0, 3.6, 2.0, C["beige"])
    for fl in (0, 1):                                                                     # arched verandas
        for k in range(6):
            cx = vx + .6 + k * 1.15; z0 = vz + fl * 2.2 + .2
            a, b, t = s.P(cx - .38, vy + 3.6, z0), s.P(cx + .38, vy + 3.6, z0), s.P(cx, vy + 3.6, z0 + 1.55)
            s.path(f"M{a[0]},{a[1]} L{a[0]},{t[1]+5} Q{t[0]},{t[1]-4} {b[0]},{t[1]+5} L{b[0]},{b[1]} Z", fill="#8E9C98")
        s.rail((vx, vy + 3.6), (vx + 7, vy + 3.6), vz + fl * 2.2 + .2, .3, 14)
    s.box(vx, vy, vz + 4.2, 7.0, 3.6, .3, C["white"])
    s.dome(vx + 1.0, vy + 1.0, vz + 4.5, .7, C["red"]); s.dome(vx + 6.0, vy + 1.0, vz + 4.5, .7, C["red"])
    for i in range(6): s.box(6.0, 5.2 + i * .45, 0, 2.0, .45, 1.2 - i * .2, C["stone"])  # stairs down the slope
    s.ground([(6, 7.9), (8, 7.9), (8, 11), (6, 11)], C["pave"])
    for x, y in [(2, 7.4), (3.6, 9.4), (11, 7.2), (12.4, 9.6)]: s.tree(x, y, 1.1)
    s.bush(9.4, 8.6, col=C["pink"]); s.person(7.1, 9.6, "#B8473A")

def yueguang(s):
    s.plate(C["grass"])
    s.box(2, 1.5, 0, 10, 7.5, .9, C["hill"]); s.box(3.2, 2.5, .9, 7.6, 5.4, .9, C["grass2"])  # stepped hill
    for x, y in [(2.6, 2), (11.4, 2.2), (2.8, 8.4), (11.2, 8.6), (4, 9.4)]: s.tree(x, y, 1.15, C["tree2"], .9)
    for x, y, k in [(7.4, 4.2, 2.4), (6.0, 5.0, 2.2), (8.2, 5.8, 1.6), (5.6, 6.6, 1.3)]: s.rock(x, y, k, 1.8)
    s.poly([(6.4, 3.6, 3.8), (7.8, 3.6, 3.8), (7.8, 4.4, 3.8), (6.4, 4.4, 3.8)], C["pave"])            # lookout on top
    s.rail((6.4, 4.4), (7.8, 4.4), 3.8, .3, 5); s.person(7.0, 4.0, "#D9A441", 3.8)
    for x, y in [(.4, 9.4), (11.8, .2)]:
        s.box(x, y, 0, 1.8, 1.4, 1.2, C["white"]); s.gable(x, y, 1.2, 1.8, 1.4, .7, C["rtile"])
    s.tree(13, 6, 1.1); s.bush(1.2, 6, col=C["pink"])

def gangzaihou(s):
    s.plate(C["sand"])
    s.ground([(0, 0), (14, 0), (14, 3.4), (0, 4.2)], C["hill"])
    s.rock(5.2, 2.2, 3.0, 0); s.rock(6.8, 1.4, 2.2, 0); s.rock(4.2, 1.2, 1.6, 0)                                  # 日光岩 in the back
    s.box(9, .6, 0, 1.8, 1.4, 1.4, C["white"]); s.gable(9, .6, 1.4, 1.8, 1.4, .8, C["rtile"])
    s.box(11.4, 1.2, 0, 1.8, 1.4, 1.2, C["beige"]); s.gable(11.4, 1.2, 1.2, 1.8, 1.4, .8, C["rtile"])
    for x, y in [(1, 1.4), (2.6, 3), (8.2, 2.8), (13, 3)]: s.tree(x, y, 1.1, C["tree2"])
    for i in range(4): s.box(1.0, 4.4 + i * .4, 0, 1.6, .4, .8 - i * .2, C["stone"])  # steps down to the beach
    s.water([(0, 8.4), (6, 7.6), (14, 9.2), (14, 11), (0, 11)], n=12)
    for x, y, k in [(11.2, 7.8, .9), (12.6, 8.6, .7), (2, 8.4, .6)]: s.rock(x, y, k)
    for x, y, c in [(5, 6.2, "#5B9BC2"), (6.2, 6.8, "#B8473A"), (8.4, 6.4, "#D9A441"), (9.6, 7.2, "#6FA88A")]: s.person(x, y, c)

def wuyuan(s):
    s.plate(C["grass"])
    s.water([(0, 0), (14, 0), (14, 6.4), (0, 7.4)], n=14)
    s.poly([(0, 1.2, 1.1), (14, 1.2, 1.1), (14, 1.7, 1.1), (0, 1.7, 1.1)], C["white"])   # bridge in the distance
    for x in (2, 5, 8, 11): s.box(x, 1.25, 0, .3, .4, 1.1, C["white"])
    # zigzag boardwalk over the water
    pts = [(1, 7), (4, 4.4), (7, 6), (10, 3.6), (13.4, 5.2)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        s.poly([(x1, y1, .3), (x2, y2, .3), (x2, y2 + .8, .3), (x1, y1 + .8, .3)], "#C9A882")
        s.poly([(x1, y1 + .8, .3), (x2, y2 + .8, .3), (x2, y2 + .8, .05), (x1, y1 + .8, .05)], shade("#C9A882", .78))
    for x, y in [(3.2, 2.6), (5.6, 3.0), (9, 5.2), (12, 2.4)]:                             # reeds
        for k in range(5): s.line((x + k * .15, y, 0), (x + k * .15 - .1, y, .9 + (k % 2) * .3), 1.3, "#7A9A6A")
    for x, y in [(7.4, 2.6), (8.6, 3.2)]:                                                  # black swans
        p = s.P(x, y, 0); s.out.append(f'<path d="M{p[0]-7},{p[1]} q7,-7 14,0 q-7,4 -14,0 Z M{p[0]+5},{p[1]-3} q1,-9 -2,-11" fill="#2E2A2A" stroke="#2E2A2A" stroke-width="2" stroke-linecap="round"/><circle cx="{p[0]+3}" cy="{p[1]-14}" r="1.6" fill="#C8442F"/>')
    for x, y in [(2, 9.2), (5, 9.8), (11, 8.6)]: s.palm(x, y, 2.6)
    s.ground([(0, 10), (14, 9.2), (14, 11), (0, 11)], C["pave"]); s.person(8, 10.2, "#D9A441")

def xmu(s):
    s.plate(C["grass"])
    s.box(1.0, 1.0, 0, 3.2, 2.6, 2.4, C["beige"]); s.windows(1.0, 1.0, 0, 3.2, 2.6, 2.4, 2, 3, ww=.4, wh=.6)
    s.cnroof(1.0, 1.0, 2.4, 3.2, 2.6, 1.1, C["rtile"], e=.4)
    s.box(9.8, 1.0, 0, 3.2, 2.6, 2.4, C["beige"]); s.windows(9.8, 1.0, 0, 3.2, 2.6, 2.4, 2, 3, ww=.4, wh=.6)
    s.cnroof(9.8, 1.0, 2.4, 3.2, 2.6, 1.1, C["rtile"], e=.4)
    s.box(4.6, .6, 0, 4.8, 3.4, 3.4, C["beige"]); s.windows(4.6, .6, 0, 4.8, 3.4, 3.4, 3, 4, ww=.45, wh=.6)  # 群贤楼 centre
    s.cnroof(4.6, .6, 3.4, 4.8, 3.4, 1.6, C["rtile"], e=.5)
    s.ground([(5.6, 4), (8.4, 4), (8.4, 11), (5.6, 11)], C["pave"])
    s.ground([(4.6, 5.6), (9.4, 5.6), (9.4, 8.4), (4.6, 8.4)], "#C9746A")                 # flower bed
    s.box(6.6, 6.6, 0, .8, .8, .9, C["stone"]); s.person(7.0, 7.0, "#5F6F70", .9)        # 陈嘉庚 statue
    for x, y in [(2.4, 5.4), (3.6, 7.6), (11.2, 5.2), (12.2, 7.4)]: s.palm(x, y, 2.6)
    s.water([(.4, 8.8), (4.2, 8.6), (4.6, 11), (.4, 11)], n=5)                           # 芙蓉湖 corner
    s.person(7.2, 9.8, "#B8473A"); s.person(6.4, 10.4, "#5B9BC2")

SCENES = [("nanputuo", "南普陀寺", nanputuo), ("shapowei", "沙坡尾避风坞", shapowei), ("yanwu", "演武大桥观景平台", yanwu),
          ("wanshi", "林海线 · 万石沧海", wanshi), ("huangcuo", "黄厝海滩", huangcuo), ("guanyinshan", "观音山沙滩", guanyinshan),
          ("bashi", "八市", bashi), ("zhongshan", "中山公园", zhongshan), ("huaxin", "华新路老别墅", huaxin), ("haiwan", "海湾公园", haiwan),
          ("bishan", "笔山路老建筑", bishan), ("yueguang", "月光岩", yueguang), ("gangzaihou", "港仔后", gangzaihou),
          ("wuyuan", "五缘湾湿地公园", wuyuan), ("xmu", "厦门大学", xmu)]

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for key, title, fn in SCENES:
        s = Scene(); fn(s); open(f"{out}/{key}.svg", "w").write(s.svg(title))
    print("ok", len(SCENES))
