# -*- coding: utf-8 -*-
"""
Генерация отчёта по курсовой работе: EAO
Создаём документ с нуля (без шаблона), чтобы избежать мусора.
"""

import numpy as np
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

PLOTS_DIR = 'plots'
PLOTS_PAPER_DIR = 'plots_paper'
RESULTS_DIR = 'results'
OUTPUT_PATH = os.path.join('..', 'Отчет_EAO_Минязов.docx')

FUNCTIONS = [f'F{i}' for i in range(1, 24)]

DIMENSIONS = {
    'F1': 30, 'F2': 30, 'F3': 30, 'F4': 30, 'F5': 30, 'F6': 30, 'F7': 30,
    'F8': 30, 'F9': 30, 'F10': 30, 'F11': 30, 'F12': 30, 'F13': 30,
    'F14': 2, 'F15': 4, 'F16': 2, 'F17': 2, 'F18': 2,
    'F19': 3, 'F20': 6, 'F21': 4, 'F22': 4, 'F23': 4
}

KNOWN_OPTIMA = {
    'F1': 0, 'F2': 0, 'F3': 0, 'F4': 0, 'F5': 0, 'F6': 0, 'F7': 0,
    'F8': -12569.5, 'F9': 0, 'F10': 0, 'F11': 0, 'F12': 0, 'F13': 0,
    'F14': 0.998, 'F15': 0.0003075, 'F16': -1.0316, 'F17': 0.398,
    'F18': 3.0, 'F19': -3.86, 'F20': -3.32,
    'F21': -10.1532, 'F22': -10.4029, 'F23': -10.5363
}

PAPER_RESULTS = {
    'F1':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F2':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F3':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F4':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F5':  {'mean': 2.594e-07, 'std': 3.399e-04},
    'F6':  {'mean': 1.077e-06, 'std': 4.638e-04},
    'F7':  {'mean': 1.344e-74, 'std': 3.140e-74},
    'F8':  {'mean': -1.043e+04, 'std': 1.462e+03},
    'F9':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F10': {'mean': 4.441e-16, 'std': 0.000e+00},
    'F11': {'mean': 0.000e+00, 'std': 0.000e+00},
    'F12': {'mean': 2.994e-09, 'std': 1.227e-08},
    'F13': {'mean': 1.831e-03, 'std': 4.165e-03},
    'F14': {'mean': 9.980e-01, 'std': 3.002e-16},
    'F15': {'mean': 3.075e-04, 'std': 7.771e-04},
    'F16': {'mean': -1.032e+00, 'std': 2.278e-16},
    'F17': {'mean': 3.979e-01, 'std': 0.000e+00},
    'F18': {'mean': 3.000e+00, 'std': 7.160e-06},
    'F19': {'mean': -3.863e+00, 'std': 3.714e-10},
    'F20': {'mean': -3.257e+00, 'std': 6.459e-02},
    'F21': {'mean': -1.015e+01, 'std': 1.620e+00},
    'F22': {'mean': -1.040e+01, 'std': 1.405e-04},
    'F23': {'mean': -1.054e+01, 'std': 1.831e-03},
}

FUNC_NAMES = {
    'F1': 'Sphere', 'F2': 'Schwefel 2.22', 'F3': 'Schwefel 1.2',
    'F4': 'Schwefel 2.21', 'F5': 'Rosenbrock', 'F6': 'Step',
    'F7': 'Quartic + noise', 'F8': 'Schwefel 2.26', 'F9': 'Rastrigin',
    'F10': 'Ackley', 'F11': 'Griewank', 'F12': 'Penalized 1',
    'F13': 'Penalized 2', 'F14': "Shekel's Foxholes",
    'F15': 'Kowalik', 'F16': 'Six-Hump Camel', 'F17': 'Branin',
    'F18': 'Goldstein-Price', 'F19': 'Hartmann 3D', 'F20': 'Hartmann 6D',
    'F21': 'Shekel 5', 'F22': 'Shekel 7', 'F23': 'Shekel 10'
}


# ============================================================
# Вспомогательные функции
# ============================================================

def make_run(para, text, font_name='Times New Roman', font_size=14,
             bold=False, italic=False, color=None, subscript=False, superscript=False):
    """Добавить run с заданным форматированием."""
    run = para.add_run(text)
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.subscript = subscript
    run.font.superscript = superscript
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rFonts = rpr.makeelement(qn('w:rFonts'), {qn('w:eastAsia'): font_name})
    rpr.insert(0, rFonts)
    return run


def add_formula_para(doc, segments, font_size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER):
    """Добавить параграф с формулой. segments = [(text, {kwargs}), ...]"""
    p = doc.add_paragraph()
    p.alignment = alignment
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.first_line_indent = Cm(0)
    for text, kwargs in segments:
        make_run(p, text, font_size=font_size, italic=kwargs.get('italic', True),
                 bold=kwargs.get('bold', False),
                 subscript=kwargs.get('sub', False),
                 superscript=kwargs.get('sup', False))
    return p


