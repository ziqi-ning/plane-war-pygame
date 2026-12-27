# -*- coding: utf-8 -*-
"""生成《飞机大战》项目答辩 PPT（16:9）。"""

import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "docs", "images")
OUT = os.path.join(ROOT, "docs", "飞机大战项目答辩.pptx")

SW, SH = 13.333, 7.5
BG = RGBColor(7, 10, 24)
CARD = RGBColor(17, 25, 48)
CARD2 = RGBColor(22, 32, 60)
BORDER = RGBColor(46, 66, 110)
TEXT = RGBColor(235, 242, 255)
MUTED = RGBColor(158, 174, 206)
CYAN = RGBColor(80, 210, 255)
GOLD = RGBColor(255, 200, 80)
GREEN = RGBColor(90, 220, 150)
PURPLE = RGBColor(170, 135, 255)
RED = RGBColor(255, 120, 120)

TOTAL_SLIDES = 14


def rgb(hex_str):
    return RGBColor(int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16))


def style_run(run, size, color, bold=False, name="微软雅黑"):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    r_pr = run._r.get_or_add_rPr()
    ea = r_pr.find(qn("a:ea"))
    if ea is None:
        ea = parse_xml('<a:ea xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>')
        r_pr.append(ea)
    ea.set("typeface", name)


def add_text(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT):
    if isinstance(paras, str):
        paras = [{"runs": [(paras, 14, TEXT, False)]}]
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.0)
    tf.margin_bottom = Inches(0.0)
    tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(para, str):
            para = {"runs": [(para, 14, TEXT, False)]}
        p.alignment = para.get("align", align)
        p.space_before = Pt(para.get("space_before", 0))
        p.space_after = Pt(para.get("space_after", 4))
        p.line_spacing = para.get("line_spacing", 1.15)
        for spec in para["runs"]:
            text, size, color, bold = spec
            r = p.add_run()
            r.text = text
            style_run(r, size, color, bold)
    return tb


def rr(slide, x, y, w, h, fill=CARD, line=BORDER, radius=0.07, line_width=0.75):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    try:
        shp.adjustments[0] = radius
    except Exception:
        pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_width)
    shp.shadow.inherit = False
    return shp


def rect(slide, x, y, w, h, fill, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(0.75)
    shp.shadow.inherit = False
    return shp


def add_pic(slide, name, x, y, w, h, border=True, fit="contain"):
    path = os.path.join(IMAGES, name)
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    nw, nh = iw * scale, ih * scale
    px = x + (w - nw) / 2
    py = y + (h - nh) / 2
    pic = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(nw), Inches(nh))
    if border:
        pic.line.color.rgb = BORDER
        pic.line.width = Pt(0.75)
    return pic


def new_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_picture(os.path.join(IMAGES, "ppt_bg.png"), 0, 0, width=Inches(SW), height=Inches(SH))
    return slide


def add_header(slide, num, title, subtitle=None):
    rr(slide, 0.65, 0.35, 0.09, 0.58, fill=CYAN, line=None, radius=0.4)
    add_text(slide, 0.86, 0.31, 0.7, 0.3, [{"runs": [(num, 11, CYAN, True)]}])
    add_text(slide, 1.28, 0.2, 9.3, 0.62, [{"runs": [(title, 27, TEXT, True)]}], anchor=MSO_ANCHOR.MIDDLE)
    if subtitle:
        add_text(slide, 1.3, 0.78, 8.5, 0.26, [{"runs": [(subtitle, 11, MUTED, False)]}])
    add_text(slide, 8.7, 0.38, 3.98, 0.3,
             [{"runs": [("《飞机大战》项目答辩", 10.5, MUTED, False)], "align": PP_ALIGN.RIGHT}])
    rect(slide, 0.65, 1.07, 12.03, 0.014, rgb("27375C"))


def add_footer(slide, page):
    add_text(slide, 0.65, 7.12, 6.0, 0.25,
             [{"runs": [("课程项目答辩  ·  《飞机大战》", 9, MUTED, False)]}])
    add_text(slide, 10.7, 7.12, 1.98, 0.25,
             [{"runs": [(f"{page:02d} / {TOTAL_SLIDES:02d}", 9, MUTED, False)], "align": PP_ALIGN.RIGHT}])


def bullets(slide, x, y, w, h, items, size=12.5, gap=6, color=TEXT, bullet_color=CYAN, line_spacing=1.18):
    paras = []
    for item in items:
        if isinstance(item, tuple):
            head, body = item
            runs = [("• ", size, bullet_color, True), (head, size, color, True), (body, size, color, False)]
        else:
            runs = [("• ", size, bullet_color, True), (item, size, color, False)]
        paras.append({"runs": runs, "space_after": gap, "line_spacing": line_spacing})
    return add_text(slide, x, y, w, h, paras)


prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)


