# -*- coding: utf-8 -*-
"""把参考项目的关卡背景裁成 480x700，输出到 assets/bg_*.jpg。"""

import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "references", "pygame_space_shooting_game", "img", "background")
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

# lv3 / lv4 原图中间有平铺接缝，直接取上半张再缩放，避开接缝。
TOP_HALF = {"lv3_background.jpg", "lv4_background.jpg"}


def process(src_name, dst_name):
    img = Image.open(os.path.join(SRC, src_name)).convert("RGB")
    if src_name in TOP_HALF:
        img = img.crop((0, 0, img.width, 719))
        img = img.resize((480, 700), Image.LANCZOS)
    else:
        height = round(img.height * 480 / img.width)
        img = img.resize((480, height), Image.LANCZOS)
        top = (height - 700) // 2
        img = img.crop((0, top, 480, top + 700))
    img.save(os.path.join(OUT, dst_name), quality=88)
    print("wrote", dst_name)


if __name__ == "__main__":
    for i in range(1, 6):
        process(f"lv{i}_background.jpg", f"bg_stage{i}.jpg")
    process("menu_background.jpg", "bg_menu.jpg")