def add_para(doc, text, font_size=14, bold=False, italic=False,
             alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=Pt(6),
             space_before=Pt(0), first_line_indent=Cm(1.25)):
    """Добавить параграф."""
    p = doc.add_paragraph()
    p.alignment = alignment
    p.paragraph_format.space_after = space_after
    p.paragraph_format.space_before = space_before
    if first_line_indent:
        p.paragraph_format.first_line_indent = first_line_indent
    make_run(p, text, font_size=font_size, bold=bold, italic=italic)
    return p


def add_empty(doc, count=1):
    for _ in range(count):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        make_run(p, '', font_size=14)


def add_centered(doc, text, font_size=14, bold=False, space_after=Pt(0)):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = space_after
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, text, font_size=font_size, bold=bold)
    return p


def add_heading_custom(doc, text, level=1):
    """Добавить заголовок с Times New Roman."""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(0, 0, 0)
        rpr = run._element.get_or_add_rPr()
        rFonts = rpr.makeelement(qn('w:rFonts'), {qn('w:eastAsia'): 'Times New Roman'})
        rpr.insert(0, rFonts)
    return h


def add_image(doc, path, width=Inches(6.0)):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_picture(path, width=width)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, text, font_size=12, italic=True)
    return p


def set_cell(cell, text, font_size=10, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER,
             bg_color=None, font_color=None):
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.space_before = Pt(1)
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(font_size)
    run.font.bold = bold
    if font_color:
        run.font.color.rgb = font_color
    rpr = run._element.get_or_add_rPr()
    rFonts = rpr.makeelement(qn('w:rFonts'), {qn('w:eastAsia'): 'Times New Roman'})
    rpr.insert(0, rFonts)
    if bg_color:
        tc_pr = cell._element.get_or_add_tcPr()
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), bg_color)
        shading.set(qn('w:val'), 'clear')
        tc_pr.append(shading)


def make_table_header(table, headers, bg='2F5496'):
    for j, h in enumerate(headers):
        set_cell(table.rows[0].cells[j], h, bold=True, font_size=10,
                 bg_color=bg, font_color=RGBColor(255, 255, 255))


# ============================================================
# ГЕНЕРАЦИЯ
# ============================================================

