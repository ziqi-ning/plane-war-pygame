# -*- coding: utf-8 -*-
"""生成创新创业实践报告所需的游戏截图与示意图，输出到 docs/images/。"""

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
ASSETS = os.path.join(ROOT, "assets")

import pygame
from PIL import Image, ImageDraw, ImageFont

import balance as B
from entities import Enemy, EnemyBullet, PowerBall, Bullet
from plane_war import PlaneWar

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"


def cn_font(size, bold=False):
    path = FONT_BOLD if bold and os.path.exists(FONT_BOLD) else FONT_REG
    return ImageFont.truetype(path, size)


def save_screen(game, name):
    path = os.path.join(OUT, name)
    pygame.image.save(game.screen, path)
    return path


def make_menu():
    tmp = tempfile.mkdtemp()
    game = PlaneWar(save_path=os.path.join(tmp, "save.json"))
    game.high = 1280
    game.unlocked = 4
    game.selected_stage = 4
    game.control_mode = 0
    game.draw()
    save_screen(game, "01_menu.png")


def make_gameplay():
    random.seed(12)
    tmp = tempfile.mkdtemp()
    game = PlaneWar(save_path=os.path.join(tmp, "save.json"))
    game.start_run(3)
    game.score = 4321
    game.energy = 65
    game.player.rect.center = (240, 590)
    game.player.firepower = 3
    game.collect_power(PowerBall("drone", (240, 300)))
    game.collect_power(PowerBall("drone", (240, 300)))
    for drone in game.drones:
        drone.update(game.player, [], game.bullets)

    enemies_spec = [
        ("darter", 95, 118, "zigzag"),
        ("darter", 150, 78, "dive"),
        ("darter", 392, 130, "zigzag"),
        ("darter", 435, 185, "dive"),
        ("gunner", 118, 228, "hover"),
        ("gunner", 372, 238, "hover"),
        ("splitter", 192, 152, "sine"),
        ("splitter", 292, 164, "sine"),
        ("bomber", 62, 312, "straight"),
        ("bomber", 418, 300, "straight"),
        ("orbiter", 312, 318, "orbit"),
        ("carrier", 242, 122, "straight"),
        ("bouncer", 150, 386, "sine"),
    ]
    for kind, x, y, path in enemies_spec:
        en = Enemy(kind, x, y, 3, path)
        if path == "hover":
            en.hover_y = float(y)
            en.y = float(y)
            en.hover_center = float(x)
            en.hover_phase = 0.0
        elif path == "orbit":
            en.orbit_active = True
            en.orbit_cx = float(x)
            en.orbit_cy = float(y)
            en.orbit_radius = 70.0
            en.orbit_angle = 0.0
        game.enemies.add(en)

    for kind, x, y in (
        ("power", 122, 436),
        ("shield", 372, 460),
        ("drone", 198, 500),
        ("heal", 330, 402),
        ("energy", 262, 452),
    ):
        game.powers.add(PowerBall(kind, (x, y)))

    for vx, vy in B.FIRE["patterns"][3]:
        b = Bullet(game.player.rect.midtop, vx, vy)
        for _ in range(10):
            b.update()
        game.bullets.add(b)

    bullets_spec = [
        ("straight", 240, 310, 0.0, 3.8, 1, 12),
        ("wave", 168, 318, 0.0, 3.4, 1, 10),
        ("homing", 340, 286, 0.6, 2.6, 1, 12),
        ("split", 300, 356, -0.5, 2.6, 1, 8),
        ("mine", 78, 380, 0.0, 1.8, 1, 10),
        ("bounce", 408, 352, 1.4, 3.0, 1, 8),
        ("curve", 205, 342, 2.2, -0.6, -1, 14),
    ]
    for effect, x, y, vx, vy, turn, frames in bullets_spec:
        b = EnemyBullet((x, y), vx=vx, vy=vy, effect=effect, turn=turn)
        for _ in range(frames):
            b.update(game.player.rect.center, game.enemy_bullets)
        game.enemy_bullets.add(b)

    game.draw()
    save_screen(game, "02_gameplay.png")


