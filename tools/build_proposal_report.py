# -*- coding: utf-8 -*-
"""按 docs 下的学校模板生成《开题报告》DOCX。"""

import os

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "docs", "images")
OUT_DIR = os.path.join(ROOT, "docs", "个人材料")
STUDENTS = [
    ("宁梓淇", ["覃亚鹏", "张灵彬"]),
    ("覃亚鹏", ["宁梓淇", "张灵彬"]),
    ("张灵彬", ["宁梓淇", "覃亚鹏"]),
]
ROLES = {
    "宁梓淇": ("玩家操作、小怪系统与全局数值",
              "Player 移动与 Shift 精准模式、小怪路径与开火方式、ENEMY_SPECS / FORMATION_TABLE 等数值表及相关测试。"),
    "覃亚鹏": ("整体玩法规则、关卡流程、数值平衡、道具系统与全模块集成",
              "PlaneWar 状态机与关卡推进、BOSS 技能表与平衡调参、道具与僚机、存档及整体联调。"),
    "张灵彬": ("竞品调研、素材整理、测试与文档",
              "开源项目对比、CC0 素材贴图与背景处理、自动游玩与回归测试补充、README / CREDITS 及报告整理。"),
}

doc = Document()


def set_run_font(run, name="宋体", size=12, bold=False, color=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def para_bottom_border(p, sz=8, color="000000"):
    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def para(text="", *, size=12, bold=False, font="宋体", color=None, align=None,
         indent=True, before=0, after=0, line_spacing=1.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    if align is not None:
        p.alignment = align
    if text:
        run = p.add_run(text)
        set_run_font(run, font, size, bold, color)
    return p


def bullet(text, size=12, font="宋体"):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.left_indent = Cm(0.85)
    pf.first_line_indent = Cm(-0.45)
    run = p.add_run("• " + text)
    set_run_font(run, font, size)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.2
    run = p.add_run(text)
    set_run_font(run, "宋体", 10.5, False, (70, 80, 95))


def add_figure(name, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(IMAGES, name), width=Cm(width_cm))
    caption(cap)


def remove_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)


def add_figure_pair(left, right, width_cm, cap):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(table)
    for cell, name in zip(table.rows[0].cells, (left, right)):
        cell.width = Cm(width_cm + 0.3)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(0)
        p.add_run().add_picture(os.path.join(IMAGES, name), width=Cm(width_cm))
    caption(cap)


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell(cell, text, *, bold=False, size=10.5, color=None, font="宋体",
             align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    set_run_font(run, font, size, bold, color)


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def mark_header_row(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_table(headers, rows, widths=None, table_cap=None):
    if table_cap:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(table_cap)
        set_run_font(run, "宋体", 10.5, True)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    if widths:
        for i, width in enumerate(widths):
            for cell in table.columns[i].cells:
                cell.width = Cm(width)
    for row in table.rows:
        set_row_cant_split(row)
    mark_header_row(table.rows[0])
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell(cell, header, bold=True, size=10.5, color=(255, 255, 255),
                 align=WD_ALIGN_PARAGRAPH.CENTER)
        shade_cell(cell, "1F3864")
    for r_idx, row in enumerate(rows):
        for c_idx, value in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            set_cell(cell, value, size=10.5,
                     align=WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 and len(headers) > 2
                     else WD_ALIGN_PARAGRAPH.LEFT)
            if r_idx % 2 == 1:
                shade_cell(cell, "F2F5FA")
    for row in table.rows[:-1]:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_after = Pt(4)
    return table


def add_code_block(lines, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(cap)
    set_run_font(run, "宋体", 10.5, True)
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_row_cant_split(table.rows[0])
    cell = table.rows[0].cells[0]
    cell.width = Cm(14.4)
    shade_cell(cell, "F4F6FA")
    cell.text = ""
    first = True
    for idx, line in enumerate(lines):
        p = cell.paragraphs[0] if first else cell.add_paragraph()
        first = False
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if idx < len(lines) - 1:
            p.paragraph_format.keep_with_next = True
        run = p.add_run(line)
        set_run_font(run, "Consolas", 9, False, (35, 45, 65))
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_after = Pt(4)


def setup():
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.2)
    section.right_margin = Cm(3.2)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.header_distance = Cm(1.4)

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)

    for name, size, before, after in (
        ("Heading 1", 14, 12, 4),
        ("Heading 2", 12, 8, 2),
    ):
        style = doc.styles[name]
        style.font.name = "宋体"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.5
        style.paragraph_format.keep_with_next = True

    header = section.header.paragraphs[0]
    header.paragraph_format.space_before = Pt(0)
    header.paragraph_format.space_after = Pt(0)
    para_bottom_border(header, sz=12)


def build_cover(student):
    para("（2026-2027 学年第 1 学期）", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT,
         indent=False, before=6, after=30)
    para("重庆理工大学本科生课程设计论文", size=24, bold=True, font="楷体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=10, line_spacing=1.4)
    para("开题报告", size=24, bold=True, font="楷体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=34, line_spacing=1.4)

    table = doc.add_table(rows=7, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)
    widths = (3.4, 10.8)
    for col, width in enumerate(widths):
        for cell in table.columns[col].cells:
            cell.width = Cm(width)

    def label(cell, text):
        cell.text = ""
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        set_run_font(run, "宋体", 15, True)

    def value(cell, lines):
        cell.text = ""
        for idx, line in enumerate(lines):
            p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.4
            run = p.add_run(line)
            set_run_font(run, "宋体", 14, False)
            para_bottom_border(p, sz=8)

    label(table.rows[0].cells[0], "题  目")
    value(table.rows[0].cells[1], ["基于 Python + Pygame 的《飞机大战》", "游戏设计与实现"])
    label(table.rows[1].cells[0], "课程名称")
    value(table.rows[1].cells[1], ["智能数据处理综合实践"])
    label(table.rows[2].cells[0], "任课教师")
    value(table.rows[2].cells[1], ["杨菁、彭宗举、全晓莉"])
    label(table.rows[3].cells[0], "")
    value(table.rows[3].cells[1], ["管红令、景志敏、邹雪"])
    label(table.rows[4].cells[0], "所在学院")
    value(table.rows[4].cells[1], ["电气与电子工程学院"])
    label(table.rows[5].cells[0], "姓  名")
    value(table.rows[5].cells[1], [f"{student}　　　　　　　　　　"])
    label(table.rows[6].cells[0], "学  号")
    value(table.rows[6].cells[1], ["　　　　　　　　　　　　　　"])

    para("", indent=False, after=0)
    note_table = doc.add_table(rows=1, cols=1)
    note_table.style = "Table Grid"
    note_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = note_table.rows[0].cells[0]
    cell.width = Cm(14.8)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("注意事项：")
    set_run_font(r, "宋体", 11, True)
    notes = [
        "1、以上各项由本科生认真填写；",
        "2、课程设计论文应符合一般学术规范，具有一定应用价值，严禁网上下载或抄袭；凡检查或抽查不合格者，"
        "一律取消该门课程成绩和学分，并按有关规定追究相关人员责任；",
        "3、论文得分由批阅教师填写（见封底），并签字确认；批阅教师应根据作业质量客观、公正的在文后签写批阅意见；",
        "4、原则上要求所有课程论文均须用 A4 纸打印，加装本封面封底，左侧装订；",
    ]
    for line in notes:
        np = cell.add_paragraph()
        np.paragraph_format.line_spacing = 1.35
        np.paragraph_format.space_before = Pt(0)
        np.paragraph_format.space_after = Pt(0)
        rr = np.add_run(line)
        set_run_font(rr, "宋体", 10.5, False)
    doc.add_page_break()


def build_body(student, teammates):
    para("基于 Python + Pygame 的《飞机大战》",
         size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False,
         before=0, after=0, line_spacing=1.4)
    para("游戏设计与实现",
         size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False,
         before=0, after=6, line_spacing=1.4)
    para(f"组员：{teammates[0]}    {teammates[1]}",
         size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=10)

    doc.add_heading("一、设计目的与意义", level=1)
    para("本课题围绕 Python 与 Pygame 的竖版休闲射击游戏《飞机大战》展开设计与实现。"
         "选择这一题材，一方面是因为飞机大战玩法规则直观、核心循环清晰，适合在课程周期内完成从想法到"
         "可运行作品的完整过程；另一方面，休闲小游戏具有上手门槛低、单局时间短、传播成本低等特点，"
         "便于在课堂、同学之间进行试玩和反馈收集，也适合作为创新创业实践的低成本原型。", after=2)
    para("在能力训练方面，本项目覆盖 Python 面向对象编程、游戏主循环、精灵与碰撞检测、状态机、"
         "数据建模、存档读写、自动化测试、素材处理和 Git 版本管理等内容。通过完整参与需求分析、"
         "方案设计、编码实现、测试验证和文档整理，小组成员可以系统训练软件工程实践能力与团队协作能力。"
         "在创新创业训练方面，项目要求我们调研同类开源竞品，理解用户需求和产品差异化，学习在有限成本下"
         "通过快速原型、自动化测试和迭代复盘持续改进产品，而不是停留在纸面方案。", after=2)
    para("从应用价值看，本项目最终交付一个可运行、可展示、可继续扩展的游戏原型：既能在课堂上演示"
         "完整玩法与自动游玩效果，也能作为后续接入音效、更多关卡、网页或小游戏平台的基础。"
         "同时，项目把数值表、测试、素材脚本和许可致谢一并沉淀下来，方便低年级同学阅读、修改和复用，"
         "具有一定的教学参考价值。")

    doc.add_heading("二、基本功能", level=1)
    para("项目规划实现一个包含 5 个关卡、完整战斗循环和自动演示能力的竖版射击游戏，主要功能模块如表 1 所示。")
    add_table(
        ["模块", "主要内容"],
        [
            ["玩家操作", "方向键 / WASD 或鼠标移动；Shift 精准模式（减速、判定框缩小并显示判定点）；"
                       "空格连发；Q 清屏大招；P / Esc 暂停；M 切换键鼠；T / F2 开关自动游玩"],
            ["小怪与编队", "10 种小怪，覆盖直线、波浪、蛇形、俯冲、悬停、环绕等路径，以及直射、散射、瞄准、"
                        "分裂弹、地雷、环形弹、反弹弹等攻击；13 种编队按关卡权重组合；每关 10 杀保底掉落"],
            ["弹幕系统", "9 种敌方弹幕：直线、波动、追踪、分裂、加速、延时地雷、墙壁反弹、弧线弹、"
                      "带 45 帧预警的激光柱"],
            ["关卡与 BOSS", "5 个关卡；3 种 BOSS 造型（战列巡洋舰 / 无畏舰 / 霸主母舰）；"
                          "14 种 BOSS 技能与半血狂暴技能表；通关奖励、关卡解锁与胜利界面"],
            ["道具与成长", "回血、升火力、充能、护盾、僚机五种道具；三档火力；能量满 100 释放清屏大招"],
            ["存档与界面", "JSON 存档（容错合并、类型校验、原子写入，兼容旧格式）；像素风贴图、"
                        "5 套关卡背景与主菜单背景；HUD、选关与暂停界面"],
            ["自动游玩与测试", "自动游玩 AI 每帧评估移动轨迹，支持自动开始、切关、失败重试与通关循环；"
                            "113 个 pytest 自动化测试、素材构建脚本与可选 CI 模板"],
        ],
        widths=[3.2, 11.4],
        table_cap="表 1 项目基本功能模块",
    )
    para("上表中，玩家操作和战斗系统构成核心玩法闭环：玩家在星空背景中移动射击，击落编队并积攒能量，"
         "利用道具强化火力或获得护盾、僚机，在关底利用走位与清屏大招应对多阶段 BOSS。游戏主菜单和"
         "战斗画面如图 1 所示。")
    add_figure_pair("01_menu.png", "02_gameplay.png", 6.9,
                    "图 1 游戏主菜单与第 3 关战斗画面（左：主菜单；右：战斗画面）")
    para("为了提升可玩性和重复体验，小怪、BOSS 与弹幕均不是简单换色，而是有明确的路径、开火方式或"
         "弹道规则；图 2 和图 3 分别展示了 10 种小怪与 3 种 BOSS 造型，图 4 展示了 9 种弹幕效果。")
    add_figure("05_enemies.png", 14.4, "图 2 十种小怪造型与行为定位")
    add_figure("04_boss_showcase.png", 14.4, "图 3 三种 BOSS 造型（第 1-2 关、第 3-4 关、第 5 关）")
    add_figure("06_bullets.png", 13.6, "图 4 九种敌方弹幕效果")
    para("此外，游戏支持键盘与鼠标两种操作方式，菜单可切换并持久化保存；关卡选择、最高分和已解锁"
         "进度写入本地存档；自动游玩模式可用于课堂演示和无人值守的回归观察。")

    doc.add_heading("三、设计思路与技术方案", level=1)
    doc.add_heading("（一）总体架构", level=2)
    para("项目采用“数据—实体—流程—辅助”的解耦结构，主要分为六个部分：balance.py 集中数值表与"
         "纯函数计算；entities.py 封装玩家、敌机、弹幕、BOSS、道具、僚机和粒子等实体；plane_war.py "
         "负责主循环、输入、关卡流程、碰撞判定与界面绘制；autopilot.py 实现自动游玩决策；"
         "save_manager.py 负责存档；assets/ 与 tools/ 管理贴图、背景和可复现的素材构建脚本。"
         "tests/ 中的 113 个测试覆盖纯逻辑、实体行为、状态流程与界面绘制。系统架构如图 5 所示。")
    add_figure("07_architecture.png", 14.6, "图 5 系统架构与模块关系")
    doc.add_heading("（二）技术选型", level=2)
    para("开发语言选择 Python 3.10+，游戏框架选择 Pygame 2.6.1，主要考虑是语法清晰、资料丰富、"
         "跨平台运行且适合快速原型；图像处理使用 Pillow 生成图标与处理背景；测试使用 pytest；"
         "版本管理使用 Git 并托管在 GitHub。项目不依赖数据库和服务器，存档采用本地 JSON 文件，"
         "降低部署与使用成本。配置了无头测试所需的 dummy 显示驱动，使自动测试不依赖真实窗口。")
    doc.add_heading("（三）核心流程与数据驱动设计", level=2)
    para("游戏状态采用显式状态机：START（主菜单）→ PLAY（游戏进行中）↔ PAUSE（暂停），PLAY 经"
         "击破 BOSS 进入 STAGE_CLEAR，最后一关进入 VICTORY，生命归零进入 OVER，各状态通过回车、"
         "P / Esc 或自动游玩计时器切换。游戏状态与关卡流程如图 6 所示。")
    add_figure("08_flow.png", 14.6, "图 6 游戏状态与关卡流程")
    para("战斗数值和内容表集中在 balance.py，例如小怪属性使用 ENEMY_SPECS 表、编队按关卡使用"
         "FORMATION_TABLE 加权抽取、BOSS 按关卡使用 BOSS_PROFILES 和 BOSS_STAGES 选择造型与参数，"
         "技能轮换使用 BOSS_PATTERNS 中的普通/狂暴两套技能表。新增小怪、编队或技能时，大多只需"
         "扩展数据表和少量分发逻辑，不需要修改主循环。BOSS 技能表节选如下。")
    add_code_block([
        "BOSS_PATTERNS = {",
        '    "normal": {',
        '        1: ("fan", "aimed", "wave", "trapezoid"),',
        '        5: ("fan", "aimed", "spiral", "split", "homing", "rush",',
        '            "bounce", "mine", "curve", "laser", "trapezoid"),',
        "    },",
        '    "enraged": {',
        '        1: ("fan", "aimed", "ring", "wave", "bounce"),',
        '        5: ("fan", "aimed", "spiral", "ring", "homing", "summon",',
        '            "rush", "bounce", "mine", "curve", "laser", "trapezoid"),',
        "    },",
        "}",
        "",
        "def boss_pattern_sequence(stage, enraged=False):",
        '    table = BOSS_PATTERNS["enraged" if enraged else "normal"]',
        "    return table[clamp_stage(stage)]",
    ], "代码 1 数据驱动的 BOSS 技能表（节选自 balance.py）")
    para("玩家操控与碰撞方面，普通状态判定框为 34×44，按住 Shift 时移动速度降到 45% 且判定框缩小到"
         "26×36，中心显示青色判定点；受击后进入 120 帧无敌闪烁，并降低一级火力；护盾可提供 6 秒无敌；"
         "子弹、敌机、BOSS 与道具均使用 Sprite 分组管理，碰撞检测与绘制分离。")
    doc.add_heading("（四）自动游玩与测试方案", level=2)
    para("为了降低演示和回归成本，项目设计了自动游玩 AI：每帧从当前位置出发，在 24 个方向、未来 11 帧"
         "的轨迹上评估威胁与收益，综合考虑敌弹（含激光柱、反弹弹、追踪弹等虚拟威胁点）、敌机与 BOSS "
         "位置、道具吸引、目标对准和边界约束，选择代价最低的方向移动并自动开火；能量满且满足 BOSS 或"
         "密集弹幕条件时释放大招。自动游玩还接管开始、切关、失败重试和通关循环，配合无头模拟可以快速"
         "检查关卡是否可通关。")
    para("测试方案分为三层：一是 balance.py、save_manager.py、autopilot.py 等纯逻辑模块的单元测试；"
         "二是实体行为与状态流测试，包括小怪路径、五类以上弹幕效果、BOSS 技能、母舰分裂、Shift 判定、"
         "Q 大招门槛、自动游玩流程等；三是使用 dummy 显示驱动的渲染与界面烟测，以及贴图尺寸和白闪检查。"
         "目前共有 113 个 pytest 用例，历史问题（M 键只在菜单生效、Shift 判定未参与碰撞、僚机掉率过低等）"
         "均补充了对应回归测试。")
    doc.add_heading("（五）难点与解决方案", level=2)
    bullet("内容丰富与难度可控的矛盾：用 BOSS 血量、攻击间隔、技能数量等可调参数配合多随机种子无头模拟，"
           "把难度调整到“多数种子可通关、偶尔失败可重试”的区间。")
    bullet("真实交互与测试盲区：除无头测试外，使用真实窗口发送按键验证菜单与游戏内行为；针对按键路径、"
           "边缘子弹、保底掉落等问题增加定向回归用例。")
    bullet("自动 AI 的边界与特殊弹幕：让游戏移动遵循与 AI 相同的安全边界；为激光柱生成纵向虚拟威胁点，"
           "为反弹弹和追踪弹补充预测方向，避免 AI 卡角落或误判弹道。")
    bullet("素材与合规：调研九类开源竞品，只复用明确标注 CC0 的贴图素材，未声明许可的项目仅借鉴思路并"
           "写入致谢；使用脚本生成和裁剪素材，保证可复现并记录来源。")

    doc.add_heading("四、预期效果", level=1)
    para("项目完成后预期得到一个流程完整、内容较丰富、可自动演示的竖版射击游戏原型：玩家可以从主菜单"
         "选择关卡，完成 5 关挑战并战胜三种造型的 BOSS；所有操作、弹幕、道具和自动游玩均能稳定运行；"
         "代码、素材和测试形成可维护的仓库，并配套 README、致谢和报告文档。具体预期指标与验证方式如表 2。")
    add_table(
        ["指标", "预期目标", "验证方式"],
        [
            ["关卡与流程", "5 关完整流程，支持选关、解锁、通关与失败重试",
             "手动试玩 + 无头自动流程测试"],
            ["内容规模", "10 种小怪、13 种编队、9 种弹幕、3 种 BOSS、14 种技能、5 种道具",
             "数据表与单元测试逐项核对"],
            ["质量与测试", "113 个 pytest 用例全部通过，覆盖数值、行为、流程与界面",
             "python -m pytest -q"],
            ["自动游玩", "可自动开始、切关、失败重试、通关循环；多数种子可无死亡通关 5 关",
             "无头模拟 + 真实窗口验证"],
            ["视觉与界面", "像素风贴图、5 套关卡背景与主菜单背景；HUD 信息清晰可读",
             "截图检查 + 贴图尺寸测试"],
            ["交付物", "源码仓库、README、CREDITS、实践体会报告与开题报告",
             "GitHub 仓库与文档检查"],
        ],
        widths=[2.6, 6.6, 5.4],
        table_cap="表 2 预期成果与验证指标",
    )
    para("预期展示效果方面，课堂演示时可以直接打开游戏手动试玩，也可以按 T 开启自动游玩，让 AI 展示"
         "不同小怪、弹幕和 BOSS 技能；答辩时可通过仓库提交记录、测试结果和架构图说明迭代过程。"
         "后续可在现有基础上加入音效与背景音乐、更多关卡和难度选择、排行榜与挑战模式，并探索网页或"
         "小游戏平台适配，为真正的用户测试和商业化尝试做准备。")

    doc.add_heading("五、成员分工", level=1)
    para("项目按照课程任务划分为两条主线：玩家操作、小怪系统与全局数值，以及整体玩法规则、关卡流程、"
         "数值平衡、道具系统与全模块集成。结合调研、测试和文档工作，小组分工如下：")
    for name in ("宁梓淇", "覃亚鹏", "张灵彬"):
        role, detail = ROLES[name]
        bullet(f"{name}（{role}）：{detail}", font="宋体")
    bullet("全体成员：参与每周讨论、试玩反馈、问题复盘、演示排练与答辩准备。", font="宋体")
    para("协作方式上，小组以 Git 进行小步提交和版本管理，以 balance.py 的数据表和 README 作为接口约定，"
         "以 pytest 回归测试保证改动质量；计划安排为：前期调研与原型，中期完成核心玩法、内容和自动演示，"
         "后期集中测试、修复体验问题并整理文档。")

    doc.add_heading("六、主要参考资料", level=1)
    refs = [
        "[1] Pygame Documentation. https://www.pygame.org/docs/",
        "[2] Python Software Foundation. Python 3 Documentation. https://docs.python.org/3/",
        "[3] LukeTsengTW. pygame_space_shooting_game. https://github.com/LukeTsengTW/pygame_space_shooting_game",
        "[4] g-brrzzn. shootemup-Pygame. https://github.com/g-brrzzn/shootemup-Pygame",
        "[5] msaad1999. GREY--Python3-2D-Game. https://github.com/msaad1999/GREY--Python3-2D-Game",
        "[6] Junieson. PlaneGame. https://github.com/Junieson/PlaneGame",
        "[7] mattgriffi. bullet-hell-shooter. https://github.com/mattgriffi/bullet-hell-shooter",
        "[8] PneuC. Keiki. https://github.com/PneuC/Keiki",
        "[9] horstjens. stargame. https://github.com/horstjens/stargame",
        "[10] Foozle. Void Main Ship / Void Fleet Pack / Void Pickups Pack (CC0). https://foozlecc.itch.io/",
        "[11] 本项目 GitHub 仓库. https://github.com/ziqi-ning/plane-war-pygame",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.4
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        run = p.add_run(ref)
        set_run_font(run, "仿宋", 10.5)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for student, teammates in STUDENTS:
        global doc
        doc = Document()
        setup()
        build_cover(student)
        build_body(student, teammates)
        out = os.path.join(OUT_DIR, f"开题报告-{student}.docx")
        doc.save(out)
        print("saved", out)


if __name__ == "__main__":
    main()
