"""Tiny isometric diorama kit -> SVG. One look for every scene: 30° iso, 1.1px ink outline, dark-grey base plate."""
import math, random

INK = "#2E4A4A"; SW = 1.1
C = dict(grass="#AFCDA8", grass2="#94BE93", tree="#7FAE88", tree2="#5E9472", trunk="#8A6A55", water="#9CC6C6", water2="#B7D8D6",
         sand="#ECDDBA", pave="#DDD8CE", road="#AAB4B3", stone="#E7E2D7", white="#F7F4EE", brick="#C46A4C", red="#B8473A",
         copper="#B87333", gtile="#6F9E8B", rtile="#B5553C", gold="#D9A441", tarp="#5B9BC2", glass="#A9C7CB", beige="#E9DCC4",
         rock="#C9C2B4", pink="#E58FA6", hill="#9DC29A", plate="#3B4245", plateTop="#4C5558", black="#33373A")
COS = math.cos(math.radians(30))

def shade(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    if f >= 1: r, g, b = (int(v + (255 - v) * (f - 1)) for v in (r, g, b))
    else: r, g, b = (int(v * f) for v in (r, g, b))
    return "#%02x%02x%02x" % (r, g, b)

class Scene:
    def __init__(self, pw=14, pd=11, u=14, W=360, H=330, oy=118):
        self.pw, self.pd, self.u, self.W, self.H = pw, pd, u, W, H
        self.ox = W / 2 - (pw - pd) * u * COS / 2
        self.oy = oy
        self.out = []
        self.rnd = random.Random(3)
        self.miny, self.maxy = 1e9, -1e9
    def P(self, x, y, z=0):
        p = (round(self.ox + (x - y) * self.u * COS, 1), round(self.oy + (x + y) * self.u * 0.5 - z * self.u, 1))
        self.miny = min(self.miny, p[1]); self.maxy = max(self.maxy, p[1])
        return p
    def pts(self, ps): return " ".join(f"{a},{b}" for a, b in ps)
    def poly(self, ps3, fill, stroke=True, extra=""):
        s = f' stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"' if stroke else ""
        self.out.append(f'<polygon points="{self.pts([self.P(*p) for p in ps3])}" fill="{fill}"{s}{extra}/>')
    def line(self, a, b, w=SW, col=INK, extra=""):
        A, B = self.P(*a), self.P(*b)
        self.out.append(f'<line x1="{A[0]}" y1="{A[1]}" x2="{B[0]}" y2="{B[1]}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{extra}/>')
    def path(self, d, fill="none", w=SW, col=INK, extra=""):
        self.out.append(f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{extra}/>')
    # ---------- base ----------
    def plate(self, top="#E4ECEA", t=0.75):
        pw, pd = self.pw, self.pd
        self.poly([(0, pd, 0), (pw, pd, 0), (pw, pd, -t), (0, pd, -t)], C["plate"])
        self.poly([(pw, 0, 0), (pw, pd, 0), (pw, pd, -t), (pw, 0, -t)], shade(C["plate"], .78))
        self.poly([(0, 0, 0), (pw, 0, 0), (pw, pd, 0), (0, pd, 0)], top)
    def ground(self, ps, fill, z=0.0):
        self.poly([(x, y, z) for x, y in ps], fill)
    def water(self, ps, z=0.0, n=10):
        self.poly([(x, y, z) for x, y in ps], C["water"])
        xs = [p[0] for p in ps]; ys = [p[1] for p in ps]
        for _ in range(n):
            x = self.rnd.uniform(min(xs) + .6, max(xs) - 1.2); y = self.rnd.uniform(min(ys) + .6, max(ys) - .6)
            if self._inside(x, y, ps): self.line((x, y, z), (x + .7, y, z), 1, C["water2"])
    def _inside(self, x, y, ps):
        c = False; n = len(ps)
        for i in range(n):
            (x1, y1), (x2, y2) = ps[i], ps[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-9) + x1: c = not c
        return c
    # ---------- solids ----------
    def box(self, x, y, z, w, d, h, col, top=None, lines=None):
        self.poly([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], shade(col, .92))
        self.poly([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], shade(col, .74))
        self.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], top or shade(col, 1.08))
    def windows(self, x, y, z, w, d, h, rows, cols, face="front", col="#5F7F84", inset=.25, ww=.32, wh=.42, arch=False):
        """small windows on the front (+y) or right (+x) face"""
        for r in range(rows):
            zz = z + (r + .5) * h / rows - wh / 2
            for c in range(cols):
                t = (c + .5) / cols
                if face == "front":
                    cx = x + t * w; ps = [(cx - ww / 2, y + d, zz), (cx + ww / 2, y + d, zz), (cx + ww / 2, y + d, zz + wh), (cx - ww / 2, y + d, zz + wh)]
                else:
                    cy = y + t * d; ps = [(x + w, cy - ww / 2, zz), (x + w, cy + ww / 2, zz), (x + w, cy + ww / 2, zz + wh), (x + w, cy - ww / 2, zz + wh)]
                self.poly(ps, col if face == "front" else shade(col, .85), stroke=False)
    def gable(self, x, y, z, w, d, rh, col, along="x", e=.25):
        """pitched roof sitting on top of a w×d footprint at height z"""
        if along == "x":
            ym = y + d / 2
            self.poly([(x - e, y + d + e, z), (x + w + e, y + d + e, z), (x + w + e, ym, z + rh), (x - e, ym, z + rh)], col)
            self.poly([(x + w + e, y - e, z), (x + w + e, y + d + e, z), (x + w + e, ym, z + rh)], shade(col, .8))
        else:
            xm = x + w / 2
            self.poly([(xm, y - e, z + rh), (x + w + e, y - e, z), (x + w + e, y + d + e, z), (xm, y + d + e, z + rh)], shade(col, .82))
            self.poly([(x - e, y + d + e, z), (x + w + e, y + d + e, z), (xm, y + d + e, z + rh)], col)
    def hip(self, x, y, z, w, d, rh, col, e=.3):
        cx1, cx2 = x + min(w, d) / 2, x + w - min(w, d) / 2; ym = y + d / 2
        self.poly([(x - e, y + d + e, z), (x + w + e, y + d + e, z), (cx2, ym, z + rh), (cx1, ym, z + rh)], col)
        self.poly([(x + w + e, y - e, z), (x + w + e, y + d + e, z), (cx2, ym, z + rh)], shade(col, .8))
    def cnroof(self, x, y, z, w, d, rh, col, e=.55, lift=.35):
        """Minnan hip roof with upturned eaves and swallowtail ridge, ridge along x"""
        ym = y + d / 2; r1, r2 = x + d * .45, x + w - d * .45
        A, B = self.P(x - e, y + d + e, z + lift), self.P(x + w + e, y + d + e, z + lift)
        M = self.P(x + w / 2, y + d + e, z - .12)
        R2, R1 = self.P(r2, ym, z + rh), self.P(r1, ym, z + rh)
        self.path(f"M{A[0]},{A[1]} Q{M[0]},{M[1] + (M[1] - (A[1] + B[1]) / 2)} {B[0]},{B[1]} L{R2[0]},{R2[1]} L{R1[0]},{R1[1]} Z", fill=col)
        Cb = self.P(x + w + e, y - e, z + lift)
        Mr = self.P(x + w + e, ym, z - .1)
        self.path(f"M{B[0]},{B[1]} L{R2[0]},{R2[1]} L{Cb[0]},{Cb[1]} Q{Mr[0]},{Mr[1]} {B[0]},{B[1]} Z", fill=shade(col, .8))
        # ridge with short upturned swallowtails
        E1, E2 = self.P(r1 - .55, ym, z + rh + .4), self.P(r2 + .55, ym, z + rh + .4)
        self.path(f"M{E1[0]},{E1[1]} Q{R1[0] - 2},{R1[1]} {R1[0]},{R1[1]} L{R2[0]},{R2[1]} Q{R2[0] + 2},{R2[1]} {E2[0]},{E2[1]}", w=3, col=shade(col, .62))
    def dome(self, cx, cy, z, r, col):
        c = self.P(cx, cy, z); rx, ry = r * self.u * 1.2247, r * self.u * .7071
        self.path(f"M{c[0] - rx},{c[1]} A{rx},{ry} 0 0 0 {c[0] + rx},{c[1]} A{rx},{rx * 1.05} 0 0 0 {c[0] - rx},{c[1]} Z", fill=col)
        t = self.P(cx, cy, z + r * 1.25); self.line((cx, cy, z + r * 1.05), (cx, cy, z + r * 1.4))
    def cyl(self, cx, cy, z0, z1, r, col, top=None):
        c0, c1 = self.P(cx, cy, z0), self.P(cx, cy, z1); rx, ry = r * self.u * 1.2247, r * self.u * .7071
        self.path(f"M{c1[0] - rx},{c1[1]} L{c0[0] - rx},{c0[1]} A{rx},{ry} 0 0 0 {c0[0] + rx},{c0[1]} L{c1[0] + rx},{c1[1]} Z", fill=col)
        self.path(f"M{c1[0] + rx * .35},{c1[1] + ry * .95} L{c0[0] + rx * .35},{c0[1] + ry * .95} A{rx},{ry} 0 0 0 {c0[0] + rx},{c0[1]} L{c1[0] + rx},{c1[1]} Z", fill=shade(col, .82), w=0)
        self.out.append(f'<ellipse cx="{c1[0]}" cy="{c1[1]}" rx="{rx}" ry="{ry}" fill="{top or shade(col, 1.06)}" stroke="{INK}" stroke-width="{SW}"/>')
    def ring(self, cx, cy, z, r, col=INK, w=1.1, front=True):
        c = self.P(cx, cy, z); rx, ry = r * self.u * 1.2247, r * self.u * .7071
        self.path(f"M{c[0] - rx},{c[1]} A{rx},{ry} 0 0 0 {c[0] + rx},{c[1]}", col=col, w=w)
    # ---------- nature ----------
    def tree(self, x, y, s=1.0, col=None, z=0):
        col = col or C["tree"]; b = self.P(x, y, z); t = self.P(x, y, z + .9 * s)
        self.line((x, y, z), (x, y, z + .9 * s), 2, C["trunk"])
        r = 9 * s
        self.out.append(f'<circle cx="{t[0]}" cy="{t[1] - r * .55}" r="{r}" fill="{col}" stroke="{INK}" stroke-width="{SW}"/>')
        self.out.append(f'<circle cx="{t[0] + r * .32}" cy="{t[1] - r * .35}" r="{r * .55}" fill="{shade(col, .85)}"/>')
    def bush(self, x, y, s=1.0, col=None, z=0):
        p = self.P(x, y, z); col = col or C["tree2"]; r = 5 * s
        self.out.append(f'<ellipse cx="{p[0]}" cy="{p[1] - r * .55}" rx="{r * 1.3}" ry="{r}" fill="{col}" stroke="{INK}" stroke-width="{SW}"/>')
    def palm(self, x, y, h=2.6, z=0):
        b, t = self.P(x, y, z), self.P(x + .25, y - .15, z + h)
        self.path(f"M{b[0]},{b[1]} Q{b[0] + 4},{(b[1] + t[1]) / 2} {t[0]},{t[1]}", w=2.2, col=C["trunk"])
        for a in range(0, 360, 60):
            dx, dy = math.cos(math.radians(a)) * 11, math.sin(math.radians(a)) * 5 + 3
            self.path(f"M{t[0]},{t[1]} q{dx * .5},{dy * .3 - 6} {dx},{dy}", w=2.6, col=C["tree2"])
    def rock(self, x, y, s=1.0, z=0, col=None):
        col = col or C["rock"]; p = self.P(x, y, z); r = 14 * s; k = self.rnd.uniform(.85, 1.15)
        d = f"M{p[0] - r},{p[1]} Q{p[0] - r * 1.05},{p[1] - r * .9 * k} {p[0] - r * .2},{p[1] - r * 1.1 * k} Q{p[0] + r * .8},{p[1] - r * 1.2} {p[0] + r},{p[1] - r * .2} Q{p[0] + r * .5},{p[1] + r * .35} {p[0] - r},{p[1]} Z"
        self.path(d, fill=col)
        self.path(f"M{p[0] + r * .15},{p[1] - r * 1.05 * k} Q{p[0] + r * .9},{p[1] - r * .9} {p[0] + r},{p[1] - r * .2} Q{p[0] + r * .5},{p[1] + r * .3} {p[0] + r * .1},{p[1] + r * .1}", fill=shade(col, .82), w=0)
    def boat(self, x, y, col, tarp=None, along="x", z=0):
        L, Wd = (2.0, .8) if along == "x" else (.8, 2.0)
        hull = [(x, y, z), (x + L, y, z), (x + L, y + Wd, z), (x, y + Wd, z)]
        if along == "x":
            self.poly([(x - .3, y + Wd / 2, z + .35), (x, y + Wd, z + .35), (x + L, y + Wd, z + .35), (x + L + .4, y + Wd / 2, z + .4), (x + L, y + Wd, z), (x, y + Wd, z)], shade(col, .9))
            self.poly([(x - .3, y + Wd / 2, z + .35), (x, y, z + .35), (x + L, y, z + .35), (x + L + .4, y + Wd / 2, z + .4), (x + L, y + Wd, z + .35), (x, y + Wd, z + .35)], shade(col, 1.12))
            if tarp: self.box(x + .5, y + .15, z + .35, 1.0, Wd - .3, .4, tarp)
        else:
            self.poly([(x + Wd / 2, y - .3, z + .35), (x + Wd, y, z + .35), (x + Wd, y + L, z + .35), (x + Wd / 2, y + L + .4, z + .4), (x + Wd, y + L, z), (x + Wd, y, z)], shade(col, .78))
            self.poly([(x + Wd / 2, y - .3, z + .35), (x, y, z + .35), (x, y + L, z + .35), (x + Wd / 2, y + L + .4, z + .4), (x + Wd, y + L, z + .35), (x + Wd, y, z + .35)], shade(col, 1.12))
            if tarp: self.box(x + .15, y + .5, z + .35, Wd - .3, 1.0, .4, tarp)
    def rail(self, a, b, z, h=.35, n=8, col=INK):
        self.line((a[0], a[1], z + h), (b[0], b[1], z + h), 1, col)
        for i in range(n + 1):
            t = i / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            self.line((x, y, z), (x, y, z + h), .8, col)
    def person(self, x, y, col="#D9A441", z=0):
        p = self.P(x, y, z); self.out.append(f'<rect x="{p[0] - 1.6}" y="{p[1] - 7}" width="3.2" height="6" rx="1.4" fill="{col}"/><circle cx="{p[0]}" cy="{p[1] - 8.6}" r="1.7" fill="#6B5446"/>')
    def svg(self, title):
        y0 = max(0, self.miny - 22); h = self.maxy - y0 + 6
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {y0:.0f} {self.W} {h:.0f}" role="img" aria-label="{title}">'
                + "".join(self.out) + "</svg>")
