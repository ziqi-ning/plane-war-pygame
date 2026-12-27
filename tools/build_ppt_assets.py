# -*- coding: utf-8 -*-
"""生成答辩 PPT 使用的深色背景图与自动游玩 GIF。"""

import math
import os
import random
import sys
import tempfile

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "docs", "images")
os.makedirs(OUT, exist_ok=True)

from PIL import Image, ImageDraw, ImageFilter
import pygame

import balance as B
from plane_war import PlaneWar


def make_background():
    w, h = 1600, 900
    base = Image.new("RGB", (w, h), (7, 10, 24)).convert("RGBA")
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse([-380, -380, 760, 520], fill=(24, 72, 170, 140))
    d.ellipse([980, -320, 1900, 520], fill=(78, 40, 160, 120))
    d.ellipse([760, 520, 1750, 1200], fill=(18, 90, 120, 110))
    d.ellipse([-260, 520, 560, 1200], fill=(48, 30, 110, 105))
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    img = Image.alpha_composite(base, glow)

    stars = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    rng = random.Random(2026)
    for _ in range(220):
        x = rng.randint(0, w - 1)
        y = rng.randint(0, h - 1)
        r = rng.choice([1, 1, 1, 2])
        alpha = rng.randint(40, 150)
        color = rng.choice([(190, 210, 255), (255, 255, 255), (150, 190, 255)])
        sd.ellipse([x, y, x + r, y + r], fill=color + (alpha,))
    for _ in range(18):
        x = rng.randint(40, w - 40)
        y = rng.randint(40, h - 40)
        length = rng.randint(5, 10)
        sd.line([(x - length, y), (x + length, y)], fill=(210, 225, 255, 110), width=1)
        sd.line([(x, y - length), (x, y + length)], fill=(210, 225, 255, 110), width=1)
    img = Image.alpha_composite(img, stars)

    vignette = Image.new("L", (w, h), 0)
    vd = ImageDraw.Draw(vignette)
    vd.ellipse([-360, -220, w + 360, h + 220], fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGBA", (w, h), (3, 5, 14, 180))
    img = Image.composite(img, Image.alpha_composite(img, dark), vignette)
    img.convert("RGB").save(os.path.join(OUT, "ppt_bg.png"))


def make_autoplay_gif():
    random.seed(4)
    tmp = tempfile.mkdtemp()
    game = PlaneWar(save_path=os.path.join(tmp, "save.json"))
    game.auto_play = True
    game.start_run(3)
    game.score = 1860

    frames = []
    poster = None
    for f in range(330):
        if game.state == PlaneWar.PLAY:
            game.update_play()
        else:
            game.update_idle()
        if f >= 140 and (f - 140) % 4 == 0:
            game.draw()
            raw = pygame.image.tobytes(game.screen, "RGB")
            img = Image.frombytes("RGB", (B.SCREEN_W, B.SCREEN_H), raw)
            img = img.resize((300, 438), Image.LANCZOS)
            frames.append(img.convert("P", palette=Image.ADAPTIVE, colors=96))
            if poster is None:
                poster = img
    frames[0].save(
        os.path.join(OUT, "autoplay_demo.gif"),
        save_all=True,
        append_images=frames[1:],
        duration=70,
        loop=0,
        optimize=True,
    )
    if poster is not None:
        poster.save(os.path.join(OUT, "autoplay_poster.png"))
    print("gif frames:", len(frames))


if __name__ == "__main__":
    pygame.init()
    pygame.display.set_mode((B.SCREEN_W, B.SCREEN_H))
    make_background()
    make_autoplay_gif()
    print("ppt assets written to", OUT)
