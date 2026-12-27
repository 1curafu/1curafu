"""python3 project.py FOLDER     Headers (SVG, light and dark) and social covers (PNG) of the projects, in the line of the profile page. Needs numpy and pillow."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
import draw
from draw import path, line, svg
IN, OUT = lambda x, y: [[(-4.9, .12), (-3.2, -.02), (-1.4, .0), (x, y)]], lambda x, y: [[(x, y), (x + 1.5, .0), (x + 3.2, -.03), (5.9, .1)]]
A = {
    'parity': ('Parity', 'See what changed between the design and the build', IN(0, .32) + path([(0, .32), (0, 1), (.7, 1), (.7, .32), (.02, .32)]) + [[(.02, .32), (.32, .32)]] + path([(.32, .32), (.32, .68), (1.02, .68), (1.02, .0), (.32, .0), (.32, .3)]) + [[(.32, .3), (.32, .0)]] + OUT(.32, .0)),
    'agent-island': ('Agent Island', 'Answer your coding agents from the MacBook notch', IN(-.05, .0) + path([(-.05, .0), (-.05, .9), (.42, .9)], .1) + path([(.42, .9), (.42, .78), (.7, .78), (.7, .9)], .05) + path([(.7, .9), (1.17, .9), (1.17, .0)], .1) + OUT(1.17, .0)),
    'blender-3d-video': ('Blender 3D and Video', 'Describe a scene, get a finished render', IN(.04, .24) + [[(.04, .24), (.04, .76)], [(.04, .76), (.5, 1.0)], [(.5, 1.0), (.96, .76)], [(.96, .76), (.5, .52)], [(.5, .52), (.04, .76)], [(.04, .76), (.5, .52)], [(.5, .52), (.5, .0)], [(.5, .0), (.04, .24)], [(.04, .24), (.5, .0)], [(.5, .0), (.96, .24)], [(.96, .24), (.96, .76)], [(.96, .76), (.96, .24)]] + OUT(.96, .24)),
    'after-effects-video': ('After Effects Video', 'Describe a video, get an editable project', IN(.0, .12) + [[(.0, .12), (.12, .24)], [(.12, .24), (.24, .12)], [(.24, .12), (.12, .0)], [(.12, .0), (.0, .12)], [(.0, .12), (.12, .24)], [(.12, .24), (.24, .12)], [(.24, .12), (.5, .16), (.52, .84), (.76, .88)], [(.76, .88), (.88, 1.0)], [(.88, 1.0), (1.0, .88)], [(1.0, .88), (.88, .76)], [(.88, .76), (.76, .88)], [(.76, .88), (.88, 1.0)], [(.88, 1.0), (1.0, .88)]] + OUT(1.0, .88)),
}
STYLE = dict(thin=.011, thick=.033, soft=.03, fade=2.)
if __name__ == '__main__':
    root = os.path.abspath(sys.argv[1]); font = lambda size, w: (lambda f: (f.set_variation_by_name(w), f)[1])(ImageFont.truetype('/System/Library/Fonts/SFNS.ttf', size))
    for name, (title, text, strokes) in A.items():
        draw.HERE = os.path.join(root, name); os.makedirs(draw.HERE, exist_ok=True)
        svg('line', strokes, (1600, 220), 148, (726, 186), 3.2, .3, **STYLE)
        im = Image.new('RGB', (2560, 1280), '#ffffff'); d = ImageDraw.Draw(im); S, X, Y = 420, 1280 - 215, 640
        for a, b, r in zip(*line(strokes, .0015, STYLE['soft'], STYLE['thin'], STYLE['thick'], 0)): a, b, r = X + a * S, Y - b * S, r * S; d.ellipse((a - r, b - r, a + r, b + r), fill='#1f2328')
        d.text((1280, 860), title, font=font(128, 'Bold'), fill='#1f2328', anchor='mm'); d.text((1280, 1010), text, font=font(56, 'Regular'), fill='#59636e', anchor='mm')
        im.resize((1280, 640), Image.LANCZOS).save(os.path.join(draw.HERE, 'cover.png'), optimize=True)