# ---------------------------------------------------------------- Slide 1 cover
def slide_cover():
    s = new_slide()
    rr(s, 0.78, 0.86, 2.95, 0.42, fill=RGBColor(16, 30, 56), line=CYAN, radius=0.4)
    add_text(s, 0.78, 0.92, 2.95, 0.3,
             [{"runs": [("课程项目  ·  答辩汇报", 11, CYAN, True)], "align": PP_ALIGN.CENTER}])
    add_text(s, 0.76, 1.46, 7.0, 1.2, [{"runs": [("飞机大战", 56, TEXT, True)]}])
    add_text(s, 0.8, 2.62, 7.2, 0.5,
             [{"runs": [("基于 Python + Pygame 的竖版休闲射击游戏", 20, CYAN, False)]}])
    rect(s, 0.82, 3.28, 1.5, 0.05, GOLD)
    add_text(s, 0.8, 3.55, 7.2, 0.35,
             [{"runs": [("5 个关卡  ·  10 种小怪  ·  9 种弹幕  ·  3 种 BOSS  ·  14 种技能", 14.5, TEXT, True)]}])
    add_text(s, 0.8, 3.95, 7.2, 0.35,
             [{"runs": [("关键数字：" , 14, MUTED, False),
                        ("113 个自动化测试  ·  自动游玩演示", 14.5, GOLD, True)]}])
    add_text(s, 0.8, 4.85, 7.0, 1.3, [
        {"runs": [("答辩人：", 12.5, MUTED, False), ("________", 12.5, TEXT, False)], "space_after": 7},
        {"runs": [("组  员：", 12.5, MUTED, False), ("________    ________    ________", 12.5, TEXT, False)], "space_after": 7},
        {"runs": [("指导教师：", 12.5, MUTED, False), ("________", 12.5, TEXT, False),
                  ("      课程：", 12.5, MUTED, False), ("________", 12.5, TEXT, False)]},
    ])
    add_text(s, 0.8, 6.55, 6.0, 0.3, [{"runs": [("2026 年 12 月", 12, MUTED, False)]}])

    rr(s, 8.08, 0.72, 4.6, 6.06, fill=CARD, line=BORDER, radius=0.04)
    add_pic(s, "03_boss_laser.png", 8.28, 0.92, 4.2, 5.35, border=True)
    add_text(s, 8.08, 6.4, 4.6, 0.28,
             [{"runs": [("自动游玩模式 · 第 5 关 BOSS 狂暴与激光柱", 10.5, MUTED, False)], "align": PP_ALIGN.CENTER}])


# ---------------------------------------------------------------- Slide 2 contents
def slide_contents():
    s = new_slide()
    add_header(s, "00", "汇报目录")
    items = [
        ("01", "选题背景与目标", "为什么做飞机大战，以及项目目标", CYAN),
        ("02", "产品概览与核心玩法", "5 关流程、操作、道具成长与自动游玩", GOLD),
        ("03", "内容亮点：小怪 · 弹幕 · BOSS", "10 小怪 / 9 弹幕 / 3 BOSS / 14 技能", GREEN),
        ("04", "技术方案与系统架构", "数据驱动 · 纯逻辑模块 · 113 测试 · 素材管线", PURPLE),
        ("05", "自动游玩与测试验证", "轨迹评估 AI · 多种子模拟 · 真实窗口验证", CYAN),
        ("06", "迭代、分工与后续规划", "问题复盘 · 开源合规 · 团队分工与规划", GOLD),
    ]
    for i, (num, title, desc, color) in enumerate(items):
        col = i % 3
        row = i // 3
        x = 0.65 + col * 4.08
        y = 1.45 + row * 2.72
        rr(s, x, y, 3.88, 2.35, fill=CARD, line=BORDER, radius=0.06)
        rect(s, x + 0.22, y + 0.28, 0.06, 0.52, color)
        add_text(s, x + 0.38, y + 0.2, 1.5, 0.5, [{"runs": [(num, 24, color, True)]}])
        add_text(s, x + 0.24, y + 0.86, 3.4, 0.42, [{"runs": [(title, 17, TEXT, True)]}])
        add_text(s, x + 0.24, y + 1.32, 3.4, 0.85, [{"runs": [(desc, 11.5, MUTED, False)], "line_spacing": 1.2}])
    add_footer(s, 2)


