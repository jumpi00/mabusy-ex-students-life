"""Alarm banner for the reminder email (no spinning parts): yellow/black hazard tape sliding
along the top, the background switching red/black in step with the label, UPLOAD ALARM, a blinking 'N DAYS LEFT'
and a ticker scrolling along the bottom.
Usage: python make_alarm_gif.py GeistMono.ttf out_dir   → alarm-2.gif, alarm-1.gif"""
import sys
from PIL import Image, ImageDraw, ImageFont

FONT, OUT = sys.argv[1], sys.argv[2]
S = 2
W, H = 560 * S, 200 * S
RED, BLACK, WHITE, YELLOW = (225, 6, 0), (0, 0, 0), (255, 255, 255), (255, 214, 0)
f_big = ImageFont.truetype(FONT, 46 * S)
f_mid = ImageFont.truetype(FONT, 20 * S)
f_tick = ImageFont.truetype(FONT, 14 * S)
N = 48                       # frames per loop (70 ms each): ticker moves one full text width per loop
TAPE_H, STRIPE = 18 * S, 24 * S
TICK = '  YOUR CONTRIBUTION IS MISSING  ·  GIAMPI IS WATCHING  ·  THIS IS NOT A DRILL  ·'


def tape(d, y, shift):
    """Diagonal yellow/black hazard stripes, shifted for motion (seamless every 2 stripes)."""
    d.rectangle((0, y, W, y + TAPE_H), fill=YELLOW)
    x = -2 * STRIPE * 2 + shift
    while x < W + STRIPE * 2:
        d.polygon([(x, y + TAPE_H), (x + STRIPE, y + TAPE_H), (x + STRIPE + TAPE_H, y), (x + TAPE_H, y)], fill=BLACK)
        x += STRIPE * 2


def make(days, path):
    label = 'LAST DAY' if days == 1 else f'{days} DAYS LEFT'
    tw = f_tick.getlength(TICK)
    frames = []
    for i in range(N):
        strobe = (i // 8) % 2 == 0   # red phase ↔ black phase, ~0.56 s each
        im = Image.new('RGB', (W, H), RED if strobe else BLACK)
        d = ImageDraw.Draw(im)
        tape(d, 0, (i / N) * STRIPE * 2 * 2 % (STRIPE * 2))
        d.text((W / 2, 70 * S), 'UPLOAD ALARM', font=f_big, fill=WHITE, anchor='mm')
        # Label switches with the background: white box on red, yellow box on black.
        box_w = f_mid.getlength(label) + 28 * S
        x = (W - box_w) / 2
        d.rectangle((x, 104 * S, x + box_w, 134 * S), fill=WHITE if strobe else YELLOW)
        d.text((W / 2, 119 * S), label, font=f_mid, fill=RED if strobe else BLACK, anchor='mm')
        d.rectangle((0, H - 34 * S, W, H), fill=WHITE)
        x = -(i / N) * tw
        while x < W:
            d.text((x, H - 17 * S), TICK, font=f_tick, fill=BLACK, anchor='lm')
            x += tw
        frames.append(im.convert('P', palette=Image.ADAPTIVE, colors=16))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=70, loop=0, optimize=True, disposal=1)


make(2, f'{OUT}/alarm-2.gif')
make(1, f'{OUT}/alarm-1.gif')
print('ok')
