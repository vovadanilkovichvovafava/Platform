"""Собирает Word-версию трейла из trail.json и .md файлов модулей.

    python3 build-docx.py                 # один файл «ИИ — от идеи к проду.docx»
    python3 build-docx.py --parts <dir>   # ещё и шесть файлов part1..part6.docx (тема + шаг проекта)

Нужен пакет python-docx.
"""
import json, os, re, sys
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Pt

SRC = os.path.dirname(os.path.abspath(__file__))
trail = json.load(open(os.path.join(SRC, 'trail.json'), encoding='utf-8'))
mods = trail['modules']
TYPE = {'practice': 'Практика', 'project': 'Проект'}
INLINE = re.compile(r'(\*\*.+?\*\*|`[^`]+`)')


def add_inline(par, text):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**'):
            par.add_run(part[2:-2]).bold = True
        elif part.startswith('`') and part.endswith('`'):
            par.add_run(part[1:-1]).font.name = 'Courier New'
        else:
            par.add_run(part)


def add_code(doc, lines):
    if 'Source Code' not in [st.name for st in doc.styles]:
        st = doc.styles.add_style('Source Code', WD_STYLE_TYPE.PARAGRAPH)
        st.font.name = 'Courier New'
        st.font.size = Pt(10)
    p = doc.add_paragraph(style='Source Code')
    for k, ln in enumerate(lines):
        r = p.add_run(ln)
        r.font.name = 'Courier New'
        r.font.size = Pt(10)
        if k < len(lines) - 1:
            r.add_break()


def split_row(line):
    line = line.strip()
    if line.startswith('|'):
        line = line[1:]
    if line.endswith('|'):
        line = line[:-1]
    return [c.strip() for c in line.split('|')]


def add_table(doc, rows):
    header, body = rows[0], rows[2:]
    t = doc.add_table(rows=1 + len(body), cols=len(header))
    t.style = 'Table Grid'
    for j, c in enumerate(header):
        t.rows[0].cells[j].paragraphs[0].add_run(c.replace('**', '')).bold = True
    for i, row in enumerate(body, 1):
        for j in range(len(header)):
            add_inline(t.rows[i].cells[j].paragraphs[0], row[j] if j < len(row) else '')
    doc.add_paragraph()


def render_md(doc, text):
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('```'):
            j = i + 1
            buf = []
            while j < len(lines) and not lines[j].startswith('```'):
                buf.append(lines[j])
                j += 1
            add_code(doc, buf)
            i = j + 1
            continue
        if ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append(split_row(lines[i]))
                i += 1
            add_table(doc, rows)
            continue
        m = re.match(r'^(#{1,4}) (.+)$', ln)
        if m:
            doc.add_heading(m.group(2).strip(), level=len(m.group(1)))
        elif re.match(r'^- (.+)$', ln):
            add_inline(doc.add_paragraph(style='List Bullet'), ln[2:])
        elif ln.strip():
            # numbered items keep their typed number: Word numbering would not restart per list
            add_inline(doc.add_paragraph(), ln)
        i += 1


def new_doc():
    doc = Document()
    doc.styles['Normal'].font.name = 'Arial'
    doc.styles['Normal'].font.size = Pt(11)
    return doc


def add_module(doc, m):
    doc.add_heading(m['title'], level=1)
    doc.add_paragraph().add_run(f"{TYPE[m['type']]} · {m['duration']} · {m['points']} XP").italic = True
    doc.add_paragraph(m['description'])
    render_md(doc, open(os.path.join(SRC, m['file']), encoding='utf-8').read())


doc = new_doc()
doc.add_heading('Трейл «' + trail['title'] + '»', level=0)
doc.add_paragraph().add_run(trail['subtitle']).bold = True
doc.add_paragraph(trail['description'])
doc.add_heading('Карта трейла', level=1)
rows = [['Часть', 'Урок и учебное задание', 'Шаг проекта'], ['---', '---', '---']]
for i in range(len(mods) // 2):
    rows.append([str(i + 1), mods[i * 2]['title'], mods[i * 2 + 1]['title']])
add_table(doc, rows)
for m in mods:
    doc.add_page_break()
    add_module(doc, m)
out = os.path.join(SRC, 'ИИ — от идеи к проду.docx')
doc.save(out)
print(out)

if '--parts' in sys.argv:
    parts_dir = sys.argv[sys.argv.index('--parts') + 1]
    os.makedirs(parts_dir, exist_ok=True)
    for part in range(len(mods) // 2):
        doc = new_doc()
        for m in mods[part * 2: part * 2 + 2]:
            add_module(doc, m)
        path = os.path.join(parts_dir, f'part{part + 1}.docx')
        doc.save(path)
        print(path)
