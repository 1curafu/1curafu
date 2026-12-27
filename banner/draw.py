"""python3 draw.py     Writes the drawings of the page as SVG: one brush line each, drawn once when the page opens. Needs numpy.
A drawing is a list of strokes that follow each other; inside a stroke the line is smooth, between strokes it has a corner."""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))


def smooth(P, m=26):
    P = np.array(P, float)
    if len(P) == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, m)[:, None]
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; C = []
    for i in range(1, len(P) - 2):
        a, b, c, d = t[i - 1:i + 3]; u = np.linspace(b, c, m)[:, None]; p, q, r, s = P[i - 1:i + 3]
        A = (b - u) / (b - a) * p + (u - a) / (b - a) * q; B = (c - u) / (c - b) * q + (u - b) / (c - b) * r; D = (d - u) / (d - c) * r + (u - c) / (d - c) * s
        E = (c - u) / (c - a) * A + (u - a) / (c - a) * B; F = (d - u) / (d - b) * B + (u - b) / (d - b) * D
        C.append((c - u) / (c - b) * E + (u - b) / (c - b) * F)
    return np.vstack(C)


def line(strokes, step, soft, thin, thick, fade):
    C = np.vstack([smooth(s) for s in strokes]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    keep = np.r_[True, np.diff(d) > 1e-9]; C, d = C[keep], d[keep]; g = np.linspace(0, d[-1], int(d[-1] / step)); x, y = np.interp(g, d, C[:, 0]), np.interp(g, d, C[:, 1])
    def blur(v, w): h = np.hanning(w + 2)[1:-1]; return np.convolve(np.pad(v, w // 2, 'edge'), h / h.sum(), 'valid')
    w = int(soft / step) | 1; x, y = blur(x, w), blur(y, w); k = blur(np.clip(-np.gradient(y, g), 0, 1) ** 1.6, int(soft * 2.2 / step) | 1)
    r = thin + (thick - thin) * k
    if fade: r *= np.clip(np.minimum(g, g[-1] - g) / fade, 0, 1) ** .8
    return x, y, np.maximum(r, .002)


def svg(name, strokes, size, scale, origin, seconds, delay=0., thin=.013, thick=.046, soft=.06, fade=0., labels=(), dots=(), bars=()):
    x, y, r = line(strokes, .012, soft, thin, thick, fade); X, Y, R = origin[0] + x * scale, origin[1] - y * scale, r * scale
    tx, ty = np.gradient(X), np.gradient(Y); n = np.hypot(tx, ty); nx, ny = -ty / n, tx / n; f = lambda a, b: ' '.join('%.1f %.1f' % q for q in zip(a, b))
    quads = [np.r_[np.c_[X[i:i + 9] + nx[i:i + 9] * R[i:i + 9], Y[i:i + 9] + ny[i:i + 9] * R[i:i + 9]], np.c_[X[i:i + 9] - nx[i:i + 9] * R[i:i + 9], Y[i:i + 9] - ny[i:i + 9] * R[i:i + 9]][::-1]] for i in range(0, len(X) - 1, 8)]
    # short overlapping pieces instead of one outline: an outline that crosses itself would leave holes
    body = 'M' + 'ZM'.join(f(q[:, 0], q[:, 1]) for q in quads) + 'Z'; L = float(np.hypot(np.diff(X), np.diff(Y)).sum()) + 4
    for theme, ink, quiet in (('light', '#1f2328', '#59636e'), ('dark', '#f0f6fc', '#9198a1')):
        more = [f'<circle cx="{origin[0] + a * scale:.1f}" cy="{origin[1] - b * scale:.1f}" r="{thick * .95 * scale:.1f}"/>' for a, b in dots] + [f'<path d="M{origin[0] + a * scale:.1f} {origin[1] - b * scale:.1f}L{origin[0] + c * scale:.1f} {origin[1] - d * scale:.1f}" stroke-width="{thick * scale:.1f}"/>' for (a, b), (c, d) in bars]
        more = f'<g class="q" fill="{ink}" stroke="{ink}" stroke-width="0" stroke-linecap="round">{"".join(more)}</g>' if more else ''
        words = more + ''.join(f'<text x="{a:.0f}" y="{b:.0f}" font-size="{z}" text-anchor="{w}" fill="{quiet}" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif">{t}</text>' for a, b, z, w, t in labels)
        s = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size[0]} {size[1]}" width="{size[0]}" height="{size[1]}"><style>.p{{stroke-dasharray:{L:.0f};animation:d {seconds}s {delay}s cubic-bezier(.45,.05,.35,1) both}}@keyframes d{{from{{stroke-dashoffset:{L:.0f}}}to{{stroke-dashoffset:0}}}}.q{{animation:q .5s {delay + seconds:.1f}s both}}@keyframes q{{from{{opacity:0}}}}@media(prefers-reduced-motion:reduce){{.p,.q{{animation:none}}}}</style><mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{size[0]}" height="{size[1]}"><path class="p" d="M{f(X[::3], Y[::3])}" fill="none" stroke="#fff" stroke-width="{max(R) * 2 + 3:.1f}" stroke-linecap="round" stroke-linejoin="round"/></mask><path mask="url(#m)" fill="{ink}" stroke="{ink}" stroke-width=".6" stroke-linejoin="round" d="{body}"/>{words}</svg>'''
        open(os.path.join(HERE, f'{name}-{theme}.svg'), 'w').write(s)


def at(dx, strokes, k=1.): return [[(dx + x * k, y * k) for x, y in s] for s in strokes]


CLOUD = [[(-.9, .95), (-.3, .9), (.62, .92)], [(.62, .92), (.95, 1.05), (1.0, 1.35), (.72, 1.52), (.5, 1.48)], [(.5, 1.48), (.42, 1.85), (.02, 1.98), (-.32, 1.72)],
         [(-.32, 1.72), (-.62, 1.78), (-.78, 1.5)], [(-.78, 1.5), (-1.12, 1.42), (-1.18, 1.06), (-.85, .82), (-.3, .45), (.5, .08), (1.3, .0)]]
SWEATER = [[(-1.5, .0), (-.64, .04)], [(-.64, .04), (0, .0), (.64, .04)], [(.64, .04), (.69, .5), (.63, 1.12)], [(.63, 1.12), (.8, .7), (.93, .2)], [(.93, .2), (1.22, .27)],
           [(1.22, .27), (1.14, 1.0), (.92, 1.62), (.72, 1.8), (.33, 1.96)], [(.33, 1.96), (.2, 1.76), (0, 1.69), (-.2, 1.76), (-.33, 1.96)], [(-.33, 1.96), (-.72, 1.8), (-.92, 1.62), (-1.14, 1.0), (-1.22, .27)],
           [(-1.22, .27), (-.93, .2)], [(-.93, .2), (-.8, .7), (-.63, 1.12)], [(-.63, 1.12), (-.69, .6), (-.65, .24)], [(-.65, .24), (0, .2), (.65, .24)], [(.65, .24), (.78, .06), (1.5, .0)]]
TROUSERS = [[(-1.3, .0), (-.62, .02)], [(-.62, .02), (-.58, 1.0), (-.4, 1.95)], [(-.4, 1.95), (0, 1.91), (.4, 1.95)], [(.4, 1.95), (.58, 1.0), (.62, .02)], [(.62, .02), (.18, .0)], [(.18, .0), (.14, .6), (.0, 1.22)],
            [(.0, 1.22), (-.14, .6), (-.18, .0)], [(-.18, .0), (-.58, .03)], [(-.58, .03), (-.4, -.14), (.2, -.16), (.8, -.06), (1.3, .0)]]
SHOE = [[(-1.6, .0), (-.9, .0)], [(-.9, .0), (-.95, .35), (-.86, .82)], [(-.86, .82), (-.62, .68), (-.38, .7), (-.2, .9)], [(-.2, .9), (.05, .66), (.4, .46), (.78, .4), (1.0, .24), (1.0, .0)], [(1.0, .0), (.1, -.02), (-.88, .0)],
        [(-.88, .0), (-.92, .16)], [(-.92, .16), (.1, .15), (1.0, .17)], [(1.0, .17), (1.2, .02), (2.2, .0), (3.6, .06)]]
FIT = [[(-3.6, .1), (-2.4, .02), (-1.6, .3), (-.9, .95)]] + CLOUD + at(3.1, SWEATER) + at(6.15, TROUSERS) + at(9.2, SHOE)

def path(P, r=.13):                                                      # straight sides, corners rounded by r
    P = np.array(P, float); out, a = [], P[0]
    for p, q in zip(P[1:-1], P[2:]):
        u, v = (p - a) / np.linalg.norm(p - a), (q - p) / np.linalg.norm(q - p); s, e = p - u * r, p + v * r; t = np.linspace(0, 1, 9)[:, None]
        out += [[tuple(a), tuple(s)], [tuple(w) for w in (1 - t) ** 2 * s + 2 * t * (1 - t) * p + t ** 2 * e]]; a = e
    return out + [[tuple(a), tuple(P[-1])]]


PARITY = path([(.35, .32), (0, .32), (0, 1), (.7, 1), (.7, .32), (.3, .32)]) + [[(.3, .32), (.32, .5)]] + path([(.32, .5), (.32, .68), (1.02, .68), (1.02, 0), (.32, 0), (.32, .52)])
ISLAND = [[(-.12, .12), (.06, .12)]] + path([(.06, .12), (.06, .9), (.48, .9)], .1) + path([(.48, .9), (.48, .79), (.76, .79), (.76, .9)], .05) + path([(.76, .9), (1.18, .9), (1.18, .12)], .1) + [[(1.18, .12), (1.36, .12)]] + path([(1.36, .12), (1.36, .02), (-.12, .02), (-.12, .12)], .05)
CUBE = [[(.5, .0), (.04, .24)], [(.04, .24), (.04, .76)], [(.04, .76), (.5, 1.0)], [(.5, 1.0), (.96, .76)], [(.96, .76), (.5, .52)], [(.5, .52), (.04, .76)], [(.04, .76), (.5, .52)], [(.5, .52), (.5, .0)], [(.5, .0), (.96, .24)], [(.96, .24), (.96, .76)]]
EASE = [[(.0, .12), (.12, .24)], [(.12, .24), (.24, .12)], [(.24, .12), (.12, .0)], [(.12, .0), (.0, .12)], [(.0, .12), (.12, .24)], [(.12, .24), (.24, .12)], [(.24, .12), (.5, .16), (.52, .84), (.76, .88)], [(.76, .88), (.88, 1.0)], [(.88, 1.0), (1.0, .88)], [(1.0, .88), (.88, .76)], [(.88, .76), (.76, .88)]]

if __name__ == '__main__':
    from line import write, SLANT, THIN, THICK
    P, D, B, end = write('Mykhailo Khimich'); lean = lambda q: (q[0] + SLANT * q[1], q[1]); k = 1600 / (end + 5.2)
    svg('name', [[lean(q) for q in P]], (1600, round(4.5 * k)), k, (2.4 * k, 2.8 * k), 3.6, .2, thin=THIN, thick=THICK, soft=.13, fade=2., dots=[lean(q) for q in D])
    P, D, B, end = write('TypeScript Swift Python C#', 1.5); lean = lambda q: (q[0] + SLANT * q[1], q[1]); k = 1600 / (end + 5.2)
    svg('languages', [[lean(q) for q in P]], (1600, round(4.1 * k)), k, (2.4 * k, 2.6 * k), 5, .6, thin=THIN + .004, thick=THICK + .004, soft=.13, fade=2., dots=[lean(q) for q in D], bars=[[lean(q) for q in b] for b in B])
    svg('fitcheck', FIT, (1600, 330), 97, (350, 268), 5.5, .4, fade=2.4)
    for i, (n, s) in enumerate((('parity', PARITY), ('agent-island', ISLAND), ('blender', CUBE), ('after-effects', EASE))):
        svg(n, s, (120, 104), 76, (12 if n == 'agent-island' else 20, 90), 1.6, 1 + i * .5, thin=.018, thick=.042, soft=.03)
