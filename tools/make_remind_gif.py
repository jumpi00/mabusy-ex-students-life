"""Animated GIF for the reminder email: a friends list where a cursor goes to 'You'
and hovers 'Unfriend'. Black on white, Geist Mono, like the site."""
import sys
from PIL import Image, ImageDraw, ImageFont

FONT, OUT = sys.argv[1], sys.argv[2]
S = 2                      # retina
W, H = 560 * S, 260 * S
f_label = ImageFont.truetype(FONT, 13 * S)
f_row = ImageFont.truetype(FONT, 22 * S)
f_btn = ImageFont.truetype(FONT, 16 * S)
f_cap = ImageFont.truetype(FONT, 15 * S)
BLACK, WHITE, GREY = 0, 255, 118

ROWS = ['Friend · uploaded', 'Friend · uploaded', 'Friend · uploaded', 'Friend · uploaded', 'You']
X0, Y0, RH = 24 * S, 52 * S, 34 * S
you_y = Y0 + RH * 4
BTN = (300 * S, you_y - 4 * S, 460 * S, you_y + 26 * S)


def cursor(d, x, y):
    s = S * 1.1
    pts = [(0, 0), (0, 17), (4, 13), (7, 20), (10, 19), (7, 12), (12, 12)]
    poly = [(x + px * s, y + py * s) for px, py in pts]
    d.polygon(poly, fill=BLACK, outline=WHITE)
    d.line(poly + [poly[0]], fill=WHITE, width=1)


def frame(cx, cy, row_on=False, btn=False, btn_inv=False, cap=''):
    im = Image.new('L', (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.text((X0, 18 * S), '[Giampi’s friends]', font=f_label, fill=GREY)
    for i, name in enumerate(ROWS):
        y = Y0 + RH * i
        if name == 'You' and row_on:
            d.rectangle((X0 - 8 * S, y - 5 * S, 270 * S, y + 27 * S), fill=BLACK)
            d.text((X0, y), '● You', font=f_row, fill=WHITE)
        else:
            d.text((X0, y), f'● {name}', font=f_row, fill=BLACK)
    if btn:
        d.rectangle(BTN, fill=BLACK if btn_inv else WHITE, outline=BLACK, width=S)
        d.text((BTN[0] + 18 * S, BTN[1] + 6 * S), 'Unfriend →', font=f_btn, fill=WHITE if btn_inv else BLACK)
    if cap:
        d.text((X0, H - 30 * S), cap, font=f_cap, fill=BLACK)
    cursor(d, cx, cy)
    return im


frames, durs = [], []
def add(im, ms):
    frames.append(im.convert('P', palette=Image.ADAPTIVE, colors=8)); durs.append(ms)

start, row = (500 * S, 40 * S), (200 * S, you_y + 10 * S)
add(frame(*start), 700)
for t in range(1, 9):                       # cursor glides to "You"
    k = t / 8; k = k * k * (3 - 2 * k)
    add(frame(start[0] + (row[0] - start[0]) * k, start[1] + (row[1] - start[1]) * k), 60)
add(frame(*row, row_on=True), 450)
add(frame(*row, row_on=True, btn=True), 500)
bt = (380 * S, you_y + 12 * S)
for t in range(1, 7):                       # ...then to "Unfriend"
    k = t / 6
    add(frame(row[0] + (bt[0] - row[0]) * k, row[1] + (bt[1] - row[1]) * k, row_on=True, btn=True), 60)
for i in range(3):                          # hesitates
    add(frame(*bt, row_on=True, btn=True, btn_inv=True), 260)
    add(frame(*bt, row_on=True, btn=True), 260)
msg = 'Upload your stuff and nobody gets hurt.'
for n in range(2, len(msg) + 1, 2):          # caption types in
    add(frame(*bt, row_on=True, btn=True, btn_inv=True, cap=msg[:n]), 45)
add(frame(*bt, row_on=True, btn=True, btn_inv=True, cap=msg), 2600)

frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True, disposal=1)
print('frames', len(frames))