# ---------------------------------------------------------------- Slide 3 background
def slide_background():
    s = new_slide()
    add_header(s, "01", "选题背景与目标", "从一份课程作业，到一个可演示、可验证的产品原型")
    add_text(s, 0.65, 1.32, 7.6, 0.35, [{"runs": [("为什么选择「飞机大战」", 16, CYAN, True)]}])
    bullets(s, 0.7, 1.78, 7.6, 2.2, [
        ("玩法直观：", "规则简单清晰、单局时间短，适合快速获得同伴反馈"),
        ("技术轻量：", "Python + Pygame 小团队可独立完成完整可运行原型"),
        ("扩展空间大：", "可逐步加入关卡、BOSS、弹幕、道具与自动演示"),
    ], size=13.5, gap=8, bullet_color=CYAN)
    add_text(s, 0.65, 3.92, 7.6, 0.35, [{"runs": [("项目目标", 16, GOLD, True)]}])
    bullets(s, 0.7, 4.38, 7.6, 2.0, [
        ("可玩：", "5 个关卡完整闭环，可通关、可解锁、可存档"),
        ("可测：", "数值表集中、113 个 pytest 用例与自动游玩模拟"),
        ("可展示：", "像素风贴图、5 套星云背景、自动游玩演示"),
        ("可扩展：", "素材脚本、文档与模块解耦，方便后续继续迭代"),
    ], size=13, gap=5, bullet_color=GOLD)
    rr(s, 0.65, 6.25, 7.6, 0.62, fill=RGBColor(16, 26, 52), line=BORDER, radius=0.25)
    add_text(s, 0.9, 6.33, 7.1, 0.45,
             [{"runs": [("“ 把一次课程作业，做成一个能演示、可验证、可继续迭代的产品原型。”", 12.5, TEXT, True)]}],
             anchor=MSO_ANCHOR.MIDDLE)
    rr(s, 8.75, 1.32, 3.93, 5.75, fill=CARD, line=BORDER, radius=0.05)
    add_pic(s, "01_menu.png", 8.95, 1.52, 3.53, 5.15, border=True)
    add_text(s, 8.75, 6.72, 3.93, 0.28,
             [{"runs": [("主菜单：选关 / 键鼠切换 / 自动游玩开关", 10, MUTED, False)], "align": PP_ALIGN.CENTER}])
    add_footer(s, 3)


# ---------------------------------------------------------------- Slide 4 product overview
def slide_overview():
    s = new_slide()
    add_header(s, "02", "产品概览与核心玩法", "操作、关卡、成长与辅助系统组成完整闭环")
    cards = [
        ("操作", "方向键 / WASD / 鼠标移动\nShift 精准 · 空格连发 · Q 清屏\nP / Esc 暂停 · M 切换键鼠", CYAN),
        ("关卡", "5 个关卡 · 每关 4~8 波编队\n清场后进入 BOSS 战\n击破 BOSS 解锁下一关", GREEN),
        ("成长", "三档火力 + 5 种道具\n回血 / 升火力 / 充能 / 护盾 / 僚机\n能量满 100 释放清屏大招", GOLD),
        ("辅助", "自动游玩：走位 + 开火 + 大招\n自动切关 / 失败重试 / 通关循环\n本地存档 + 最高分 + 选关", PURPLE),
    ]
    for i, (title, body, color) in enumerate(cards):
        col = i % 2
        row = i // 2
        x = 0.65 + col * 2.95
        y = 1.38 + row * 2.55
        rr(s, x, y, 2.78, 2.36, fill=CARD, line=BORDER, radius=0.07)
        rect(s, x + 0.2, y + 0.24, 0.07, 0.4, color)
        add_text(s, x + 0.38, y + 0.18, 2.2, 0.42, [{"runs": [(title, 17, color, True)]}])
        add_text(s, x + 0.2, y + 0.74, 2.45, 1.45,
                 [{"runs": [(line, 11.5, TEXT, False)], "space_after": 3} for line in body.split("\n")])
    rr(s, 0.65, 6.5, 5.72, 0.42, fill=RGBColor(16, 26, 52), line=BORDER, radius=0.4)
    add_text(s, 0.85, 6.55, 5.3, 0.32,
             [{"runs": [("核心循环：选关 → 清编队 → 打 BOSS → 结算解锁", 11.5, GOLD, True)]}],
             anchor=MSO_ANCHOR.MIDDLE)
    rr(s, 6.7, 1.3, 5.98, 5.6, fill=CARD, line=BORDER, radius=0.05)
    add_pic(s, "08_flow.png", 6.88, 1.48, 5.62, 4.75, border=True)
    add_text(s, 6.7, 6.3, 5.98, 0.28,
             [{"runs": [("图：游戏状态与关卡流程（START / PLAY / PAUSE / CLEAR / OVER / VICTORY）", 10, MUTED, False)],
               "align": PP_ALIGN.CENTER}])
    add_text(s, 6.7, 6.6, 5.98, 0.3,
             [{"runs": [("单局 1~5 分钟，5 关完整通关约 4~5 分钟", 11.5, CYAN, True)], "align": PP_ALIGN.CENTER}])
    add_footer(s, 4)


