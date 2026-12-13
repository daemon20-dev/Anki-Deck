import sys
from PIL import Image, ImageEnhance, ImageOps
U='/mnt/user-data/uploads/'
# (source, thumb box on the 394x700 copy, output size)
jobs = {
 'athens':   ('28550168-image.png', (142, 300, 277, 453), (208, 236)),
 'diogenes': ('28550168-image.png', (222, 452, 362, 611), (208, 236)),
 'icarus':   ('719dade9-image.png', (118, 40, 258, 507), (156, 520)),
 'apoth':    ('ef344be3-image.png', (186, 172, 326, 639), (156, 520)),
}
pal = [(5,11,22),(92,69,50),(168,69,43),(201,162,79),(240,231,211)]
def gmap(im):
    g = ImageOps.grayscale(im)
    lut = []
    for c in range(3):
        for v in range(256):
            t = v/255*(len(pal)-1); i = min(int(t), len(pal)-2); u = t-i
            lut.append(round(pal[i][c]*(1-u)+pal[i+1][c]*u))
    return Image.merge('RGB',[g,g,g]).point(lut)
mix = float(sys.argv[1]) if len(sys.argv)>1 else .25
for k,(src,box,size) in jobs.items():
    im = Image.open(U+src).convert('RGB')
    s = im.width/394
    im = im.crop(tuple(round(v*s) for v in box)).resize(size, Image.LANCZOS)
    out = Image.blend(im, gmap(im), mix)
    out = ImageEnhance.Contrast(out).enhance(1.06)
    out.save(f'{k}.webp', quality=62, method=6)
    out.save(f'{k}.png')
    import os; print(k, out.size, os.path.getsize(f'{k}.webp'))
