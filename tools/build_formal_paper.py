# -*- coding: utf-8 -*-
"""按学校《本科生课程设计论文》封面与参考格式生成三位成员的正式论文。"""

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
              "Player 移动与 Shift 精准模式、小怪路径与开火方式、ENEMY_SPECS / FORMATION_TABLE 等数值表及相关测试"),
    "覃亚鹏": ("整体玩法规则、关卡流程、数值平衡、道具系统与全模块集成",
              "PlaneWar 状态机与关卡推进、BOSS 技能表与平衡调参、道具与僚机、存档及整体联调"),
    "张灵彬": ("竞品调研、素材整理、测试与文档",
              "开源项目对比、CC0 素材贴图与背景处理、自动游玩与回归测试补充、README / CREDITS 及文档整理"),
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


def rich_para(runs, *, indent=True, before=0, after=0, line_spacing=1.5, align=None, size=12):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    if align is not None:
        p.alignment = align
    for text, font, sz, bold in runs:
        run = p.add_run(text)
        set_run_font(run, font, sz, bold)
    return p


def bullet(text, size=12):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.left_indent = Cm(0.85)
    pf.first_line_indent = Cm(-0.45)
    run = p.add_run("• " + text)
    set_run_font(run, "宋体", size)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.2
    run = p.add_run(text)
    set_run_font(run, "宋体", 10.5, False, (60, 70, 85))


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


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def mark_header_row(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_cell(cell, text, *, bold=False, size=10.5, color=None, font="宋体",
             align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    set_run_font(run, font, size, bold, color)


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

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)

    for name, before, after in (("Heading 1", 10, 4), ("Heading 2", 7, 2)):
        style = doc.styles[name]
        style.font.name = "宋体"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        style.font.size = Pt(12)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.5
        style.paragraph_format.keep_with_next = True


def cover_field(label_cell, value_cell, label, lines):
    label_cell.text = ""
    p = label_cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(label)
    set_run_font(run, "宋体", 13.5, True)
    value_cell.text = ""
    for idx, line in enumerate(lines):
        p = value_cell.paragraphs[0] if idx == 0 else value_cell.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.35
        run = p.add_run(line)
        set_run_font(run, "宋体", 14, False)
        para_bottom_border(p, sz=8)


def build_cover(student, teammates):
    para("（2026 -2027 学年第 1 学期）", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT,
         indent=False, before=6, after=22)
    para("重庆理工大学本科生课程设计论文", size=24, bold=True, font="宋体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=24, line_spacing=1.4)

    title_table = doc.add_table(rows=1, cols=2)
    title_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(title_table)
    left_cell, right_cell = title_table.rows[0].cells
    left_cell.width = Cm(3.5)
    right_cell.width = Cm(10.9)
    left_cell.text = ""
    for idx, text in enumerate(("课程设计", "论文题目：")):
        p = left_cell.paragraphs[0] if idx == 0 else left_cell.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.3
        run = p.add_run(text)
        set_run_font(run, "宋体", 15, True)
    right_cell.text = ""
    for idx, text in enumerate(("基于 Python + Pygame 的《飞机大战》", "游戏设计与实现")):
        p = right_cell.paragraphs[0] if idx == 0 else right_cell.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.3
        run = p.add_run(text)
        set_run_font(run, "宋体", 14, True)
        para_bottom_border(p, sz=8)

    para("", indent=False, after=0)
    table = doc.add_table(rows=8, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)
    for col, width in enumerate((4.0, 10.4)):
        for cell in table.columns[col].cells:
            cell.width = Cm(width)
    cover_field(table.rows[0].cells[0], table.rows[0].cells[1], "课 程 名 称", ["智能数据处理综合实践"])
    cover_field(table.rows[1].cells[0], table.rows[1].cells[1], "任 课 教 师", ["杨菁、彭宗举、全晓莉"])
    cover_field(table.rows[2].cells[0], table.rows[2].cells[1], "", ["管红令、景志敏、邹雪"])
    cover_field(table.rows[3].cells[0], table.rows[3].cells[1], "所 在 学 院", ["电气与电子工程学院"])
    cover_field(table.rows[4].cells[0], table.rows[4].cells[1], "姓　　名",
                [f"{student}                    （本人签字）"])
    cover_field(table.rows[5].cells[0], table.rows[5].cells[1], "学　　号", ["　　　　　　　　　　　　　　"])
    cover_field(table.rows[6].cells[0], table.rows[6].cells[1], "同 组 者",
                [f"{teammates[0]}        {teammates[1]}"])
    cover_field(table.rows[7].cells[0], table.rows[7].cells[1], "提 交 日 期", ["2026 年 12 月"])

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
        "5、课程设计论文由各学院（部）统一保存，以备查阅。",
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
    para("基于 Python + Pygame 的《飞机大战》", size=18, bold=True, font="宋体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=0, line_spacing=1.3)
    para("游戏设计与实现", size=18, bold=True, font="宋体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=6, line_spacing=1.3)
    para(student, size=14, bold=True, font="仿宋",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=10, line_spacing=1.3)

    rich_para([
        ("摘要：", "宋体", 12, True),
        ("本文围绕基于 Python 与 Pygame 的竖版休闲射击游戏《飞机大战》展开设计与实现。"
         "项目以课程实践为背景，从基础游戏循环起步，经过模块化重构、视觉升级、玩法内容扩充、"
         "自动化测试与自动游玩演示等阶段，最终形成包含 5 个关卡、10 种小怪、13 种编队、"
         "9 种敌方弹幕效果、3 种 BOSS 造型、14 种 BOSS 技能和 5 种道具的完整竖版射击游戏。"
         "系统采用数据驱动的数值表设计，将小怪属性、编队权重、BOSS 技能表与关卡缩放集中在 "
         "balance.py 中；纯逻辑模块支持独立测试，项目共包含 113 个 pytest 用例；"
         "自动游玩 AI 通过评估未来 11 帧的移动轨迹实现躲避弹幕、输出目标、拾取道具与释放大招，"
         "并可自动完成开始、切关、失败重试与通关循环。测试与模拟结果表明系统功能完整、"
         "运行稳定，具备较好的可维护性与可扩展性。", "仿宋", 12, False),
    ], indent=False, after=4)
    rich_para([
        ("关键词：", "宋体", 12, True),
        ("飞机大战；Pygame；游戏设计；数据驱动；自动测试；创新创业实践", "仿宋", 12, False),
    ], indent=False, after=8)

    # 1 引言
    doc.add_heading("1  引言", level=1)
    doc.add_heading("1.1  研究背景与意义", level=2)
    para("随着移动互联网与休闲娱乐需求的增长，单局时间短、上手门槛低的小游戏成为许多用户在碎片时间"
         "的选择。竖版飞机大战作为经典街机射击玩法的代表，规则直观、反馈直接、扩展性强，既适合作为"
         "程序设计与软件工程课程的综合实践项目，也适合作为创新创业训练中低成本验证产品想法的载体。")
    para("本项目以课程作业为起点，但并未停留在“能运行即可”的阶段。小组成员希望在有限时间内完成一个"
         "具有完整玩法闭环、可展示、可测试、可继续迭代的游戏原型：一方面训练 Python 编程、面向对象设计、"
         "游戏循环、碰撞检测、数据建模、自动化测试与版本管理等工程能力；另一方面通过调研开源竞品、"
         "分析用户需求与差异化机会，体验从需求、原型、验证到复盘的完整产品实践过程。")
    para("从实际价值看，项目最终形成了可运行的游戏、清晰的模块划分、集中的数值表、可复现的素材脚本、"
         "自动游玩演示和完整文档。它既可以作为课程演示作品，也可以作为后续加入音效、更多关卡、"
         "网页或小游戏平台适配的基础，具有继续深入开发的空间。")

    doc.add_heading("1.2  相关开源项目与现状分析", level=2)
    para("为避免重复造轮子，项目组检索并对比了多类开源竞品。LukeTsengTW 的 pygame_space_shooting_game "
         "提供 15 关战役、升级商店、硬核模式、自动化测试与 CI，并整理了 CC0 飞船与道具素材，其关卡解锁、"
         "存档合并和测试结构具有很高参考价值；g-brrzzn 的 shootemup-Pygame 采用模块化引擎结构，包含"
         "编队管理、多武器、道具摇摆和多种 BOSS 弹幕，对状态机与波次设计很有启发；msaad1999 的 GREY "
         "通过分数触发升级与 HP 变化，展示了随进度增强的节奏；Junieson 的 PlaneGame 则以经典飞机大战"
         "形态覆盖 BOSS、血条、增益道具和音效。")
    para("此外，mattgriffi 的 bullet-hell-shooter 展示了多阶段 BOSS、螺旋弹、爆炸分裂弹、追踪弹与环形弹；"
         "PneuC 的 Keiki 提供了数据驱动弹幕与梯形渐宽发射器；horstjens 的 stargame 提供墙壁反弹子弹、"
         "多 BOSS 与激光护盾；mynameis7 的 Pyvious 与 vvendigo 的 Depths-of-Mars 则在敌机路径、编队"
         "模式和垂直关卡节奏方面提供了参考。本项目在借鉴这些设计思路的基础上，结合课程场景和中文界面"
         "需求，形成了自己的组合：5 关短流程、3 种 BOSS 造型、9 种弹幕、14 种 BOSS 技能、自动游玩演示"
         "以及 113 个自动化测试。")

    doc.add_heading("1.3  主要工作与团队分工", level=2)
    para("本文的主要工作包括：第一，完成需求分析与系统架构设计，确定玩家、小怪、编队、弹幕、BOSS、"
         "道具、关卡、存档与自动游玩等模块的边界；第二，采用数据驱动方式组织数值表和技能表，降低扩展"
         "与平衡调整成本；第三，实现完整的游戏循环、碰撞判定、关卡推进、存档和界面；第四，设计自动"
         "游玩 AI 与多层级自动化测试，并开展多随机种子模拟与真实窗口验证；第五，整理素材管线、开源"
         "致谢与项目文档。团队分工如表 1 所示。")
    add_table(
        ["成员", "负责内容", "具体工作"],
        [
            ["宁梓淇", ROLES["宁梓淇"][0], ROLES["宁梓淇"][1]],
            ["覃亚鹏", ROLES["覃亚鹏"][0], ROLES["覃亚鹏"][1]],
            ["张灵彬", ROLES["张灵彬"][0], ROLES["张灵彬"][1]],
        ],
        widths=[1.8, 4.6, 8.2],
        table_cap="表 1  团队分工",
    )

    # 2 需求分析与总体设计
    doc.add_heading("2  需求分析与总体设计", level=1)
    doc.add_heading("2.1  功能需求", level=2)
    para("面向课程演示与休闲玩家的使用场景，本项目将功能需求归纳为玩家操作、战斗内容、关卡与 BOSS、"
         "道具与成长、存档与界面、自动游玩与测试六个方面，具体如表 2 所示。")
    add_table(
        ["模块", "功能需求"],
        [
            ["玩家操作", "支持方向键 / WASD 与鼠标移动；Shift 精准模式（减速、判定框缩小并显示判定点）；"
                       "空格连发；Q 清屏大招；P / Esc 暂停；M 切换键鼠；T / F2 开关自动游玩"],
            ["战斗内容", "10 种小怪，具有不同血量、路径、开火方式与死亡效果；13 种编队按关卡权重随机组合；"
                       "9 种敌方弹幕效果，包括直线、波动、追踪、分裂、加速、地雷、反弹、弧线和激光柱"],
            ["关卡与 BOSS", "5 个关卡，每关 4~8 波编队与关底 BOSS；3 种 BOSS 造型；14 种 BOSS 技能与"
                          "普通/狂暴两套技能表；通关奖励、关卡解锁与胜利界面"],
            ["道具与成长", "回血、升火力、充能、护盾、僚机五种道具；三档火力；能量满 100 释放清屏大招；"
                        "每关 10 杀保底掉落，首个保底必为僚机"],
            ["存档与界面", "JSON 存档支持默认值合并、类型校验、原子写入与旧格式兼容；像素风贴图、"
                        "5 套关卡背景、主菜单背景、HUD、暂停与结算界面"],
            ["自动游玩与测试", "自动游玩 AI 自动走位、开火、放大招，支持自动开始、切关、失败重试与通关循环；"
                            "113 个 pytest 测试、素材构建脚本与 CI 配置模板"],
        ],
        widths=[2.7, 11.9],
        table_cap="表 2  系统主要功能需求",
    )
    doc.add_heading("2.2  非功能需求", level=2)
    para("除功能外，项目还关注以下非功能需求：一是可玩性，要求操作响应及时、弹幕规则可理解、失败反馈"
         "明确，并通过保底掉落、键鼠双模式、精准模式和自动演示降低上手门槛；二是可维护性，要求模块"
         "边界清晰、数值与逻辑分离、命名统一，关键逻辑可独立测试；三是可扩展性，新增小怪、弹幕、BOSS "
         "或关卡时尽量只扩展数据表与少量分发逻辑；四是兼容性与健壮性，要求存档损坏或旧版本时可以回退"
         "默认值，窗口与按键输入在常见环境下稳定；五是可测试性，纯逻辑模块不依赖 Pygame，渲染测试可"
         "在无头显示驱动下运行。")

    doc.add_heading("2.3  系统总体架构", level=2)
    para("系统采用分层的模块化架构，主要包括：balance.py 负责全局数值表与纯函数平衡计算；entities.py "
         "封装玩家、敌机、弹幕、BOSS、道具、僚机和粒子等实体；plane_war.py 负责主循环、输入、关卡流程、"
         "碰撞判定、自动游玩状态切换与界面绘制；autopilot.py 实现自动游玩决策；save_manager.py 负责"
         "存档读写；assets/ 与 tools/ 管理贴图、背景与素材生成脚本。系统架构如图 1 所示，各模块职责"
         "如表 3 所示。")
    add_figure("07_architecture.png", 14.4, "图 1  系统架构与模块关系")
    add_table(
        ["文件 / 目录", "主要职责"],
        [
            ["balance.py", "全局数值表与平衡纯函数：10 种小怪、13 种编队、3 种 BOSS 档案与 14 种技能表、"
                         "关卡缩放、掉落权重与关卡解锁规则"],
            ["entities.py", "Player、Enemy、Boss、EnemyBullet、PowerBall、Drone、Particle、Star 等实体；"
                          "负责贴图加载、运动、开火、受击与碰撞辅助"],
            ["plane_war.py", "PlaneWar 主循环、输入处理、关卡推进、碰撞判定、得分与道具处理、自动游玩"
                           "状态切换与界面绘制"],
            ["autopilot.py", "自动游玩 AI：24 个方向、未来 11 帧的轨迹评分；输出移动方向、开火与大招决策，"
                           "不依赖 Pygame"],
            ["save_manager.py", "存档默认值合并、类型校验、原子写入与旧版 high_score.json 兼容"],
            ["assets/ 与 tools/", "像素贴图、5 套关卡背景与主菜单背景；build_assets.py 与 "
                                "process_backgrounds.py 负责可复现的素材构建与裁剪"],
            ["tests/ 与 ci/", "113 个 pytest 测试用例；可选 GitHub Actions 配置模板"],
        ],
        widths=[2.9, 11.7],
        table_cap="表 3  系统模块划分与职责",
    )

    doc.add_heading("2.4  开发环境与技术选型", level=2)
    para("开发环境为 Windows，语言采用 Python 3.10+，游戏框架采用 Pygame 2.6.1。选择 Python 与 Pygame "
         "主要因为其语法清晰、文档丰富、跨平台运行且适合快速原型；图像处理与素材脚本使用 Pillow；"
         "自动化测试使用 pytest；版本管理使用 Git 并托管于 GitHub。项目不依赖数据库和服务器，存档"
         "采用本地 JSON 文件，降低部署与使用成本。为支持自动化测试，渲染测试使用 dummy 显示驱动，"
         "无需真实窗口即可执行。")

    # 3 详细设计与实现
    doc.add_heading("3  详细设计与实现", level=1)
    doc.add_heading("3.1  玩家控制与碰撞判定", level=2)
    para("玩家通过方向键、WASD 或鼠标移动，空格键连发，Q 键在能量满 100 时释放清屏大招。按住 Shift "
         "进入精准模式：移动速度降到 45%，判定框从普通状态的 34×44 缩小为 26×36，并在中心显示青色"
         "判定点。碰撞判定使用独立 hitbox 而不是整机贴图矩形，使弹幕躲避更符合玩家直觉。受击后"
         "玩家进入 120 帧无敌闪烁，生命减一并降低一级火力；护盾道具提供 6 秒无敌；当能量不足时按 Q "
         "会显示“能量不足”提示。核心代码节选如下。")
    add_code_block([
        "class Player(pygame.sprite.Sprite):",
        "    @property",
        "    def hitbox(self):",
        '        shrink = PLAYER["focus_hitbox_shrink"] if self.focused else PLAYER["hitbox_shrink"]',
        "        return self.rect.inflate(*shrink)",
        "",
        "    def apply_damage(self):",
        "        if self.invincible > 0 or self.shield > 0:",
        "            return False",
        "        self.lives -= 1",
        '        self.invincible = PLAYER["invincible_frames"]',
        "        self.firepower = max(1, self.firepower - 1)",
        "        return True",
    ], "代码 1  玩家判定框与受击逻辑（节选自 entities.py）")
    add_figure_pair("01_menu.png", "02_gameplay.png", 6.9,
                    "图 2  游戏主菜单与第 3 关战斗画面（左：主菜单；右：战斗画面）")
    para("游戏主菜单与战斗画面如图 2 所示。主菜单提供选关、键鼠切换与自动游玩开关；战斗界面显示"
         "得分、最高分、关卡、生命、能量条、火力等级与 BOSS 血条，受击和道具拾取均有粒子与提示反馈。")

    doc.add_heading("3.2  小怪与编队系统", level=2)
    para("小怪并不是简单换色，而是由移动路径、开火方式和死亡效果共同区分。项目共实现 10 种小怪："
         "侦察机直线快速下降；护卫舰波浪前进并单发直射；重型支援舰缓慢直线并三向散射；俯冲蜂群"
         "蛇形或加速俯冲；悬停炮艇进入上半屏后左右横移并瞄准玩家；分裂母机发射大型分裂弹；投弹机"
         "投放延时地雷；环绕炮台绕圈并周期性发射八向环形弹；运载母舰被击毁时分裂出两架俯冲蜂群；"
         "弹跳炮艇发射左右墙壁反弹弹。小怪造型与定位如图 3 所示。")
    add_figure("05_enemies.png", 14.4, "图 3  十种小怪造型与行为定位")
    para("编队系统使用 FORMATION_TABLE 为每个关卡配置权重，共 13 种编队，包括横排、V 字、斜线、集群、"
         "横穿、钳形、蜂群、炮艇、母机、投弹、环绕、弹跳与母舰编队。每次生成波次时按当前关卡权重随机"
         "选择编队，再按照 formation_layout 计算出生点与路径；同一关卡的每一局都有不同分布。为改善"
         "新手体验，每关累计 10 次未掉落击杀会触发一次保底掉落，且每关首个保底道具必为僚机。")

    doc.add_heading("3.3  弹幕系统", level=2)
    para("敌方弹幕从单一匀速直线扩展到 9 种效果：直线弹匀速飞行；波动弹一边前进一边左右摆动；"
         "追踪弹缓慢转向玩家，180 帧后停止追踪；分裂弹飞行 50 帧后分裂为三发直线弹；加速弹速度"
         "逐帧递增；地雷飞行 60 帧后停住，90 帧时爆出八向弹；弹跳弹碰到左右边界反弹，4 次后消失；"
         "弧线弹持续向一侧弯曲；激光柱先显示 45 帧红色警示线，再变成 18 帧粗激光，预警阶段不会伤人。"
         "弹幕效果与图标如图 4 所示。")
    add_figure("06_bullets.png", 13.6, "图 4  九种敌方弹幕效果")
    para("在实现上，EnemyBullet 通过 effect 字段统一管理弹幕行为，并在 _ASSETS 中映射对应的贴图；"
         "需要生成新弹幕的分裂与地雷效果会通过传入的 Sprite 分组创建子弹；追踪与激光柱等特殊弹幕"
         "在自动游玩系统中需要额外的虚拟威胁点处理。这样的设计让新增弹幕类型时只需扩展数据与单个"
         "分支，而不必修改主循环。")

    doc.add_heading("3.4  BOSS 系统", level=2)
    para("每关末尾会出现 BOSS，项目共设计 3 种 BOSS 造型：第 1-2 关为红色战列巡洋舰，第 3-4 关为"
         "紫色无畏舰，第 5 关为绿色霸主母舰；三者的体型、悬浮高度、左右摆动幅度和上下浮动幅度在 "
         "BOSS_PROFILES 中配置。BOSS 技能共 14 种：扇形弹、瞄准三连、宽弧弹幕、波动弹扇、追踪弹三连、"
         "分裂球、左右扫射扇、加速弹五连、弹跳弹扇、延时地雷、弧线弹、梯形渐宽弹幕、竖直激光柱和"
         "召唤两架俯冲蜂群。三种 BOSS 造型如图 5 所示。")
    add_figure("04_boss_showcase.png", 14.4, "图 5  三种 BOSS 造型（第 1-2 关、第 3-4 关、第 5 关）")
    para("BOSS 技能由 BOSS_PATTERNS 数据表按关卡与普通/狂暴阶段轮换：第 1 关普通阶段 4 种技能，"
         "第 5 关狂暴阶段达到 12 种。BOSS 血量低于 50% 时进入狂暴阶段，屏幕显示“BOSS 狂暴！”横幅，"
         "攻击间隔缩短为 0.8 倍，技能表切换为更密集的狂暴表，血条变为金色。第 5 关 BOSS 狂暴状态"
         "如图 6 所示。")
    add_figure("03_boss_laser.png", 8.0, "图 6  第 5 关 BOSS 狂暴与激光柱（自动游玩模式）")
    add_code_block([
        'BOSS_PATTERNS = {',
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
    ], "代码 2  数据驱动的 BOSS 技能表（节选自 balance.py）")

    doc.add_heading("3.5  道具与成长系统", level=2)
    para("道具系统包含回血、升火力、充能、护盾与僚机五种类型。回血道具恢复 1 条生命（上限 5）；升火力"
         "提升 1 级火力（上限 3 级，对应单发、双发、三路带偏角射击）；充能增加 25 点能量；护盾提供 6 秒"
         "无敌；僚机道具召唤或刷新最多 2 架僚机，僚机跟随玩家并自动索敌开火，持续 20 秒。道具类型"
         "按权重抽取（回血 20、火力 26、充能 28、护盾 16、僚机 10），掉落概率随小怪类型与关卡略有"
         "提升，并配合每关 10 杀保底机制保证道具出现频率。")
    para("能量系统与火力系统形成另一个成长维度：击落不同小怪获得 3 到 14 点能量，拾取充能道具"
         "获得 25 点能量，满 100 后可按 Q 释放清屏大招，清除敌机与敌方子弹并对 BOSS 造成 25 点伤害。"
         "玩家受击会降低一级火力，形成风险与收益的平衡。")

    doc.add_heading("3.6  关卡流程与存档设计", level=2)
    para("游戏采用显式状态机管理流程：START（主菜单）、PLAY（游戏进行中）、PAUSE（暂停）、"
         "STAGE_CLEAR（过关结算）、VICTORY（通关）和 OVER（游戏结束）。主菜单按回车或自动游玩计时"
         "开始游戏；PLAY 中按 P 或 Esc 暂停；击破 BOSS 进入 STAGE_CLEAR 并结算奖励；第 5 关击破后"
         "进入 VICTORY；生命归零进入 OVER 并保存最高分。状态与关卡流程如图 7 所示。")
    add_figure("08_flow.png", 14.4, "图 7  游戏状态与关卡流程")
    para("关卡系统共 5 关，每关波数为 4 + (关卡 - 1)，波次间隔随关卡缩短。小怪血量、速度、开火概率、"
         "分数、BOSS 血量与技能表均随关卡缩放，例如普通小怪血量从第 1 关的 1 提升到第 5 关的 2，"
         "重型支援舰血量从 8 提升到 18，BOSS 血量从 70 提升到 250。")
    para("存档文件保存最高分、已解锁最高关卡和键盘/鼠标操作方式。save_manager.py 在读取时对 JSON 进行"
         "容错处理：捕获文件缺失与解析异常，合并默认值并校验类型与范围，同时兼容旧版仅包含 high_score "
         "的文件；写入时先创建临时文件再通过 os.replace 原子替换，避免写入过程中断导致存档损坏。")

    doc.add_heading("3.7  自动游玩 AI 设计", level=2)
    para("自动游玩模块 autopilot.py 不依赖 Pygame，是一个纯 Python 决策模块。每一帧，AI 从玩家当前"
         "位置出发，在 24 个方向、未来 11 帧的轨迹上评估代价：对敌弹预测位置进行碰撞风险加权，"
         "激光柱按整列生成虚拟威胁点，反弹弹同时考虑镜像方向，追踪弹按指向玩家的方向近似；"
         "对敌机和 BOSS 预测位置设置大权重避让；对终点位置考虑与最近敌人或 BOSS 的横向对准、"
         "道具吸引、偏好高度与边界惩罚。选择代价最小的方向后，由游戏按玩家速度移动，并持续自动开火；"
         "能量满且存在 BOSS 或附近弹幕、敌机达到条件时自动放大招。核心轨迹评分代码节选如下。")
    add_code_block([
        "for dx, dy in directions:",
        "    x, y = px, py",
        "    cost = 0.0",
        "    for k in range(1, HORIZON + 1):",
        "        x = min(max(x + dx * SPEED, left), right)",
        "        y = min(max(y + dy * SPEED, top), bottom)",
        "        for bx, by, bvx, bvy in nearby_bullets:",
        "            fx, fy = bx + bvx * k, by + bvy * k",
        "            d2 = (x - fx) ** 2 + (y - fy) ** 2",
        "            if d2 < danger2:",
        "                cost += ((DANGER - math.sqrt(d2)) / DANGER) ** 2 * WEIGHT",
        "    cost += abs(y - pref_y) * 0.45",
    ], "代码 3  自动游玩轨迹候选评分（节选自 autopilot.py）")
    para("自动游玩不仅负责 PLAY 状态下每帧的移动、开火和大招决策，还接管状态切换：在主菜单等待约 "
         "0.7 秒后自动开始当前已解锁关卡；过关自动进入下一关；失败自动重试本关；通关后返回主菜单并从"
         "第 1 关循环。按 T 或 F2 可随时开启或关闭自动游玩，游戏画面顶部显示“自动游玩中”，"
         "暂停界面也会显示当前开关状态。")

    doc.add_heading("3.8  界面与素材管线", level=2)
    para("界面与视觉使用统一的像素风格。玩家机拥有 4 种受损外观，随剩余生命变化；小怪与 BOSS 受击"
         "时通过白色轮廓剪影闪烁；HUD 文字增加阴影，生命值使用小飞机图标，顶部显示得分、最高分、"
         "关卡、生命与自动游玩状态，底部显示能量条与火力等级。项目包含 5 套关卡星云背景与 1 套"
         "主菜单背景，不同关卡视觉氛围不同。")
    para("素材管线通过脚本管理：tools/build_assets.py 从参考仓库中整理的 CC0 素材缩放、换色并生成"
         "能量图标、加速弹等自定义图标；tools/process_backgrounds.py 将背景裁剪为 480×700。"
         "素材许可与来源记录在 CREDITS.md 与 README 中，未声明许可的参考项目只借鉴设计思路，"
         "不复制代码或素材。")

    # 4 测试与结果
    doc.add_heading("4  系统测试与结果分析", level=1)
    doc.add_heading("4.1  测试环境与方法", level=2)
    para("测试环境为 Python 3.10+、Pygame 2.6.1 与 pytest，渲染测试使用 dummy 显示驱动和音频驱动，"
         "无需真实窗口即可运行。测试分为三类：一是 balance.py、save_manager.py、autopilot.py 等"
         "纯逻辑模块的单元测试；二是实体与流程测试，覆盖小怪路径、弹幕效果、BOSS 技能、母舰分裂、"
         "Shift 判定、Q 大招、自动游玩状态切换等；三是界面与素材测试，包括贴图尺寸、受击白闪和各界面"
         "绘制的烟测。测试分类与覆盖内容如表 4 所示。")
    add_table(
        ["测试类别", "覆盖内容"],
        [
            ["数值与平衡", "关卡缩放、敌机血量/分数、BOSS 血量/技能表、编队权重、道具权重、关卡解锁"],
            ["实体行为", "玩家判定框与受击、Shift 精准模式、空格射击冷却、小怪路径与开火、"
                       "BOSS 技能与狂暴、自动生成与母舰分裂"],
            ["弹幕效果", "直线/波动/追踪/分裂/加速/地雷/弹跳/弧线/激光柱的移动、分裂、预警与危险判定"],
            ["流程与存档", "状态切换、自动游玩开始/切关/重试/循环、存档容错、原子写入、旧格式兼容"],
            ["界面与素材", "贴图尺寸、受击白闪、主菜单/战斗/暂停/过关/胜利/失败界面绘制烟测"],
        ],
        widths=[3.1, 11.5],
        table_cap="表 4  测试分类与覆盖内容",
    )
    doc.add_heading("4.2  功能测试结果", level=2)
    para("执行 python -m pytest -q 后，113 个测试全部通过。测试覆盖了 10 种小怪路径与开火模式、"
         "9 种弹幕效果、14 种 BOSS 技能、3 种 BOSS 造型与技能表、自动游玩决策（躲弹、对准、躲避敌机、"
         "道具吸引、大招条件）以及自动流程切换。对于历史上出现的真实交互问题，如 M 键只在主菜单"
         "生效、Shift 判定未参与碰撞、能量不足按 Q 无反馈等，项目补充了对应的按键级与碰撞级回归用例，"
         "并用真实游戏窗口发送按键消息进行复核。")

    doc.add_heading("4.3  自动游玩模拟与结果分析", level=2)
    para("为验证内容和难度是否可通关，项目使用 5 个随机种子运行无头自动游玩模拟，每个种子模拟约 "
         "330 秒游戏时间，记录通关情况与死亡次数。结果如表 5 所示：5 个种子中有 4 个零死亡通关全部"
         " 5 关并进入下一轮循环，1 个种子在第 5 关 BOSS 处死亡两次后自动重试。模拟中脚本逻辑推进速度"
         "达到每秒千帧以上，说明逻辑性能充足；实际 60 FPS 下，完整通关 5 关约需 4 至 5 分钟。")
    add_table(
        ["随机种子", "结果（330 秒窗口）", "死亡次数"],
        [
            ["42", "零死亡通关 5 关并循环下一轮", "0"],
            ["7", "第 5 关 BOSS 处失败后自动重试", "2"],
            ["99", "零死亡通关 5 关并循环下一轮", "0"],
            ["123", "零死亡通关 5 关并循环下一轮", "0"],
            ["2024", "零死亡通关 5 关并循环下一轮", "0"],
        ],
        widths=[2.8, 9.0, 2.8],
        table_cap="表 5  自动游玩随机种子模拟结果",
    )

    doc.add_heading("4.4  典型问题与改进", level=2)
    para("项目迭代过程中出现了多次“测试通过但真实体验有问题”的情况，典型问题与改进如表 6 所示。"
         "这些问题说明：验证要贴近真实使用场景，不能只验证预设路径；玩家可操作的功能应有按键或"
         "交互级测试；数值设计需要通过模拟或数据验证。")
    add_table(
        ["问题", "根因", "改进"],
        [
            ["手动测试时 M 键无反应", "代码只在主菜单状态处理 M", "主菜单、游戏内、暂停均可切换并显示提示，补按键测试"],
            ["Shift 缩小只显示判定点", "hitbox 未参与碰撞判定", "碰撞改用 hitbox：普通 34×44，精准 26×36"],
            ["僚机几乎见不到", "掉落率与权重相乘后过低", "每关 10 杀保底，首个保底必为僚机"],
            ["能量不足按 Q 无反馈", "直接返回，没有用户提示", "显示“能量不足”横幅，满能量清屏并伤害 BOSS"],
            ["自动 AI 卡在角落", "移动未按 AI 安全边界裁剪", "按 auto_bounds 裁剪并补充虚拟威胁点"],
            ["后期难度陡增", "新技能与技能表叠加，弹幕密度过高", "多随机种子模拟，调整 BOSS 血量、攻击间隔与弹数"],
        ],
        widths=[4.0, 4.6, 6.0],
        table_cap="表 6  典型问题与改进记录",
    )
    doc.add_heading("4.5  结果分析", level=2)
    para("综合测试与演示结果，项目完成了预期的功能与质量目标：游戏流程完整、内容较丰富、操作和道具"
         "反馈清晰、存档可靠、测试覆盖充分，并具备可自动演示的能力。同时也要看到，自动游玩模拟只反映"
         "程序逻辑层面的可通关性，不能完全替代真实玩家的操作体验和难度感受；项目后续仍需要开展真人"
         "试玩和更细粒度的数值打磨。")

    # 5 总结与展望
    doc.add_heading("5  总结与展望", level=1)
    doc.add_heading("5.1  工作总结", level=2)
    para("本文完成了一个基于 Python 与 Pygame 的竖版休闲射击游戏《飞机大战》的设计与实现。项目采用"
         "数据驱动的模块化架构，实现了玩家操作、10 种小怪与 13 种编队、9 种敌方弹幕、3 种 BOSS 造型"
         "与 14 种技能、5 种道具、5 个关卡、存档、自动游玩和完整界面；通过 113 个自动化测试和多随机"
         "种子模拟验证了系统质量。项目还沉淀了素材构建脚本、开源竞品调研、许可致谢和文档，具备了"
         "较好的可维护性与继续扩展的基础。")
    doc.add_heading("5.2  不足与展望", level=2)
    para("当前项目仍存在一些不足：尚未加入音效与背景音乐，关卡数量和剧情包装有限，只支持本地单机"
         "存档，缺少大规模真实玩家测试和商业化验证；背景素材来源已在文档中注明，若公开商用需再次"
         "核查授权或替换为原创素材。后续可以从以下方向继续改进：短期内补充 CC0 音效与音乐、加入"
         "难度选择、成就和本地排行榜；中期适配网页或小游戏平台，设计每日挑战与关卡包，开展小范围"
         "用户测试；长期建设原创美术与音乐、关卡编辑器或社区关卡，并探索面向编程教学的任务模式。"
         "通过持续迭代，这一课程原型可以进一步发展成更完整、更具传播力的作品。")

    # 致谢与参考文献
    doc.add_heading("参考文献", level=1)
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
        "[10] mynameis7. Pyvious. https://github.com/mynameis7/Pyvious",
        "[11] vvendigo. Depths-of-Mars. https://github.com/vvendigo/Depths-of-Mars",
        "[12] Foozle. Void Main Ship / Void Fleet Pack / Void Pickups Pack (CC0). https://foozlecc.itch.io/",
        "[13] 本项目 GitHub 仓库. https://github.com/ziqi-ning/plane-war-pygame",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.4
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        run = p.add_run(ref)
        set_run_font(run, "仿宋", 10.5)

    doc.add_heading("致谢", level=1)
    para("感谢课程任课教师对项目选题、实践方法和报告撰写的指导，感谢小组成员的协作与反复试玩反馈。"
         "感谢开源社区分享的 Pygame、开源竞品项目与 CC0 素材，为本项目的设计与实现提供了重要参考。"
         "也感谢所有参与试玩并提出改进建议的同学。")

    doc.add_heading("附录 A  运行与测试方式", level=1)
    add_code_block([
        "python -m pip install -r requirements.txt",
        "python plane_war.py",
        "",
        "python -m pip install -r requirements-dev.txt",
        "python -m pytest -q",
    ], "运行游戏与执行自动化测试的命令")
    para("运行环境：Python 3.10+、Pygame 2.6.1；测试使用 dummy 显示驱动。主菜单按 T 或 F2 可开启"
         "自动游玩演示。", indent=False, after=4)


def add_review_page():
    doc.add_page_break()
    table = doc.add_table(rows=2, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.columns[0].width = Cm(15.4)
    for row in table.rows:
        row.cells[0].width = Cm(15.4)
    table.rows[0].height = Cm(1.05)
    table.rows[1].height = Cm(21.8)
    header_cell = table.rows[0].cells[0]
    header_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    header_cell.text = ""
    p = header_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("批阅教师意见")
    set_run_font(run, "宋体", 14, True)

    body = table.rows[1].cells[0]
    body.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    body.text = ""
    blank_para = body.paragraphs[0]
    blank_para.paragraph_format.space_before = Pt(120)
    blank_para.paragraph_format.space_after = Pt(0)
    p = body.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.1)
    p.paragraph_format.space_before = Pt(80)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("经综合评价，论文得分为：")
    set_run_font(run, "宋体", 12, False)
    for _ in range(5):
        sp = body.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(0)
    p = body.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    run = p.add_run("批阅教师签名：")
    set_run_font(run, "宋体", 12, True)
    p = body.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    run = p.add_run("批阅日期：")
    set_run_font(run, "宋体", 12, True)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for student, teammates in STUDENTS:
        global doc
        doc = Document()
        setup()
        build_cover(student, teammates)
        build_body(student, teammates)
        add_review_page()
        out = os.path.join(OUT_DIR, f"正式论文-{student}.docx")
        doc.save(out)
        print("saved", out)


if __name__ == "__main__":
    main()