# ---------------------------------------------------------------- Slide 5 stats
def slide_stats():
    s = new_slide()
    add_header(s, "03", "内容规模：从单一玩法到系统化内容", "三轮扩充后的项目数据")
    stats = [
        ("5", "个关卡", "每关 4~8 波编队 + BOSS", CYAN),
        ("10", "种小怪", "路径 / 开火 / 死亡效果各不相同", GOLD),
        ("13", "种编队", "按关卡权重随机组合", GREEN),
        ("9", "种弹幕", "直线到激光预警柱", PURPLE),
        ("3", "种 BOSS 造型", "战列舰 / 无畏舰 / 母舰", CYAN),
        ("14", "种 BOSS 技能", "普通 + 狂暴两套技能表", GOLD),
        ("5", "种道具", "回血 / 火力 / 充能 / 护盾 / 僚机", GREEN),
        ("113", "个自动化测试", "数值 / 行为 / 流程 / 界面", PURPLE),
    ]
    for i, (num, label, desc, color) in enumerate(stats):
        col = i % 4
        row = i // 4
        x = 0.65 + col * 3.04
        y = 1.38 + row * 2.2
        rr(s, x, y, 2.85, 1.95, fill=CARD, line=BORDER, radius=0.07)
        add_text(s, x + 0.22, y + 0.16, 1.4, 0.75, [{"runs": [(num, 38, color, True)]}])
        add_text(s, x + 0.24, y + 0.94, 2.45, 0.36, [{"runs": [(label, 15, TEXT, True)]}])
        add_text(s, x + 0.24, y + 1.34, 2.45, 0.5, [{"runs": [(desc, 10.5, MUTED, False)], "line_spacing": 1.1}])
    rr(s, 0.65, 6.16, 12.03, 0.62, fill=RGBColor(16, 26, 52), line=BORDER, radius=0.3)
    add_text(s, 0.92, 6.24, 11.5, 0.45,
             [{"runs": [("数据驱动  ", 13, GOLD, True),
                        ("ENEMY_SPECS · FORMATION_TABLE · BOSS_PATTERNS · POWERUPS · STAGE_SCALING", 12, CYAN, True)]}],
             anchor=MSO_ANCHOR.MIDDLE)
    add_footer(s, 5)


# ---------------------------------------------------------------- Slide 6 enemies
def slide_enemies():
    s = new_slide()
    add_header(s, "03", "10 种小怪与 13 种编队", "内容亮点 · 小怪系统")
    rr(s, 0.65, 1.3, 7.85, 4.98, fill=CARD, line=BORDER, radius=0.04)
    add_pic(s, "05_enemies.png", 0.84, 1.48, 7.48, 4.62, border=True)
    add_text(s, 0.65, 6.38, 7.85, 0.3,
             [{"runs": [("10 种小怪造型与行为定位（投弹机、环绕炮台、运载母舰、弹跳炮艇为本轮扩充）", 10, MUTED, False)],
               "align": PP_ALIGN.CENTER}])
    add_text(s, 8.8, 1.34, 3.95, 0.35, [{"runs": [("不只是换皮，而是行为差异", 16, GOLD, True)]}])
    bullets(s, 8.82, 1.85, 3.9, 4.7, [
        ("路径 6 种：", "直线 / 波浪 / 蛇形 / 俯冲 / 悬停 / 环绕"),
        ("开火方式：", "直射 / 散射 / 瞄准 / 分裂 / 地雷 / 环形 / 反弹"),
        ("特殊机制：", "运载母舰被击毁后分裂出两架俯冲蜂群"),
        ("编队 13 种：", "横排、V 字、集群、横穿、蜂群、炮艇等按关卡权重随机"),
        ("保底掉落：", "每关 10 次未掉落击杀必掉一次，首个保底必为僚机"),
    ], size=11.8, gap=9, bullet_color=CYAN)
    add_footer(s, 6)


# ---------------------------------------------------------------- Slide 7 bullets
def slide_bullets_effects():
    s = new_slide()
    add_header(s, "03", "9 种敌方弹幕效果", "内容亮点 · 弹幕系统")
    rr(s, 0.65, 1.3, 7.25, 5.0, fill=CARD, line=BORDER, radius=0.04)
    add_pic(s, "06_bullets.png", 0.82, 1.48, 6.9, 4.62, border=True)
    add_text(s, 0.65, 6.4, 7.25, 0.3,
             [{"runs": [("9 种弹幕贴图与效果说明（激光柱截图取上部预警/伤害段）", 10, MUTED, False)],
               "align": PP_ALIGN.CENTER}])
    cards = [
        ("弹道类", "直线弹 / 波动弹 / 加速弹", "看轨迹与提前量，越飞越快", CYAN),
        ("变化类", "追踪弹 / 分裂弹 / 弧线弹", "追踪拉距离，分裂远离落点，弧线看弯曲方向", GOLD),
        ("区域类", "地雷 / 弹跳弹 / 激光柱", "远离地雷落点与墙边反弹，激光柱避开红色预警线", GREEN),
    ]
    for i, (title, names, desc, color) in enumerate(cards):
        y = 1.35 + i * 1.66
        rr(s, 8.18, y, 4.5, 1.46, fill=CARD, line=BORDER, radius=0.08)
        rect(s, 8.38, y + 0.26, 0.07, 0.4, color)
        add_text(s, 8.56, y + 0.18, 3.9, 0.36, [{"runs": [(title, 15, color, True)]}])
        add_text(s, 8.56, y + 0.58, 3.9, 0.32, [{"runs": [(names, 11.5, TEXT, True)]}])
        add_text(s, 8.56, y + 0.94, 3.9, 0.42, [{"runs": [(desc, 10.5, MUTED, False)], "line_spacing": 1.1}])
    rr(s, 8.18, 6.38, 4.5, 0.42, fill=RGBColor(20, 32, 60), line=BORDER, radius=0.35)
    add_text(s, 8.36, 6.43, 4.2, 0.32,
             [{"runs": [("激光柱：45 帧预警 → 18 帧伤害，预警期不伤人", 10.5, GOLD, True)]}],
             anchor=MSO_ANCHOR.MIDDLE)
    add_footer(s, 7)


