"""python3 make.py FRAMES_FOLDER     Turns the matte frames into the four banner files. Needs pillow."""
import glob, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); FRAMES = sorted(f for f in glob.glob(os.path.join(sys.argv[1], '*.png')) if os.path.basename(f)[:4].isdigit() and '_part' not in f)
for name, ink in (('light', (31, 35, 40)), ('dark', (240, 246, 252))):      # GitHub's own text colours
    ims = []
    for f in FRAMES:
        im = Image.new('RGBA', (1600, 360), ink + (0,)); im.putalpha(Image.open(f).convert('L')); ims.append(im)
    ims[0].save(os.path.join(HERE, f'still-{name}.png'), optimize=True)
    d = [2800] + [round((i + 1) * 100 / 3) - round(i * 100 / 3) for i in range(1, len(ims))]
    ims[0].save(os.path.join(HERE, f'banner-{name}.webp'), save_all=True, append_images=ims[1:], duration=d, loop=0, quality=60, alpha_quality=70, method=4, minimize_size=False, kmax=60)
    print(name, len(ims), 'frames', sum(d) / 1000, 's', os.path.getsize(os.path.join(HERE, f'banner-{name}.webp')) // 1024, 'KB')
