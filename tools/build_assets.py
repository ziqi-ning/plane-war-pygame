# -*- coding: utf-8 -*-
"""从本地参考仓库构建游戏贴图到 assets/。

飞船、敌机、BOSS 与道具来自 Foozle 的 CC0 素材（经 LukeTsengTW 的
pygame_space_shooting_game 仓库整理），本脚本负责缩放、换色与补齐自定义图标。
"""

import colorsys
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "references", "pygame_space_shooting_game", "img")
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)


def load(rel):
    return Image.open(os.path.join(SRC, rel)).convert("RGBA")


def save(img, name):
    img.save(os.path.join(OUT, name))


def resize(img, size):
    return img.resize(size, Image.NEAREST)


def pad(img, size=(36, 36)):
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(img, ((size[0] - img.width) // 2, (size[1] - img.height) // 2))
    return canvas


def hue_shift(img, shift):
    pixels = img.load()
    out = img.copy()
    op = out.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a == 0:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            if s > 0.25:
                h = (h + shift) % 1.0
                nr, ng, nb = colorsys.hsv_to_rgb(h, s, v)
                op[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
    return out


def energy_icon():
    size = 18
    points = [(12, 1), (5, 10), (9, 10), (6, 17), (15, 7), (10, 7)]
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    op = out.load()
    mp = mask.load()
    for y in range(size):
        for x in range(size):
            if mp[x, y]:
                edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < size and 0 <= ny < size) or not mp[nx, ny]:
                        edge = True
                if edge:
                    op[x, y] = (92, 46, 6, 255)
                elif x + y < 15:
                    op[x, y] = (255, 248, 160, 255)
                else:
                    op[x, y] = (255, 205, 40, 255)
    return resize(out, (36, 36))


def orb_icon(size, outer, mid, light):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2
    r1 = size // 2 - 1
    r2 = max(1, int(size * 0.34))
    r3 = max(1, int(size * 0.2))
    r4 = max(1, int(size * 0.1))
    d.ellipse([c - r1, c - r1, c + r1 - 1, c + r1 - 1], fill=outer + (255,))
    d.ellipse([c - r2, c - r2, c + r2 - 1, c + r2 - 1], fill=mid + (255,))
    d.ellipse([c - r3, c - r3, c + r3 - 1, c + r3 - 1], fill=light + (255,))
    d.ellipse([c - r4, c - r4, c + r4 - 1, c + r4 - 1], fill=(255, 255, 255, 255))
    return img


def build_ships():
    for src, dst in (
        ("player/main_ship/full_health.png", "player_full.png"),
        ("player/main_ship/slight_damaged.png", "player_slight.png"),
        ("player/main_ship/damaged.png", "player_damaged.png"),
        ("player/main_ship/very_damaged.png", "player_very.png"),
    ):
        save(resize(load(src), (60, 53)), dst)

    save(resize(load("enemy/lv1_to_5/base/Scout_assets/Scout_frame_1.png"), (33, 36)), "enemy_small.png")
    save(resize(load("enemy/lv1_to_5/base/Frigate_assets/Frigate_frame_1.png"), (36, 39)), "enemy_mid.png")
    save(resize(load("enemy/lv1_to_5/base/Support_assets/Support_frame_1.png"), (56, 56)), "enemy_big.png")
    save(resize(load("enemy/lv11_to_15/base/Bomber_assets/Bomber_frame_1.png"), (39, 31)), "enemy_darter.png")
    save(resize(load("enemy/lv1_to_5/base/Torpedo_assets/Torpedo_frame_1.png"), (56, 22)), "enemy_gunner.png")
    frigate = load("enemy/lv1_to_5/base/Frigate_assets/Frigate_frame_1.png")
    save(hue_shift(frigate, 0.42), "enemy_splitter.png")
    save(resize(load("enemy/lv6_to_10/base/Bomber_assets/Bomber_frame_1.png"), (42, 39)), "enemy_bomber.png")
    save(resize(load("enemy/lv11_to_15/base/Support_assets/Support_frame_1.png"), (38, 40)), "enemy_orbiter.png")
    save(resize(load("enemy/lv6_to_10/base/Battlecruiser_assets/Battlecruiser_frame_1.png"), (56, 77)), "enemy_carrier.png")
    save(resize(load("enemy/lv11_to_15/base/Frigate_assets/Frigate_frame_1.png"), (46, 36)), "enemy_bouncer.png")

    save(resize(load("enemy/lv1_to_5/base/Battlecruiser_assets/Battlecruiser_frame_1.png"), (108, 132)),
         "boss_battlecruiser.png")
    save(resize(load("enemy/lv6_to_10/base/Dreadnought_assets/Dreadnought_frame_1.png"), (102, 147)),
         "boss_dreadnought.png")
    save(resize(load("enemy/lv11_to_15/base/Dreadnought_assets/Dreadnought_frame_1.png"), (144, 194)),
         "boss_overlord.png")

    support = load("enemy/lv1_to_5/base/Support_assets/Support_frame_1.png")
    save(hue_shift(support, 0.55), "drone.png")


def build_powerups():
    heal = resize(load("item/Engines/add_hp/add_hp_frame_1.png"), (36, 26))
    save(pad(heal), "powerup_heal.png")

    shield = resize(load("item/Shield_Generators/All_around_shield_frame_1.png"), (34, 34))
    save(pad(shield), "powerup_shield.png")

    zapper = load("item/Weapons/Pickup Icon - Weapons - Zapper.png").crop((0, 0, 32, 32))
    save(pad(resize(zapper, (32, 32))), "powerup_power.png")

    auto = load("item/Weapons/Pickup Icon - Weapons - Auto Cannons.png").crop((0, 0, 32, 32))
    auto = hue_shift(auto, 0.45)
    save(pad(resize(auto, (32, 32))), "powerup_drone.png")

    save(pad(energy_icon()), "powerup_energy.png")


def laser_icon(active):
    width = 26 if active else 10
    height = 560
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = width // 2
    if active:
        d.rectangle([0, 0, width - 1, height - 1], fill=(255, 50, 70, 255))
        d.rectangle([3, 0, width - 4, height - 1], fill=(255, 140, 110, 255))
        d.rectangle([c - 3, 0, c + 2, height - 1], fill=(255, 250, 230, 255))
    else:
        d.rectangle([0, 0, width - 1, height - 1], fill=(255, 70, 70, 120))
        for y in range(0, height, 24):
            d.rectangle([0, y, width - 1, min(height - 1, y + 11)], fill=(255, 90, 90, 210))
    return img


def build_projectiles():
    zapper = load("player/bullets/zapper_assets/zapper_frame_1.png")
    save(zapper, "bullet_player.png")
    save(hue_shift(zapper, -0.35), "bullet_drone.png")
    save(orb_icon(14, (34, 8, 50), (196, 54, 208), (255, 150, 232)), "bullet_enemy.png")
    save(orb_icon(14, (10, 14, 60), (60, 80, 230), (160, 190, 255)), "bullet_accelerate.png")
    save(orb_icon(14, (6, 36, 50), (40, 180, 200), (150, 245, 255)), "bullet_wave.png")
    save(orb_icon(14, (50, 10, 10), (220, 60, 40), (255, 180, 120)), "bullet_homing.png")
    save(orb_icon(22, (30, 6, 40), (160, 40, 200), (230, 150, 255)), "bullet_split.png")
    save(orb_icon(22, (40, 24, 4), (210, 120, 30), (255, 220, 120)), "bullet_mine.png")
    save(orb_icon(14, (10, 40, 14), (70, 190, 70), (190, 255, 150)), "bullet_bounce.png")
    save(orb_icon(14, (42, 34, 4), (200, 170, 30), (255, 240, 150)), "bullet_curve.png")
    save(laser_icon(False), "bullet_laser_warn.png")
    save(laser_icon(True), "bullet_laser.png")


if __name__ == "__main__":
    build_ships()
    build_powerups()
    build_projectiles()
    print("sprites written to", OUT)