# ---------------------------------------------------------------- Slide 8 bosses
def slide_bosses():
    s = new_slide()
    add_header(s, "03", "3 种 BOSS 造型与 14 种技能", "内容亮点 · BOSS 设计")
    rr(s, 0.65, 1.3, 8.1, 4.75, fill=CARD, line=BORDER, radius=0.04)
    add_pic(s, "04_boss_showcase.png", 0.84, 1.48, 7.72, 4.38, border=True)
    add_text(s, 0.65, 6.16, 8.1, 0.3,
             [{"runs": [("第 1-2 关战列巡洋舰 / 第 3-4 关无畏舰 / 第 5 关霸主母舰", 10.5, MUTED, False)],
               "align": PP_ALIGN.CENTER}])
    add_text(s, 8.98, 1.34, 3.7, 0.35, [{"runs": [("造型与技能按关卡轮换", 15.5, GOLD, True)]}])
    bullets(s, 9.0, 1.82, 3.68, 4.9, [
        ("3 种造型：", "体型、悬浮高度、摆动幅度各不相同"),
        ("14 种技能：", "扇形、瞄准、宽弧、波动、追踪、分裂、扫射、加速、反弹、地雷、弧线、梯形叠宽、激光柱、召唤蜂群"),
        ("技能表：", "按关卡 + 普通/狂暴阶段轮换；第 1 关普通 4 种，第 5 关狂暴 12 种"),
        ("半血狂暴：", "显示「BOSS 狂暴！」横幅，攻击间隔 ×0.8，血条变金色"),
    ], size=11.2, gap=7, bullet_color=GOLD)
    add_footer(s, 8)


# ---------------------------------------------------------------- Slide 9 architecture
def slide_architecture():
    s = new_slide()
    add_header(s, "04", "系统架构与数据驱动设计", "技术方案 · 模块解耦与可测试性")
    rr(s, 0.65, 1.3, 7.55, 5.0, fill=CARD, line=BORDER, radius=0.04)
    add_pic(s, "07_architecture.png", 0.82, 1.45, 7.2, 4.7, border=True)
    add_text(s, 0.65, 6.4, 7.55, 0.3,
             [{"runs": [("系统架构：数据表、实体、流程、自动游玩、存档与素材管线解耦", 10, MUTED, False)],
               "align": PP_ALIGN.CENTER}])
    points = [
        ("数据表集中", "balance.py：小怪 / 编队 / BOSS 技能表 / 掉落权重 / 关卡缩放", CYAN),
        ("纯逻辑可测", "balance / save_manager / autopilot 不依赖 Pygame，可独立单测", GREEN),
        ("自动游玩 AI", "24 方向 × 未来 11 帧轨迹评估：躲弹、对准、道具、大招，演示与回归两用", GOLD),
        ("可复现素材", "CC0 贴图 + build_assets.py 缩放/换色/生成图标 + 背景裁剪脚本", PURPLE),
    ]
    for i, (head, body, color) in enumerate(points):
        y = 1.35 + i * 1.25
        rr(s, 8.45, y, 4.23, 1.1, fill=CARD, line=BORDER, radius=0.08)
        rect(s, 8.64, y + 0.22, 0.06, 0.42, color)
        add_text(s, 8.8, y + 0.13, 3.7, 0.34, [{"runs": [(head, 13.5, color, True)]}])
        add_text(s, 8.8, y + 0.49, 3.72, 0.55, [{"runs": [(body, 10.2, MUTED, False)], "line_spacing": 1.12}])
    add_text(s, 8.45, 6.45, 4.23, 0.3,
             [{"runs": [("8 次主要 Git 提交  ·  README / CREDITS  ·  CI 模板", 10, MUTED, False)]}])
    add_footer(s, 9)