def make_boss_laser():
    random.seed(6)
    tmp = tempfile.mkdtemp()
    game = PlaneWar(save_path=os.path.join(tmp, "save.json"))
    game.start_run(5)
    game.score = 12880
    game.auto_play = True
    game.banner = ""
    game.banner_timer = 0
    game.player.rect.center = (175, 590)
    game.energy = 100
    game.waves_left = 0
    game.enemies.empty()
    game.spawn_boss()
    game.banner = ""
    game.banner_timer = 0
    boss = game.boss
    boss.entered = True
    boss.y = boss.target_y
    boss.x = 240
    boss.rect.center = (int(boss.x), int(boss.y))
    boss.hp = int(boss.max_hp * 0.42)

    boss.use_pattern("laser", game.enemy_bullets, (335, 590))
    for _ in range(46):
        for b in list(game.enemy_bullets):
            b.update(game.player.rect.center, game.enemy_bullets)
    for name in ("mine", "curve", "bounce", "trapezoid", "trapezoid"):
        boss.use_pattern(name, game.enemy_bullets, (335, 590))
    for _ in range(11):
        for b in list(game.enemy_bullets):
            b.update(game.player.rect.center, game.enemy_bullets)
    game.draw()
    save_screen(game, "03_boss_laser.png")


def make_boss_showcase():
    random.seed(9)
    imgs = []
    labels = ["第 1-2 关：战列巡洋舰", "第 3-4 关：无畏舰", "第 5 关：霸主母舰"]
    for idx, stage in enumerate((1, 3, 5)):
        tmp = tempfile.mkdtemp()
        game = PlaneWar(save_path=os.path.join(tmp, "save.json"))
        game.start_run(stage)
        game.score = 5600 + stage * 1000
        game.banner = ""
        game.banner_timer = 0
        game.player.rect.center = (240, 600)
        game.waves_left = 0
        game.enemies.empty()
        game.spawn_boss()
        game.banner = ""
        game.banner_timer = 0
        boss = game.boss
        boss.entered = True
        boss.y = boss.target_y
        boss.x = 240
        boss.rect.center = (240, int(boss.target_y))
        boss.hp = int(boss.max_hp * 0.45)
        for name in ("fan", "aimed"):
            boss.use_pattern(name, game.enemy_bullets, game.player.rect.center)
        for _ in range(14):
            for b in list(game.enemy_bullets):
                b.update(game.player.rect.center, game.enemy_bullets)
        game.draw()
        path = save_screen(game, f"_tmp_boss{stage}.png")
        imgs.append(path)

    cell_w, cell_h = 320, 467
    top = 44
    gap = 14
    canvas = Image.new("RGB", (cell_w * 3 + gap * 4, top + cell_h + 18), (14, 18, 32))
    draw = ImageDraw.Draw(canvas)
    small_font = cn_font(17, bold=True)
    for i, (path, label) in enumerate(zip(imgs, labels)):
        shot = Image.open(path).convert("RGB").resize((cell_w, cell_h), Image.LANCZOS)
        x = gap + i * (cell_w + gap)
        canvas.paste(shot, (x, top))
        draw.rectangle([x - 1, top - 1, x + cell_w, top + cell_h], outline=(70, 110, 170), width=1)
        bbox = draw.textbbox((0, 0), label, font=small_font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (cell_w - tw) / 2, 10), label, font=small_font, fill=(225, 235, 250))
    canvas.save(os.path.join(OUT, "04_boss_showcase.png"))
    for path in imgs:
        os.remove(path)


