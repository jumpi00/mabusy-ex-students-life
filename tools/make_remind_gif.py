"""Animated GIF for the reminder email: Giampi's friends list, everyone has uploaded
except 'You'; the cursor goes to You and hovers 'Unfriend'. The whole composition is
centred in the frame. Usage: python make_remind_gif.py GeistMono.ttf out.gif"""
import sys
from PIL import Image, ImageDraw, ImageFont

FONT, OUT = sys.argv[1], sys.argv[2]
S = 2                      # retina
W, H = 560 * S, 260 * S
f_label = ImageFont.truetype(FONT, 13 * S)
f_row = ImageFont.truetype(FONT, 22 * S)
f_btn = ImageFont.truetype(FONT, 16 * S)
f_cap = ImageFont.truetype(FONT, 15 * S)
BLACK, WHITE, GREY, RED = (0, 0, 0), (255, 255, 255), (118, 118, 118), (225, 6, 0)

ROWS = ['Friend · uploaded'] * 4 + ['You']
RW, GAP, BW = 260 * S, 28 * S, 150 * S          # list width, gap, button width
GX = (W - (RW + GAP + BW)) // 2                  # left edge of the centred group
RH, ROW_H = 34 * S, 30 * S                       # row pitch, highlight height
LABEL_Y = 20 * S
Y0 = 50 * S                                      # top of first row box
you_top = Y0 + RH * 4
BTN = (GX + RW + GAP, you_top, GX + RW + GAP + BW, you_top + ROW_H)
CAP_Y = you_top + ROW_H + 26 * S                 # caption centre line


def cursor(d, x, y):
    s = S * 1.1
    pts = [(0, 0), (0, 17), (4, 13), (7, 20), (10, 19), (7, 12), (12, 12)]
    poly = [(x + px * s, y + py * s) for px, py in pts]
    d.polygon(poly, fill=BLACK, outline=WHITE)
    d.line(poly + [poly[0]], fill=WHITE, width=1)


def frame(cx, cy, row_on=False, btn=False, btn_inv=False, cap=''):
    im = Image.new('RGB', (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.text((GX, LABEL_Y), '[Giampi’s friends]', font=f_label, fill=GREY)
    for i, name in enumerate(ROWS):
        top = Y0 + RH * i
        mid = top + ROW_H / 2
        on = name == 'You' and row_on
        if on:
            d.rectangle((GX, top, GX + RW, top + ROW_H), fill=RED)
        d.text((GX + 10 * S, mid), f'● {name}', font=f_row, fill=WHITE if on else BLACK, anchor='lm')
    if btn:
        d.rectangle(BTN, fill=RED if btn_inv else WHITE, outline=RED, width=S * 2)
        d.text(((BTN[0] + BTN[2]) / 2, (BTN[1] + BTN[3]) / 2), 'Unfriend →', font=f_btn,
               fill=WHITE if btn_inv else RED, anchor='mm')
    if cap:
        full = f_cap.getlength(MSG)              # keep the typed text anchored where the full line starts
        d.text(((W - full) / 2, CAP_Y), cap, font=f_cap, fill=RED, anchor='lm')
    cursor(d, cx, cy)
    return im


MSG = 'Upload your stuff and nobody gets hurt.'
frames, durs = [], []
def add(im, ms):
    frames.append(im.convert('P', palette=Image.ADAPTIVE, colors=16)); durs.append(ms)

start = (W - 40 * S, 20 * S)
row = (GX + RW - 70 * S, you_top + ROW_H / 2)
bt = ((BTN[0] + BTN[2]) / 2 + 20 * S, (BTN[1] + BTN[3]) / 2)
add(frame(*start), 700)
for t in range(1, 9):                       # cursor glides to "You"
    k = t / 8; k = k * k * (3 - 2 * k)
    add(frame(start[0] + (row[0] - start[0]) * k, start[1] + (row[1] - start[1]) * k), 60)
add(frame(*row, row_on=True), 450)
add(frame(*row, row_on=True, btn=True), 500)
for t in range(1, 7):                       # ...then to "Unfriend"
    k = t / 6
    add(frame(row[0] + (bt[0] - row[0]) * k, row[1] + (bt[1] - row[1]) * k, row_on=True, btn=True), 60)
for i in range(6):                          # hesitates, nervously
    add(frame(*bt, row_on=True, btn=True, btn_inv=True), 140)
    add(frame(*bt, row_on=True, btn=True), 140)
for n in range(2, len(MSG) + 1, 2):         # caption types in
    add(frame(*bt, row_on=True, btn=True, btn_inv=True, cap=MSG[:n]), 45)
add(frame(*bt, row_on=True, btn=True, btn_inv=True, cap=MSG), 2600)

frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True, disposal=1)
print('frames', len(frames))