# ---------------------------------------------------------------- Slide 10 auto & test
def slide_autoplay():
    s = new_slide()
    add_header(s, "05", "自动游玩与测试验证", "演示与回归一体化")
    rr(s, 0.65, 1.3, 3.75, 5.55, fill=CARD, line=BORDER, radius=0.05)
    add_pic(s, "autoplay_demo.gif", 0.85, 1.48, 3.35, 4.75, border=True)
    add_text(s, 0.65, 6.42, 3.75, 0.3,
             [{"runs": [("自动游玩演示（GIF 动图）", 10.5, MUTED, False)], "align": PP_ALIGN.CENTER}])
    metrics = [
        ("113", "个 pytest 用例", "覆盖数值 / 行为 / 流程 / 界面", CYAN),
        ("24 × 11", "方向 × 预测帧", "每帧评估 24 方向、未来 11 帧", GOLD),
        ("4 / 5", "随机种子零死亡通关", "另 1 个种子失败后自动重试", GREEN),
    ]
    for i, (num, label, desc, color) in enumerate(metrics):
        x = 4.65 + i * 2.58
        rr(s, x, 1.32, 2.42, 1.66, fill=CARD, line=BORDER, radius=0.08)
        add_text(s, x + 0.18, 1.45, 2.1, 0.6, [{"runs": [(num, 28, color, True)]}])
        add_text(s, x + 0.18, 2.02, 2.1, 0.3, [{"runs": [(label, 12.5, TEXT, True)]}])
        add_text(s, x + 0.18, 2.4, 2.1, 0.42, [{"runs": [(desc, 9.8, MUTED, False)], "line_spacing": 1.05}])
    rr(s, 4.65, 3.25, 7.98, 3.6, fill=CARD, line=BORDER, radius=0.05)
    add_text(s, 4.9, 3.42, 7.5, 3.25, [
        {"runs": [("AI 决策：", 13, CYAN, True),
                  ("躲避敌弹 / 敌机 / BOSS，优先对准目标输出，顺路捡道具；满足条件自动放大招", 12.2, TEXT, False)],
         "space_after": 8},
        {"runs": [("自动流程：", 13, GOLD, True),
                  ("主菜单自动开始；过关自动进下一关；失败自动重试本关；五关通关后从第 1 关循环", 12.2, TEXT, False)],
         "space_after": 8},
        {"runs": [("真实窗口验证：", 13, GREEN, True),
                  ("用真实游戏窗口发送按键消息验证 M 键、空格射击、Q 提示与自动开始，再补按键级回归测试", 12.2, TEXT, False)],
         "space_after": 8},
        {"runs": [("覆盖范围：", 13, PURPLE, True),
                  ("贴图尺寸、受击白闪、Shift 判定、保底掉落、BOSS 技能、母舰分裂、UI 烟测", 12.2, TEXT, False)],
         "space_after": 8},
        {"runs": [("演示价值：", 13, CYAN, True),
                  ("同一套自动游玩能力可用于课堂展示、回归测试与难度观察", 12.2, TEXT, False)]},
    ])
    add_footer(s, 10)


# ---------------------------------------------------------------- Slide 11 iteration
def slide_iteration():
    s = new_slide()
    add_header(s, "06", "迭代过程与问题复盘", "从能跑起来，到能做对、做稳、做漂亮")
    stages = [
        ("基础原型", "单文件循环 / 碰撞 / 最高分"),
        ("规则与结构", "模块 / 关卡 / BOSS / 存档 / 测试"),
        ("视觉升级", "像素贴图 / 5 套背景 / HUD 图标"),
        ("内容丰富", "10 小怪 / 9 弹幕 / 14 技能"),
        ("演示与打磨", "自动游玩 / 真实窗口验证 / 复盘"),
    ]
    line = rect(s, 0.95, 2.02, 11.4, 0.035, rgb("39518A"))
    for i, (title, desc) in enumerate(stages):
        cx = 1.25 + i * 2.7
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - 0.15), Inches(1.89), Inches(0.3), Inches(0.3))
        circ.fill.solid(); circ.fill.fore_color.rgb = [CYAN, GREEN, GOLD, PURPLE, CYAN][i]
        circ.line.color.rgb = BG; circ.line.width = Pt(2); circ.shadow.inherit = False
        add_text(s, cx - 0.9, 1.34, 1.8, 0.36,
                 [{"runs": [(f"0{i + 1}  {title}", 12.5, TEXT, True)], "align": PP_ALIGN.CENTER}])
        add_text(s, cx - 1.1, 2.34, 2.2, 0.75,
                 [{"runs": [(desc, 10, MUTED, False)], "align": PP_ALIGN.CENTER, "line_spacing": 1.12}])
    problems = [
        ("M 键游戏内没反应", "主菜单、游戏、暂停均可切换，显示横幅并补按键测试", "按键作用域"),
        ("Shift 只显示判定点", "判定框真正参与碰撞：34×44 → 26×36", "碰撞判定"),
        ("僚机几乎见不到", "每关 10 杀保底掉落，首个保底必为僚机", "掉落体验"),
        ("能量不足按 Q 无反馈", "显示「能量不足」，满能量清屏 + BOSS 25 伤害", "交互反馈"),
        ("自动 AI 卡在角落", "按安全边界裁剪移动，为激光/反弹/追踪加虚拟威胁", "AI 边界"),
        ("后期难度陡增", "多随机种子模拟，调整 BOSS 血量、间隔与弹数", "数值平衡"),
    ]
    for i, (prob, fix, tag) in enumerate(problems):
        col = i % 3
        row = i // 3
        x = 0.65 + col * 4.09
        y = 3.35 + row * 1.72
        rr(s, x, y, 3.88, 1.55, fill=CARD, line=BORDER, radius=0.07)
        add_text(s, x + 0.18, y + 0.13, 1.1, 0.26,
                 [{"runs": [(tag, 9.5, GOLD, True)]}])
        add_text(s, x + 0.18, y + 0.4, 3.55, 0.32,
                 [{"runs": [("问题：", 11.2, RED, True), (prob, 11.2, TEXT, True)]}])
        add_text(s, x + 0.18, y + 0.76, 3.55, 0.68,
                 [{"runs": [("改进：", 10.5, GREEN, True), (fix, 10.5, TEXT, False)], "line_spacing": 1.1}])
    add_footer(s, 11)