def make_enemy_showcase():
    items = [
        ("enemy_small.png", "侦察机", "直线快速"),
        ("enemy_mid.png", "护卫舰", "波浪前进 / 单发"),
        ("enemy_big.png", "重型支援舰", "三向散射"),
        ("enemy_darter.png", "俯冲蜂群", "蛇形 / 加速俯冲"),
        ("enemy_gunner.png", "悬停炮艇", "横移 / 瞄准射击"),
        ("enemy_splitter.png", "分裂母机", "分裂弹"),
        ("enemy_bomber.png", "投弹机", "延时地雷"),
        ("enemy_orbiter.png", "环绕炮台", "绕圈 / 八向环形弹"),
        ("enemy_carrier.png", "运载母舰", "击毁分裂两架蜂群"),
        ("enemy_bouncer.png", "弹跳炮艇", "左右反弹弹"),
    ]
    cols, rows = 5, 2
    cell_w, cell_h = 236, 286
    canvas = Image.new("RGB", (cols * cell_w + 24, rows * cell_h + 24), (14, 18, 32))
    draw = ImageDraw.Draw(canvas)
    name_font = cn_font(18, bold=True)
    desc_font = cn_font(13)
    for i, (asset, name, desc) in enumerate(items):
        cx = 12 + (i % cols) * cell_w
        cy = 12 + (i // cols) * cell_h
        draw.rounded_rectangle([cx + 4, cy + 4, cx + cell_w - 4, cy + cell_h - 4], radius=10,
                               fill=(22, 29, 50), outline=(52, 68, 104), width=1)
        img = Image.open(os.path.join(ASSETS, asset)).convert("RGBA")
        scale = max(1, min(150 // img.width, 140 // img.height))
        img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        canvas.paste(img, (cx + (cell_w - img.width) // 2, cy + 24 + (150 - img.height) // 2), img)
        bw = draw.textbbox((0, 0), name, font=name_font)[2]
        draw.text((cx + (cell_w - bw) / 2, cy + 186), name, font=name_font, fill=(232, 240, 252))
        dw = draw.textbbox((0, 0), desc, font=desc_font)[2]
        draw.text((cx + (cell_w - dw) / 2, cy + 220), desc, font=desc_font, fill=(150, 165, 196))
    canvas.save(os.path.join(OUT, "05_enemies.png"))


def make_bullet_showcase():
    items = [
        ("bullet_enemy.png", "直线弹", "匀速直线飞行"),
        ("bullet_wave.png", "波动弹", "边前进边摆动"),
        ("bullet_homing.png", "追踪弹", "缓慢转向玩家"),
        ("bullet_split.png", "分裂弹", "50 帧后分裂三发"),
        ("bullet_accelerate.png", "加速弹", "越飞越快"),
        ("bullet_mine.png", "地雷", "停顿后爆八向弹"),
        ("bullet_bounce.png", "弹跳弹", "左右墙壁反弹"),
        ("bullet_curve.png", "弧线弹", "持续向一侧弯曲"),
        ("bullet_laser.png", "激光柱", "预警 45 帧后伤害"),
    ]
    cols, rows = 3, 3
    cell_w, cell_h = 330, 190
    canvas = Image.new("RGB", (cols * cell_w + 24, rows * cell_h + 24), (14, 18, 32))
    draw = ImageDraw.Draw(canvas)
    name_font = cn_font(18, bold=True)
    desc_font = cn_font(13)
    for i, (asset, name, desc) in enumerate(items):
        cx = 12 + (i % cols) * cell_w
        cy = 12 + (i // cols) * cell_h
        draw.rounded_rectangle([cx + 4, cy + 4, cx + cell_w - 4, cy + cell_h - 4], radius=10,
                               fill=(22, 29, 50), outline=(52, 68, 104), width=1)
        img = Image.open(os.path.join(ASSETS, asset)).convert("RGBA")
        if asset.startswith("bullet_laser"):
            img = img.crop((0, 0, img.width, 200))
            scale = max(1, 120 // img.height)
            img = img.resize((max(2, img.width * scale), img.height * scale), Image.NEAREST)
        else:
            scale = max(1, min(92 // img.width, 92 // img.height))
            img = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        canvas.paste(img, (cx + 26 + (100 - min(100, img.width)) // 2, cy + 24 + (120 - min(120, img.height)) // 2), img)
        draw.text((cx + 146, cy + 58), name, font=name_font, fill=(232, 240, 252))
        draw.text((cx + 146, cy + 96), desc, font=desc_font, fill=(150, 165, 196))
    canvas.save(os.path.join(OUT, "06_bullets.png"))


def arrow(draw, start, end, color=(70, 100, 150), width=3):
    draw.line([start, end], fill=color, width=width)
    # arrow head
    import math
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    size = 12
    p1 = (end[0] - size * math.cos(ang - 0.4), end[1] - size * math.sin(ang - 0.4))
    p2 = (end[0] - size * math.cos(ang + 0.4), end[1] - size * math.sin(ang + 0.4))
    draw.polygon([end, p1, p2], fill=color)


def box(draw, rect, title, lines, fill=(236, 243, 252), outline=(70, 110, 170), title_color=(24, 48, 88)):
    x1, y1, x2, y2 = rect
    draw.rounded_rectangle(rect, radius=16, fill=fill, outline=outline, width=3)
    tf = cn_font(24, bold=True)
    bf = cn_font(17)
    tw = draw.textbbox((0, 0), title, font=tf)[2]
    draw.text((x1 + (x2 - x1 - tw) / 2, y1 + 14), title, font=tf, fill=title_color)
    y = y1 + 54
    for line in lines:
        lw = draw.textbbox((0, 0), line, font=bf)[2]
        draw.text((x1 + (x2 - x1 - lw) / 2, y), line, font=bf, fill=(55, 70, 96))
        y += 26


def make_architecture():
    w, h = 1400, 840
    img = Image.new("RGB", (w, h), (250, 252, 255))
    d = ImageDraw.Draw(img)
    title = "系统架构与模块关系"
    f = cn_font(34, bold=True)
    tw = d.textbbox((0, 0), title, font=f)[2]
    d.text(((w - tw) / 2, 24), title, font=f, fill=(20, 40, 80))
    box(d, (90, 110, 480, 300), "entities.py", [
        "Player / Enemy / Boss / EnemyBullet",
        "PowerBall / Drone / Particle / Star",
        "贴图加载与受击白闪",
    ])
    box(d, (510, 110, 900, 300), "plane_war.py", [
        "主循环 / 输入 / 关卡流程",
        "碰撞判定 / HUD / 界面绘制",
        "自动游玩状态切换",
    ], fill=(224, 238, 255), outline=(40, 90, 170))
    box(d, (930, 110, 1310, 300), "autopilot.py", [
        "未来 11 帧轨迹评估",
        "躲弹 / 对准 / 开火 / 大招",
        "纯 Python，可独立测试",
    ])
    box(d, (110, 470, 520, 680), "balance.py", [
        "全局数值 / 10 种小怪",
        "13 种编队 / 9 种弹幕",
        "3 种 BOSS / 14 种技能表",
        "纯函数平衡计算",
    ])
    box(d, (560, 470, 840, 650), "save_manager.py", [
        "存档容错合并",
        "原子写入",
        "兼容旧版格式",
    ])
    box(d, (890, 470, 1310, 680), "assets/ 与 tools/", [
        "像素贴图 / 星云背景",
        "build_assets.py",
        "process_backgrounds.py",
    ])
    box(d, (150, 730, 600, 810), "tests/（113 个 pytest）", [
        "数值 / 编队 / 弹幕 / BOSS / 自动流程",
    ], fill=(240, 252, 240), outline=(70, 150, 90))
    box(d, (800, 730, 1250, 810), "ci/github-actions.yml 模板", [
        "推送后自动编译检查与测试",
    ], fill=(240, 252, 240), outline=(70, 150, 90))

    arrow(d, (480, 205), (510, 205), color=(60, 110, 180))
    d.text((486, 174), "实体", font=cn_font(14), fill=(60, 80, 110))
    arrow(d, (930, 205), (900, 205), color=(60, 110, 180))
    d.text((906, 174), "决策", font=cn_font(14), fill=(60, 80, 110))
    arrow(d, (330, 470), (330, 300), color=(90, 130, 90))
    d.text((338, 370), "数值与规格", font=cn_font(14), fill=(60, 90, 70))
    arrow(d, (700, 470), (760, 300), color=(120, 100, 160))
    d.text((740, 380), "读写存档", font=cn_font(14), fill=(80, 70, 110))
    arrow(d, (1080, 470), (1080, 300), color=(170, 120, 60))
    d.text((1090, 375), "加载贴图", font=cn_font(14), fill=(120, 85, 40))
    arrow(d, (375, 730), (375, 680), color=(80, 140, 90))
    d.text((383, 696), "测试覆盖", font=cn_font(14), fill=(60, 100, 70))
    img.save(os.path.join(OUT, "07_architecture.png"))


def make_flow():
    w, h = 1400, 820
    img = Image.new("RGB", (w, h), (250, 252, 255))
    d = ImageDraw.Draw(img)
    title = "游戏状态与关卡流程"
    f = cn_font(34, bold=True)
    tw = d.textbbox((0, 0), title, font=f)[2]
    d.text(((w - tw) / 2, 24), title, font=f, fill=(20, 40, 80))
    box(d, (90, 120, 350, 250), "START 主菜单", [
        "选关 / 键鼠切换", "回车或自动 T 开始", "Esc 退出游戏"], fill=(232, 242, 255))
    box(d, (520, 120, 820, 250), "PLAY 游戏进行中", [
        "移动 / 射击 / 精准", "能量大招 / 拾取道具"], fill=(224, 242, 232), outline=(60, 140, 90))
    box(d, (980, 120, 1320, 250), "PAUSE 暂停", [
        "P / Esc 暂停与继续", "可切换操作与自动", "Esc 返回主菜单"], fill=(255, 244, 222), outline=(180, 130, 50))
    box(d, (520, 350, 820, 480), "STAGE_CLEAR 过关", [
        "击破 BOSS 结算奖励", "解锁下一关"], fill=(232, 236, 255), outline=(90, 90, 170))
    box(d, (980, 350, 1320, 480), "VICTORY 通关", [
        "5 关全部完成", "回车 / 自动返回主菜单"], fill=(238, 226, 255), outline=(120, 80, 170))
    box(d, (520, 600, 820, 730), "OVER 游戏结束", [
        "生命归零 / 保存最高分", "回车 / 自动重试本关"], fill=(255, 230, 230), outline=(180, 70, 70))

    arrow(d, (350, 185), (520, 185))
    d.text((392, 154), "Enter / T", font=cn_font(14), fill=(60, 80, 110))
    arrow(d, (820, 165), (980, 165))
    d.text((860, 134), "P / Esc", font=cn_font(14), fill=(60, 80, 110))
    arrow(d, (980, 205), (820, 205))
    arrow(d, (670, 250), (670, 350))
    d.text((680, 292), "BOSS 击破", font=cn_font(14), fill=(60, 80, 110))
    arrow(d, (820, 415), (980, 415))
    d.text((852, 386), "stage == 5", font=cn_font(14), fill=(60, 80, 110))
    arrow(d, (570, 350), (570, 250))
    d.text((476, 292), "进入下一关", font=cn_font(14), fill=(60, 80, 110))
    # PLAY -> OVER 沿左侧绕行，避免穿过 STAGE_CLEAR
    d.line([(520, 225), (430, 225), (430, 665), (520, 665)], fill=(70, 100, 150), width=3)
    arrow(d, (500, 665), (520, 665))
    d.text((332, 440), "生命 = 0", font=cn_font(14), fill=(60, 80, 110))

    note1 = "每关流程：多波编队 → 清场 → BOSS 战 → 结算奖励 → 解锁下一关"
    note2 = "自动游玩（T / F2）：自动开始、切关、失败重试，通关后从第 1 关循环"
    d.rounded_rectangle([60, 740, 680, 805], radius=12, fill=(242, 246, 252), outline=(120, 140, 170), width=2)
    d.text((78, 750), note1, font=cn_font(15), fill=(60, 80, 110))
    d.rounded_rectangle([720, 740, 1340, 805], radius=12, fill=(242, 246, 252), outline=(120, 140, 170), width=2)
    d.text((738, 750), note2, font=cn_font(15), fill=(60, 80, 110))
    img.save(os.path.join(OUT, "08_flow.png"))


def main():
    pygame.init()
    pygame.display.set_mode((B.SCREEN_W, B.SCREEN_H))
    make_menu()
    make_gameplay()
    make_boss_laser()
    make_boss_showcase()
    make_enemy_showcase()
    make_bullet_showcase()
    make_architecture()
    make_flow()
    print("report images written to", OUT)


if __name__ == "__main__":
    main()
