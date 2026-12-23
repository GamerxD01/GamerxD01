"""Tiny voxel + pixel-text toolkit. Standard library only."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
_fonts = json.load(open(os.path.join(HERE, "glyphs.json"), encoding="utf-8"))


def width(s, size, font="pix"):
    f = _fonts[font]
    return sum(f["g"].get(c, f["g"]["?"])[0] for c in s) * size / f["upm"]


def text(s, x, y, size, fill, font="pix", anchor="start", extra=""):
    """Text as outlines, so it looks the same on every machine."""
    f = _fonts[font]
    k = size / f["upm"]
    if anchor != "start":
        x -= width(s, size, font) * (0.5 if anchor == "middle" else 1)
    out, cx = [], 0
    for c in s:
        adv, d = f["g"].get(c, f["g"]["?"])
        if d:
            out.append(f'<path transform="translate({cx:g})" d="{d}"/>')
        cx += adv
    return (f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" {extra}>'
            + "".join(out) + "</g>")


def shade(c, k):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    m = (lambda v: v * k) if k <= 1 else (lambda v: v + (255 - v) * (k - 1))
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(m(v)))) for v in (r, g, b))


class Iso:
    def __init__(self, ox, oy, w=32, h=None, up=None):
        self.o, self.w, self.h = (ox, oy), w, h or w / 2
        self.up = up or w * 1.1

    def p(self, x, y, z=0):
        return (self.o[0] + (x - y) * self.w, self.o[1] + (x + y) * self.h - z * self.up)

    def poly(self, pts, fill, extra=""):
        s = " ".join("%.1f,%.1f" % self.p(*q) for q in pts)
        return f'<polygon points="{s}" fill="{fill}" stroke="{fill}" stroke-width=".6" {extra}/>'

    def box(self, x, y, z, c, dx=1, dy=1, dz=1, top=None, faces="tlr", lk=.8, rk=.62):
        X, Y, Z = x + dx, y + dy, z + dz
        o = ""
        if "l" in faces:
            o += self.poly([(x, Y, Z), (X, Y, Z), (X, Y, z), (x, Y, z)], shade(c, lk))
        if "r" in faces:
            o += self.poly([(X, y, Z), (X, Y, Z), (X, Y, z), (X, y, z)], shade(c, rk))
        if "t" in faces:
            o += self.poly([(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], top or c)
        return o


def svg(w, h, body, css="", title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">'
            f"<title>{title}</title><style>{css}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
            f"{body}</svg>\n")