# ---------------------------------------------------------------- Slide 12 references & compliance
def slide_references():
    s = new_slide()
    add_header(s, "06", "开源竞品借鉴与合规", "九项目调研 · 有选择地借鉴 · 尊重许可")
    columns = [
        ("玩法与关卡", CYAN, [
            ("LukeTsengTW / pygame_space_shooting_game",
             "关卡解锁、存档合并、测试与 CI、CC0 素材组织"),
            ("msaad1999 / GREY", "随进度加强敌机与升级节奏"),
            ("Junieson / PlaneGame", "BOSS、血条、道具与菜单结构"),
        ]),
        ("弹幕与 BOSS", GOLD, [
            ("mattgriffi / bullet-hell-shooter", "多阶段 BOSS、分裂 / 追踪 / 环形弹幕"),
            ("PneuC / Keiki", "梯形渐宽弹幕、旋转连发、激光预警"),
            ("horstjens / stargame", "墙壁反弹弹、多 BOSS、激光与护盾"),
        ]),
        ("路径与素材管线", GREEN, [
            ("g-brrzzn / shootemup-Pygame", "编队管理、道具摇摆、状态机与多弹幕"),
            ("mynameis7 / Pyvious", "敌机路径与编队模式"),
            ("Foozle CC0 / LukeTseng 贴图", "飞船、敌机、BOSS、道具贴图与背景裁剪"),
        ]),
    ]
    for i, (title, color, entries) in enumerate(columns):
        x = 0.65 + i * 4.09
        rr(s, x, 1.35, 3.88, 3.92, fill=CARD, line=BORDER, radius=0.07)
        rect(s, x + 0.22, 1.58, 0.07, 0.4, color)
        add_text(s, x + 0.4, 1.52, 3.2, 0.4, [{"runs": [(title, 16, color, True)]}])
        paras = []
        for name, desc in entries:
            paras.append({"runs": [("• ", 11, color, True), (name, 11.2, TEXT, True)],
                          "space_after": 1, "line_spacing": 1.1})
            paras.append({"runs": [("   " + desc, 10.3, MUTED, False)],
                          "space_after": 9, "line_spacing": 1.12})
        add_text(s, x + 0.25, 2.08, 3.45, 3.1, paras)
    rr(s, 0.65, 5.55, 12.03, 1.25, fill=RGBColor(16, 26, 52), line=BORDER, radius=0.08)
    rect(s, 0.85, 5.78, 0.07, 0.75, GOLD)
    add_text(s, 1.05, 5.68, 11.3, 1.0, [
        {"runs": [("合规做法", 14, GOLD, True)], "space_after": 4},
        {"runs": [("逻辑代码全部自己实现；只直接复用明确标注 CC0 的贴图素材；未声明许可的项目仅借鉴思路并写入致谢与 CREDITS；"
                   "背景来源已注明，公开商用前会再次复核或替换为原创素材。", 11.2, TEXT, False)], "line_spacing": 1.18},
    ])
    add_footer(s, 12)


# ---------------------------------------------------------------- Slide 13 team & roadmap
def slide_team():
    s = new_slide()
    add_header(s, "06", "团队分工与后续规划", "协作机制 · 商业化路径假设")
    add_text(s, 0.65, 1.3, 5.7, 0.35, [{"runs": [("团队分工", 17, CYAN, True)]}])
    roles = [
        ("成员 A", "玩家操作 / 小怪系统 / 全局数值", "Player 移动与精准模式、小怪路径与开火、ENEMY_SPECS / FORMATION_TABLE"),
        ("成员 B", "整体规则 / 关卡流程 / 数值平衡 / 道具 / 集成", "PlaneWar 状态机、BOSS 技能表与平衡、道具与僚机、存档与整体联调"),
        ("成员 C", "竞品调研 / 素材整理 / 测试 / 文档", "开源项目对比、CC0 素材与背景、自动游玩与回归测试、README 与答辩材料"),
    ]
    for i, (who, role, detail) in enumerate(roles):
        y = 1.78 + i * 1.32
        rr(s, 0.65, y, 5.78, 1.18, fill=CARD, line=BORDER, radius=0.08)
        add_text(s, 0.86, y + 0.14, 1.05, 0.3, [{"runs": [(who, 12, GOLD, True)]}])
        add_text(s, 1.88, y + 0.12, 4.35, 0.34, [{"runs": [(role, 12.2, TEXT, True)]}])
        add_text(s, 0.86, y + 0.54, 5.35, 0.55, [{"runs": [(detail, 10.3, MUTED, False)], "line_spacing": 1.1}])
    rr(s, 0.65, 5.9, 5.78, 0.8, fill=RGBColor(16, 26, 52), line=BORDER, radius=0.1)
    add_text(s, 0.86, 5.99, 5.4, 0.62, [
        {"runs": [("协作方式  ", 11.5, CYAN, True),
                  ("Git 小步提交 · balance 数据契约 · pytest 回归 · README / CREDITS", 10.8, TEXT, False)],
         "line_spacing": 1.15},
    ])
    add_text(s, 6.75, 1.3, 5.9, 0.35, [{"runs": [("后续规划", 17, GREEN, True)]}])
    plans = [
        ("短期 · 课程内", "补充 CC0 音效与 BGM；加入难度选择、成就与本地排行榜；完善新手引导与自动演示稳定性", CYAN),
        ("中期 · 小范围验证", "适配网页 / 小游戏平台；设计每日挑战、皮肤与关卡包；开展小范围用户测试并收集反馈", GOLD),
        ("长期 · 原创与运营", "替换原创美术与音乐；关卡编辑器 / 社区关卡；面向编程教学的任务模式与合规上线探索", PURPLE),
    ]
    for i, (title, desc, color) in enumerate(plans):
        y = 1.78 + i * 1.62
        rr(s, 6.75, y, 5.93, 1.42, fill=CARD, line=BORDER, radius=0.08)
        rect(s, 6.96, y + 0.22, 0.07, 0.42, color)
        add_text(s, 7.14, y + 0.14, 5.2, 0.34, [{"runs": [(title, 14, color, True)]}])
        add_text(s, 7.14, y + 0.54, 5.25, 0.78, [{"runs": [(desc, 11, MUTED, False)], "line_spacing": 1.16}])
    add_footer(s, 13)