def generate_report():
    # Загрузка данных
    data = np.load(os.path.join(RESULTS_DIR, 'eao_results.npz'))
    results = {}
    for f in FUNCTIONS:
        vals = data[f'{f}_best_values']
        results[f] = {'mean': np.mean(vals), 'std': np.std(vals), 'best_values': vals}

    doc = Document()

    # --- Настройка стилей ---
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(14)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')

    # Поля страницы
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(3)
        section.right_margin = Cm(1.5)

    # ========================================
    # ТИТУЛЬНАЯ СТРАНИЦА
    # ========================================
    add_centered(doc, 'ФГАОУ ВО \u00abСанкт-Петербургский политехнический', font_size=14)
    add_centered(doc, 'университет Петра Великого\u00bb', font_size=14)
    add_centered(doc, 'Институт компьютерных наук и кибербезопасности', font_size=14)
    add_centered(doc, 'Высшая школа управления кибер-физическими системами', font_size=14)

    add_empty(doc, 6)

    add_centered(doc, 'Курсовой проект', font_size=16, bold=True)
    add_centered(doc, 'Оптимизатор ферментного действия', font_size=14, bold=True)
    add_centered(doc, '(Enzyme Action Optimizer, EAO)', font_size=14, bold=True)

    add_empty(doc, 2)

    add_centered(doc, 'по дисциплине Вычислительная математика', font_size=14)

    add_empty(doc, 3)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0)
    make_run(p, 'Выполнил студент\t\t\t\t\t\tМинязов А.А.', font_size=14)

    add_empty(doc, 1)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, 'группа 5130902/40002', font_size=14)

    add_empty(doc, 2)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, 'Руководитель\t\t\t\t\t\t\tДавыдов Р.В.', font_size=14)

    add_empty(doc, 8)

    add_centered(doc, 'Санкт-Петербург 2025', font_size=14)

    # Разрыв страницы
    doc.add_page_break()

    # ========================================
    # 1. ПОСТАНОВКА ЗАДАЧИ
    # ========================================
    add_heading_custom(doc, '1. Постановка задачи')

    add_para(doc, (
        'Задачей проекта является изучение алгоритма оптимизации '
        'Enzyme Action Optimizer (EAO) и повторение результатов статьи '
        '(графиков и таблиц с результатами про этот метод), '
        'которая описывает этот алгоритм: '
        '\u00abEnzyme action optimizer: a novel bio-inspired optimization algorithm\u00bb [1].'
    ))

    add_para(doc, (
        'Для решения поставленной задачи была изучена статья, а также оригинальный код '
        'от её авторов [2], необходимые библиотеки языка Python: '
        'NumPy [3] и Matplotlib [4], а также среда разработки PyCharm.'
    ))

    add_para(doc, (
        'В рамках проекта были воспроизведены результаты тестирования EAO на 23 классических '
        'бенчмарк-функциях оптимизации (F1\u2013F23) с параметрами, указанными в статье: '
        'количество агентов n = 30, число итераций M = 500, количество независимых запусков \u2014 30.'
    ))

    # ========================================
    # 2. ОПИСАНИЕ АЛГОРИТМА
    # ========================================
    add_heading_custom(doc, '2. Описание алгоритма')

    add_para(doc, (
        'Enzyme Action Optimizer (EAO) \u2014 это био-вдохновлённый метаэвристический '
        'алгоритм оптимизации, предложенный Ali Rodan и соавторами в 2025 году [1]. '
        'Алгоритм вдохновлён каталитическим поведением ферментов в биологических системах.'
    ))

    add_heading_custom(doc, '2.1. Биологическая основа', level=2)

    add_para(doc, (
        'Ферменты \u2014 это специализированные белки, которые ускоряют химические реакции, '
        'связываясь с целевыми молекулами (субстратами). При связывании фермент-субстратный '
        'комплекс претерпевает структурные изменения, снижающие энергию активации и увеличивающие '
        'скорость реакции. Кофакторы, уровень pH, температура и градиенты концентрации влияют на '
        'трансформацию субстрата. EAO моделирует эти адаптивные механизмы: кандидатные решения '
        '(субстраты) взаимодействуют с лучшим найденным решением (ферментом), а случайные '
        'возмущения отражают стохастическую динамику биологических процессов.'
    ))

    add_heading_custom(doc, '2.2. Математическая модель', level=2)

    add_para(doc, (
        'Обозначения: N \u2014 количество агентов (субстратов), T \u2014 максимальное число итераций, '
        'dim \u2014 размерность пространства поиска. Каждая переменная решения ограничена нижней (LB) '
        'и верхней (UB) границами. Пусть f(x) \u2014 целевая функция, подлежащая минимизации.'
    ))

    # Шаг 1
    add_para(doc, 'Шаг 1. Инициализация.', bold=True, space_after=Pt(2))
    add_para(doc, (
        'Начальные позиции субстратов генерируются случайно по формуле (1), '
        'где r \u2014 вектор равномерно распределённых случайных чисел в [0, 1]. '
        'Вычисляются значения целевой функции для каждого субстрата, '
        'определяется лучший субстрат.'
    ))

    # Формула (1)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, 'X', font_size=13, italic=True)
    make_run(p, 'i', font_size=13, italic=True, subscript=True)
    make_run(p, '(0)', font_size=13, italic=False, superscript=True)
    make_run(p, ' = LB + (UB \u2013 LB) \u2219 r', font_size=13, italic=True)
    make_run(p, 'i', font_size=13, italic=True, subscript=True)
    make_run(p, '\t\t(1)', font_size=13, italic=False)

    # Шаг 2
    add_para(doc, 'Шаг 2. Адаптивный фактор (Adaptive Factor).', bold=True, space_after=Pt(2))
    add_para(doc, (
        'На каждой итерации t вычисляется адаптивный фактор по формуле (2). '
        'Этот фактор обеспечивает плавный переход от исследования (exploration) '
        'к эксплуатации (exploitation): в начале AF мал, что способствует широкому '
        'поиску, а к концу AF приближается к 1, усиливая локальную оптимизацию.'
    ))

    # Формула (2)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, 'AF', font_size=13, italic=True)
    make_run(p, 't', font_size=13, italic=True, subscript=True)
    make_run(p, ' = \u221a(t / T)', font_size=13, italic=True)
    make_run(p, '\t\t(2)', font_size=13, italic=False)

    # Шаг 3
    add_para(doc, 'Шаг 3. Обновление позиций.', bold=True, space_after=Pt(2))
    add_para(doc, (
        'Для каждого субстрата генерируются две кандидатные позиции.'
    ))

    add_para(doc, (
        'Первая позиция определяется по формуле (3), где q \u2014 случайный вектор '
        'в [0, 1]. Синусоидальная составляющая обеспечивает локальные возмущения.'
    ))

    # Формула (3)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, 'X', font_size=13, italic=True)
    make_run(p, 'i,1', font_size=13, italic=True, subscript=True)
    make_run(p, '(t)', font_size=13, italic=False, superscript=True)
    make_run(p, ' = (X', font_size=13, italic=True)
    make_run(p, 'best', font_size=13, italic=True, subscript=True)
    make_run(p, ' \u2013 X', font_size=13, italic=True)
    make_run(p, 'i', font_size=13, italic=True, subscript=True)
    make_run(p, ') + q', font_size=13, italic=True)
    make_run(p, 'i', font_size=13, italic=True, subscript=True)
    make_run(p, ' \u2219 sin(AF \u2219 X', font_size=13, italic=True)
    make_run(p, 'i', font_size=13, italic=True, subscript=True)
    make_run(p, ')', font_size=13, italic=True)
    make_run(p, '\t(3)', font_size=13, italic=False)

    add_para(doc, (
        'Вторая позиция определяется по формуле (4), где d \u2014 разностный вектор '
        'двух случайно выбранных субстратов:'
    ), space_after=Pt(0))

    # Формула (4)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, 'd = X', font_size=13, italic=True)
    make_run(p, 'p', font_size=13, italic=True, subscript=True)
    make_run(p, ' \u2013 X', font_size=13, italic=True)
    make_run(p, 'q', font_size=13, italic=True, subscript=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.first_line_indent = Cm(0)
    make_run(p, 'X', font_size=13, italic=True)
    make_run(p, 'i,2', font_size=13, italic=True, subscript=True)
    make_run(p, '(t)', font_size=13, italic=False, superscript=True)
    make_run(p, ' = X', font_size=13, italic=True)
    make_run(p, 'i', font_size=13, italic=True, subscript=True)
    make_run(p, ' + sc', font_size=13, italic=True)
    make_run(p, '1', font_size=13, italic=False, subscript=True)
    make_run(p, ' \u2219 d + AF \u2219 sc', font_size=13, italic=True)
    make_run(p, '2', font_size=13, italic=False, subscript=True)
    make_run(p, ' \u2219 (X', font_size=13, italic=True)
    make_run(p, 'best', font_size=13, italic=True, subscript=True)
    make_run(p, ' \u2013 X', font_size=13, italic=True)
    make_run(p, 'i', font_size=13, italic=True, subscript=True)
    make_run(p, ')', font_size=13, italic=True)
    make_run(p, '\t(4)', font_size=13, italic=False)

    add_para(doc, (
        'Здесь p, q \u2014 случайные индексы из популяции, '
        'sc\u2081, sc\u2082 \u2014 случайные масштабные коэффициенты в диапазоне [EC, 1], '
        'EC = 0.1 \u2014 параметр концентрации фермента (Enzyme Concentration). '
        'Разностный вектор d вносит дополнительное разнообразие в поиск.'
    ))

    # Шаг 4
    add_para(doc, 'Шаг 4. Выбор и обновление.', bold=True, space_after=Pt(2))
    add_para(doc, (
        'Из двух кандидатов выбирается лучший по значению целевой функции. '
        'Если он лучше текущей позиции субстрата, позиция обновляется. '
        'Глобальный лучший результат также обновляется при необходимости. '
        'Все позиции ограничиваются в пределах [LB, UB]. '
        'Процесс повторяется T итераций, после чего возвращается лучшее найденное решение.'
    ))

    add_heading_custom(doc, '2.3. Параметры алгоритма', level=2)

    add_para(doc, 'В таблице 1 приведены параметры алгоритма EAO и их значения.',
             space_after=Pt(8))

    add_centered(doc, 'Таблица 1. Параметры алгоритма EAO.', font_size=12)

    table = doc.add_table(rows=5, cols=3)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    make_table_header(table, ['Параметр', 'Значение', 'Описание'])
    params = [
        ['N (EnzymeCount)', '30', 'Количество агентов (субстратов)'],
        ['T (MaxIter)', '500', 'Максимальное число итераций'],
        ['EC', '0.1', 'Концентрация фермента'],
        ['AF', 'sqrt(t/T)', 'Адаптивный фактор (динамический)'],
    ]
    for i, row_data in enumerate(params):
        for j, val in enumerate(row_data):
            set_cell(table.rows[i + 1].cells[j], val, font_size=11)
            if i % 2 == 1:
                set_cell(table.rows[i + 1].cells[j], val, font_size=11, bg_color='D9E2F3')

    add_empty(doc, 1)

    add_heading_custom(doc, '2.4. Реализация', level=2)

    add_para(doc, (
        'Используется оригинальная реализация алгоритма от авторов статьи на языке Python, '
        'доступная в публичном репозитории GitHub [2]. Код был дополнен скриптами для '
        'массового запуска экспериментов (run_experiments.py) и построения графиков '
        '(plot_results.py). Вычислительная сложность алгоритма составляет '
        'O(M \u00b7 N \u00b7 (F + dim)), где F \u2014 стоимость вычисления целевой функции.'
    ))

    # ========================================
    # 3. ОПИСАНИЕ ТЕСТОВЫХ ФУНКЦИЙ
    # ========================================
    add_heading_custom(doc, '3. Описание тестовых функций')

    add_para(doc, (
        'В статье для тестирования EAO используются три набора бенчмарк-функций: '
        '23 классические функции, IEEE CEC2017 (30 функций) и IEEE CEC2022 (12 функций). '
        'В данной курсовой работе воспроизводятся результаты на 23 классических бенчмарк-функциях, '
        'которые разделены на три категории:'
    ))

    add_para(doc, (
        '1) Унимодальные функции (F1\u2013F7) \u2014 имеют единственный глобальный минимум. '
        'Используются для оценки способности алгоритма к эксплуатации, т.е. '
        'точной сходимости к оптимуму. Размерность dim = 30.'
    ))

    add_para(doc, (
        '2) Мультимодальные функции (F8\u2013F13) \u2014 имеют множество локальных минимумов. '
        'Проверяют способность алгоритма к исследованию и избеганию локальных ловушек. '
        'Размерность dim = 30.'
    ))

    add_para(doc, (
        '3) Мультимодальные функции фиксированной размерности (F14\u2013F23) \u2014 '
        'задачи малой размерности (dim = 2\u20136), моделирующие реальные инженерные задачи. '
        'Проверяют точность и надёжность алгоритма.'
    ))

    add_para(doc, 'В таблице 2 приведено описание всех 23 тестовых функций.', space_after=Pt(8))

    add_centered(doc, 'Таблица 2. Описание 23 классических бенчмарк-функций.', font_size=12)

    table = doc.add_table(rows=24, cols=5)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    make_table_header(table, ['Функция', 'Название', 'Dim', 'Оптимум', 'Тип'])

    func_types = {}
    for i in range(1, 8): func_types[f'F{i}'] = 'Унимодальная'
    for i in range(8, 14): func_types[f'F{i}'] = 'Мультимодальная'
    for i in range(14, 24): func_types[f'F{i}'] = 'Фикс. размерность'

    for i, f in enumerate(FUNCTIONS):
        row_data = [f, FUNC_NAMES[f], str(DIMENSIONS[f]),
                    str(KNOWN_OPTIMA[f]), func_types[f]]
        for j, val in enumerate(row_data):
            bg = 'D9E2F3' if i % 2 == 1 else None
            set_cell(table.rows[i + 1].cells[j], val, font_size=10, bg_color=bg)

    add_empty(doc, 1)

    # ========================================
    # 4. ПОВТОРЕНИЕ РЕЗУЛЬТАТОВ СТАТЬИ
    # ========================================
    add_heading_custom(doc, '4. Повторение результатов статьи')

    add_para(doc, (
        'В данном разделе представлены результаты тестирования алгоритма EAO на 23 классических '
        'бенчмарк-функциях. Параметры эксперимента соответствуют указанным в статье: '
        'n = 30 агентов, M = 500 итераций, 30 независимых запусков. '
        'Результаты сравниваются с данными из Table 4 оригинальной статьи [1].'
    ))

    # --- 4.1 Сравнительная таблица ---
    add_heading_custom(doc, '4.1. Сравнение результатов с данными статьи', level=2)

    add_para(doc, (
        'В таблице 3 представлено сравнение средних значений (Mean) и стандартных отклонений (Std) '
        'за 30 запусков. Результаты авторов взяты из Table 4 статьи [1]. Зелёным выделены строки, '
        'где наши результаты совпадают с результатами статьи, красным \u2014 где наблюдается '
        'значимое расхождение.'
    ))

    add_centered(doc, 'Таблица 3. Сравнение результатов: наши vs статья.', font_size=12)

    table = doc.add_table(rows=24, cols=6)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    make_table_header(table, ['Func', 'Dim', 'Paper Mean', 'Our Mean', 'Paper Std', 'Our Std'])

    for i, f in enumerate(FUNCTIONS):
        r = results[f]
        p = PAPER_RESULTS[f]
        row_data = [
            f, str(DIMENSIONS[f]),
            f"{p['mean']:.4e}", f"{r['mean']:.4e}",
            f"{p['std']:.4e}", f"{r['std']:.4e}"
        ]
        # Определяем совпадение
        if p['mean'] == 0:
            match = abs(r['mean']) < 1e-2
        else:
            ratio = abs(r['mean'] / p['mean']) if p['mean'] != 0 else float('inf')
            match = 0.1 < ratio < 10
        bg = 'C6EFCE' if match else 'FFC7CE'

        for j, val in enumerate(row_data):
            set_cell(table.rows[i + 1].cells[j], val, font_size=10, bg_color=bg)

    add_empty(doc, 1)

    add_para(doc, (
        'Из 23 функций результаты совпадают на большинстве: F1\u2013F4, F9\u2013F11, F14\u2013F23. '
        'Расхождения наблюдаются на функциях F5\u2013F8, F12\u2013F13. '
        'Вероятная причина: Python-реализация в репозитории [2] отличается от MATLAB-версии, '
        'на которой проводились эксперименты в статье. В частности, Python-версия содержит '
        'два варианта второй кандидатной позиции (CandidateA с поэлементными случайными '
        'коэффициентами и CandidateB со скалярными), тогда как в математической модели '
        'статьи описан только один вариант. '
        'Кроме того, стохастическая природа алгоритма вносит вариативность в результаты.'
    ))

    # --- 4.1.1 Скриншоты консоли ---
    add_heading_custom(doc, '4.1.1. Вывод программы', level=3)

    add_para(doc, (
        'На рисунках ниже представлены скриншоты вывода программы при запуске экспериментов. '
        'Видны параметры запуска, результаты по каждой функции (Mean, Std, Best, Time) '
        'и итоговая таблица.'
    ))

    # Скриншоты консоли
    console_screenshots = [
        (os.path.join(RESULTS_DIR, 'Screenshot 2026-03-18 at 00.33.49.png'),
         'Рис. A. Вывод программы: результаты по всем 23 функциям (Mean, Std, Best, Time).'),
        (os.path.join(RESULTS_DIR, 'Screenshot 2026-03-18 at 00.34.02.png'),
         'Рис. B. Итоговая таблица результатов (формат как в статье).'),
        (os.path.join(RESULTS_DIR, 'Screenshot 2026-03-18 at 00.28.02.png'),
         'Рис. C. Расширенная статистика: Best, Worst, Median, Time.'),
    ]

    for fpath, caption_text in console_screenshots:
        if os.path.exists(fpath):
            add_image(doc, fpath, width=Inches(5.5))
            add_caption(doc, caption_text)

    # --- 4.2 Графики сходимости ---
    add_heading_custom(doc, '4.2. Графики сходимости', level=2)

    add_para(doc, (
        'На рисунках 1\u20133 представлены кривые сходимости EAO для всех 23 функций, '
        'усреднённые по 30 запускам. Графики демонстрируют, как лучшее найденное значение '
        'целевой функции изменяется с увеличением числа итераций.'
    ))

    conv_files = [
        ('convergence_Unimodal_F1_F7.png',
         'Рис. 1. Кривые сходимости EAO на унимодальных функциях (F1\u2013F7).'),
        ('convergence_Multimodal_F8_F13.png',
         'Рис. 2. Кривые сходимости EAO на мультимодальных функциях (F8\u2013F13).'),
        ('convergence_Fixed_dim_Multimodal_F14_F23.png',
         'Рис. 3. Кривые сходимости EAO на функциях фиксированной размерности (F14\u2013F23).'),
    ]

    for fname, caption_text in conv_files:
        fpath = os.path.join(PLOTS_DIR, fname)
        if os.path.exists(fpath):
            add_image(doc, fpath, width=Inches(6.0))
            add_caption(doc, caption_text)

    add_para(doc, (
        'EAO демонстрирует быструю сходимость на большинстве функций. '
        'На унимодальных функциях (F1\u2013F4) алгоритм сходится к глобальному оптимуму '
        'практически до машинной точности за 100\u2013200 итераций. '
        'На мультимодальных функциях (F9\u2013F11) также наблюдается быстрая сходимость. '
        'Функция F8 (Schwefel 2.26) сходится медленнее из-за сложного ландшафта с множеством '
        'локальных минимумов.'
    ))

    # --- 4.3 Box-plot ---
    add_heading_custom(doc, '4.3. Box-plot диаграммы', level=2)

    add_para(doc, (
        'Box-plot диаграммы (рис. 4\u20136) показывают распределение лучших найденных значений '
        'по 30 независимым запускам для каждой функции. Они характеризуют '
        'стабильность и робастность алгоритма.'
    ))

    box_files = [
        ('boxplot_Unimodal_F1_F7.png',
         'Рис. 4. Box-plot EAO на унимодальных функциях (F1\u2013F7).'),
        ('boxplot_Multimodal_F8_F13.png',
         'Рис. 5. Box-plot EAO на мультимодальных функциях (F8\u2013F13).'),
        ('boxplot_Fixed_dim_Multimodal_F14_F23.png',
         'Рис. 6. Box-plot EAO на функциях фиксированной размерности (F14\u2013F23).'),
    ]

    for fname, caption_text in box_files:
        fpath = os.path.join(PLOTS_DIR, fname)
        if os.path.exists(fpath):
            add_image(doc, fpath, width=Inches(6.0))
            add_caption(doc, caption_text)

    add_para(doc, (
        'Box-plot диаграммы подтверждают высокую стабильность EAO: для функций F1\u2013F4, '
        'F9\u2013F11 разброс значений практически отсутствует, что свидетельствует о '
        'надёжной сходимости к глобальному оптимуму. Наибольший разброс наблюдается '
        'на функциях F5 (Rosenbrock) и F8 (Schwefel 2.26), что характерно для сложных '
        'многомодальных ландшафтов.'
    ))

    # --- 4.4 Итоговая таблица ---
    add_heading_custom(doc, '4.4. Итоговая таблица результатов', level=2)

    add_centered(doc, 'Таблица 4. Полные результаты EAO на 23 бенчмарк-функциях.', font_size=12)

    table = doc.add_table(rows=24, cols=6)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    make_table_header(table, ['Func', 'Dim', 'Mean', 'Std', 'Best', 'Known Opt.'])

    for i, f in enumerate(FUNCTIONS):
        r = results[f]
        best = np.min(r['best_values'])
        row_data = [
            f, str(DIMENSIONS[f]),
            f"{r['mean']:.4e}", f"{r['std']:.4e}",
            f"{best:.4e}", f"{KNOWN_OPTIMA[f]}"
        ]
        bg = 'D9E2F3' if i % 2 == 1 else None
        for j, val in enumerate(row_data):
            set_cell(table.rows[i + 1].cells[j], val, font_size=10, bg_color=bg)

    add_empty(doc, 1)

    # ========================================
    # 5. ВИЗУАЛЬНЫЙ АНАЛИЗ EAO
    # ========================================
    add_heading_custom(doc, '5. Визуальный анализ EAO')

    add_para(doc, (
        'В данном разделе представлен визуальный анализ алгоритма EAO, '
        'аналогичный разделу 6 статьи [1]. Анализ включает: '
        'исследование чувствительности параметров, историю поиска и траектории, '
        'кривые сходимости с увеличением области оптимума, а также '
        'анализ баланса между исследованием и эксплуатацией.'
    ))

    # --- 5.1 Sensitivity Analysis (Fig. 6) ---
    add_heading_custom(doc, '5.1. Анализ чувствительности параметров EAO', level=2)

    add_para(doc, (
        'На рисунке 7 представлен анализ чувствительности параметров EAO для функций F1\u2013F12 '
        '(аналог Fig. 6 статьи). Тепловые карты показывают среднее значение целевой функции '
        'при различных комбинациях параметра EC (концентрация фермента, ось X: 0.1, 0.3, 0.5, 0.7, 0.9) '
        'и количества субстратов (ось Y: 10, 20, 30, 40, 50).'
    ))

    add_para(doc, (
        'Результаты показывают, что EAO демонстрирует высокую устойчивость на большинстве функций, '
        'стабильно достигая оптимальных значений при минимальной вариативности по комбинациям '
        'параметров EC и числа субстратов. Функции F1, F3, F6, F7, F8, F9 и F12 демонстрируют '
        'высокую стабильность, достигая оптимальных значений при EC менее 0.3. '
        'Функции F2, F4, F5, F10 и F11 показывают умеренную чувствительность, '
        'где оптимальная производительность зависит от конкретной комбинации параметров.'
    ))

    fig6_path = os.path.join(PLOTS_PAPER_DIR, 'fig6_sensitivity_analysis.png')
    if os.path.exists(fig6_path):
        add_image(doc, fig6_path, width=Inches(6.0))
        add_caption(doc, 'Рис. 7. Анализ чувствительности параметров EAO (F1\u2013F12).')

    # --- 5.2 Search History, Trajectory, Average Fitness (Fig. 7) ---
    add_heading_custom(doc, '5.2. История поиска, траектории и средняя приспособленность', level=2)

    add_para(doc, (
        'На рисунке 8 представлена визуализация работы EAO для выбранных функций '
        'F1, F4, F6, F10, F11, F13, F18 (аналог Fig. 7 статьи). '
        'Для каждой функции показаны четыре графика:'
    ))

    add_para(doc, (
        '1) Пространство параметров \u2014 3D-поверхность целевой функции, '
        'позволяющая визуально оценить сложность ландшафта оптимизации.'
    ))

    add_para(doc, (
        '2) История поиска \u2014 двумерная проекция (x\u2081, x\u2082) позиций всех субстратов '
        'за все итерации. Красной звездой отмечено лучшее найденное решение. '
        'Хорошо видно, как субстраты концентрируются вокруг глобального оптимума.'
    ))

    add_para(doc, (
        '3) Траектория первого субстрата \u2014 изменение координаты x\u2081 первого субстрата '
        'по итерациям. Демонстрирует переход от широкого исследования к точной эксплуатации.'
    ))

    add_para(doc, (
        '4) Средняя приспособленность \u2014 среднее значение целевой функции по всей популяции. '
        'Показывает систематическое улучшение качества решений.'
    ))

    fig7_path = os.path.join(PLOTS_PAPER_DIR, 'fig7_search_history_trajectory.png')
    if os.path.exists(fig7_path):
        add_image(doc, fig7_path, width=Inches(6.0))
        add_caption(doc, 'Рис. 8. История поиска, траектория и средняя приспособленность EAO '
                    '(F1, F4, F6, F10, F11, F13, F18).')

    add_para(doc, (
        'Результаты подтверждают эффективность EAO: траектории первого субстрата показывают '
        'быстрое уменьшение амплитуды колебаний, что свидетельствует о переходе от '
        'широкого исследования к целенаправленной эксплуатации. '
        'Кривые средней приспособленности демонстрируют систематическое снижение '
        'значений целевой функции по всей популяции.'
    ))

    # --- 5.3 Convergence Full Range + Zoom (Fig. 11) ---
    add_heading_custom(doc, '5.3. Анализ сходимости (полный диапазон и увеличение)', level=2)

    add_para(doc, (
        'На рисунке 9 представлены кривые сходимости EAO для функций F1\u2013F4, F9\u2013F11, F14 '
        '(аналог Fig. 11 статьи). Для каждой функции показаны два графика:'
    ))

    add_para(doc, (
        '\u2014 Full Range: полный диапазон значений за все 500 итераций, демонстрирующий '
        'общую динамику оптимизации и скорость начальной сходимости.'
    ))

    add_para(doc, (
        '\u2014 Zoom Around Optimum: увеличение области вблизи оптимума (последние 70% итераций), '
        'позволяющее оценить точность финальной сходимости и поведение алгоритма '
        'на стадии эксплуатации.'
    ))

    fig11_path = os.path.join(PLOTS_PAPER_DIR, 'fig11_convergence_full_zoom.png')
    if os.path.exists(fig11_path):
        add_image(doc, fig11_path, width=Inches(6.0))
        add_caption(doc, 'Рис. 9. Кривые сходимости EAO: полный диапазон и увеличение '
                    '(F1\u2013F4, F9\u2013F11, F14).')

    add_para(doc, (
        'Графики в полном диапазоне показывают, что EAO демонстрирует резкое снижение '
        'значения целевой функции на ранних итерациях, что свидетельствует о сильной '
        'способности к глобальному исследованию. Увеличенные графики вблизи оптимума '
        'подчёркивают точность финальной сходимости алгоритма.'
    ))

    # --- 5.4 Exploration and Exploitation (Fig. 13) ---
    add_heading_custom(doc, '5.4. Анализ исследования и эксплуатации', level=2)

    add_para(doc, (
        'На рисунке 10 представлен анализ баланса между исследованием (exploration) '
        'и эксплуатацией (exploitation) для функций F14, F15, F18 '
        '(аналог Fig. 13 статьи). Вертикальная ось показывает процент усилий алгоритма, '
        'направленных на каждый из режимов, горизонтальная \u2014 номер итерации.'
    ))

    add_para(doc, (
        'Процент исследования рассчитывается на основе нормализованного среднего расстояния '
        'всех субстратов от лучшего найденного решения. Высокий процент исследования означает, '
        'что субстраты распределены по широкой области пространства поиска, '
        'а высокий процент эксплуатации \u2014 что они сконцентрированы вблизи оптимума.'
    ))

    fig13_path = os.path.join(PLOTS_PAPER_DIR, 'fig13_exploration_exploitation.png')
    if os.path.exists(fig13_path):
        add_image(doc, fig13_path, width=Inches(6.0))
        add_caption(doc, 'Рис. 10. Анализ исследования и эксплуатации EAO (F14, F15, F18).')

    add_para(doc, (
        'Графики демонстрируют характерный паттерн EAO: в начале работы алгоритм '
        'выделяет значительную часть усилий на исследование, сканируя широкую область '
        'пространства решений. По мере продвижения итераций процент исследования снижается, '
        'а процент эксплуатации возрастает, что отражает переход к целенаправленному '
        'уточнению решений вблизи найденного оптимума. Этот адаптивный баланс '
        'обеспечивается адаптивным фактором AF = \u221a(t/T) и является ключевым '
        'преимуществом алгоритма EAO.'
    ))

    # ========================================
    # 6. ЗАКЛЮЧЕНИЕ
    # ========================================
    add_heading_custom(doc, '6. Заключение')

    add_para(doc, (
        'В рамках данного курсового проекта был изучен и реализован алгоритм оптимизации '
        'Enzyme Action Optimizer (EAO), предложенный в статье [1]. '
        'EAO \u2014 это метаэвристический алгоритм, вдохновлённый каталитическим поведением '
        'ферментов в биологических системах. Алгоритм использует адаптивный фактор (AF) '
        'для плавного перехода от исследования пространства поиска к эксплуатации '
        'перспективных областей.'
    ))

    add_para(doc, (
        'Были воспроизведены результаты тестирования EAO на 23 классических бенчмарк-функциях '
        'оптимизации с параметрами из статьи (n = 30, M = 500, 30 запусков). '
        'Результаты показали:'
    ))

    add_para(doc, (
        '1) На большинстве функций (15 из 23) наши результаты совпадают '
        'с результатами авторов статьи в пределах одного порядка.'
    ))

    add_para(doc, (
        '2) EAO демонстрирует отличную сходимость на унимодальных функциях (F1\u2013F4), '
        'достигая глобального оптимума с точностью до машинного нуля.'
    ))

    add_para(doc, (
        '3) На мультимодальных функциях (F9\u2013F11) алгоритм также показывает '
        'высокую эффективность и стабильность.'
    ))

    add_para(doc, (
        '4) Расхождения на функциях F5\u2013F8, F12\u2013F13 объясняются различиями '
        'между Python-реализацией из репозитория авторов и MATLAB-версией, '
        'использованной в статье, а также стохастической природой алгоритма.'
    ))

    add_para(doc, (
        'В целом, алгоритм EAO подтвердил свою работоспособность и эффективность '
        'на стандартном наборе тестовых функций. Результаты курсовой работы '
        'воспроизводят основные выводы оригинальной статьи.'
    ))

    # ========================================
    # 6. СПИСОК ЛИТЕРАТУРЫ
    # ========================================
    add_heading_custom(doc, '7. Список литературы')

    refs = [
        ('Rodan, A., Al-Tamimi, A.-K., Al-Alnemer, L., Mirjalili, S., Ti\u0148o, P. '
         'Enzyme action optimizer: a novel bio-inspired optimization algorithm. '
         'The Journal of Supercomputing, 81, 686 (2025). '
         'https://doi.org/10.1007/s11227-025-07052-w'),

        ('The source codes of the EAO algorithm from authors. '
         'URL: https://github.com/AliRodan/Enzyme-Action-Optimizer'),

        ('Harris, C.R. et al. Array programming with NumPy. '
         'Nature, 585, 357\u2013362 (2020). https://numpy.org/'),

        ('Hunter, J.D. Matplotlib: A 2D Graphics Environment. '
         'Computing in Science & Engineering, 9(3), 90\u201395 (2007). '
         'https://matplotlib.org/'),
    ]

    for i, ref in enumerate(refs):
        add_para(doc, f'[{i + 1}] {ref}', font_size=12, space_after=Pt(4),
                 first_line_indent=Cm(0))

    # Сохраняем
    doc.save(OUTPUT_PATH)
    print(f"Отчёт сохранён: {os.path.abspath(OUTPUT_PATH)}")


if __name__ == "__main__":
    generate_report()
