"""Turns the raw renders into the pictures of the widget. Usage: python finish.py <folder of renders> <folder art>"""
import sys, os
from PIL import Image, ImageChops, ImageFilter

src, dst = sys.argv[1:3]
os.makedirs(dst, exist_ok=True)


def ramp(size, edge):          # 0 at the border, 255 from `edge` pixels inside it
    w, h = size
    row = Image.new('L', (w, 1)); row.putdata([min(255, int(255 * min(x, w - 1 - x) / edge)) for x in range(w)])
    col = Image.new('L', (1, h)); col.putdata([min(255, int(255 * min(y, h - 1 - y) / edge)) for y in range(h)])
    return ImageChops.multiply(row.resize(size), col.resize(size))


for name in ('taichung', 'taipei', 'hanoi', 'saigon'):
    for part in ('day', 'night'):
        im = Image.open(f'{src}/{name}-{part}.png').convert('RGBA')
        r, g, b, a = im.split()
        a = a.point([0 if v < 10 else min(255, round((v - 10) * 255 / 245)) for v in range(256)])     # no haze from the shadow on the floor
        a = ImageChops.multiply(a, ramp(im.size, 40))        # the shadow fades out before the border
        im = Image.merge('RGBA', (r, g, b, a))
        im.crop((0, round(im.width * 0.85 / 19), im.width, im.height)).save(f'{dst}/{name}-{part}.png', optimize=True)

for n in '12':
    im = Image.open(f'{src}/cloud{n}.png').convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
    w = 300; im = im.resize((w - 20, round(im.height * (w - 20) / im.width)), Image.LANCZOS)
    box = Image.new('RGBA', (w, 180), (255, 255, 255, 0)); box.paste(im, (10, 170 - im.height))
    r, g, b, a = box.split(); a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(2.2))
    shade = Image.new('L', (1, 180)); shade.putdata([255 - int(46 * max(0, (y - 70) / 110)) for y in range(180)]); shade = shade.resize(box.size)
    for part, tint in (('day', (1, 1, 1)), ('night', (0.36, 0.42, 0.58))):
        px = [ImageChops.multiply(Image.blend(c, Image.new('L', c.size, 255), 0.25), shade).point(lambda v, k=k: int(v * k)) for c, k in zip((r, g, b), tint)]
        Image.merge('RGBA', (*px, a)).save(f'{dst}/cloud{n}-{part}.png', optimize=True)