# ---------------------------------------------------------------- Slide 14 thanks
def slide_thanks():
    s = new_slide()
    rr(s, 0.9, 1.2, 7.2, 5.1, fill=RGBColor(13, 20, 42), line=BORDER, radius=0.05)
    add_text(s, 1.35, 1.75, 6.3, 0.5,
             [{"runs": [("THANK YOU", 16, CYAN, True)]}])
    add_text(s, 1.3, 2.3, 6.5, 1.2,
             [{"runs": [("感谢聆听", 54, TEXT, True)]}])
    rect(s, 1.35, 3.72, 1.5, 0.055, GOLD)
    add_text(s, 1.33, 4.05, 6.4, 0.5,
             [{"runs": [("《飞机大战》 · Python + Pygame", 20, CYAN, False)]}])
    add_text(s, 1.33, 4.72, 6.4, 0.4,
             [{"runs": [("欢迎各位老师批评指正", 17, TEXT, False)]}])
    add_text(s, 1.33, 5.52, 6.4, 0.4,
             [{"runs": [("项目仓库：https://github.com/ziqi-ning/plane-war-pygame", 11, MUTED, False)]}])
    add_text(s, 1.35, 6.0, 6.4, 0.4,
             [{"runs": [("2026 年 12 月", 11, MUTED, False)]}])
    rr(s, 8.55, 0.95, 3.95, 5.6, fill=CARD, line=BORDER, radius=0.04)
    add_pic(s, "04_boss_showcase.png", 8.72, 2.25, 3.6, 2.3, border=True)
    add_text(s, 8.75, 4.85, 3.6, 0.4,
             [{"runs": [("3 种 BOSS 造型", 13, GOLD, True)], "align": PP_ALIGN.CENTER}])
    add_text(s, 8.75, 5.35, 3.6, 0.8,
             [{"runs": [("从课程作业到可演示产品原型", 12, MUTED, False)], "align": PP_ALIGN.CENTER}])


slide_cover()
slide_contents()
slide_background()
slide_overview()
slide_stats()
slide_enemies()
slide_bullets_effects()
slide_bosses()
slide_architecture()
slide_autoplay()
slide_iteration()
slide_references()
slide_team()
slide_thanks()

# insert page numbers for slides 2-13 are already added via add_footer; cover/thanks no footer

notes = [
    "开场问好，介绍项目名称、团队成员与汇报结构，预计 8~10 分钟。",
    "本次汇报分为六个部分：背景目标、产品玩法、内容亮点、技术架构、测试演示、迭代与规划。",
    "说明为什么选择飞机大战作为创新创业实践载体，以及项目从课程作业走向产品原型的目标。",
    "介绍核心玩法闭环：选关、清编队、打 BOSS、结算解锁；可邀请老师看自动游玩演示。",
    "用数字概括三轮扩充后的内容规模，强调数据驱动让新增内容主要改数据表。",
    "介绍 10 种小怪的行为差异、13 种编队与保底掉落机制。",
    "介绍 9 种弹幕的三大分类与躲避规则，重点说明激光柱的预警阶段。",
    "介绍 3 种 BOSS 造型、14 种技能与半血狂暴机制，说明技能表按关卡与阶段轮换。",
    "说明六大模块的职责与数据流，强调纯逻辑模块可单测、素材管线可复现。",
    "展示自动游玩演示 GIF，说明 AI 决策方式、113 个测试和多随机种子模拟结果。",
    "回顾五个迭代阶段，用六个典型问题说明真实场景验证和回归测试的重要性。",
    "说明调研的九类开源竞品、借鉴方式与素材许可合规做法。",
    "介绍团队分工与协作机制，展望短期、中期和长期的后续规划。",
    "总结项目收获，感谢老师聆听并邀请提问。",
]
for slide, note in zip(prs.slides, notes):
    slide.notes_slide.notes_text_frame.text = note

os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("saved", OUT, "slides:", len(prs.slides))
