#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit a Chinese report/docx against pyramid-writing rules.

Usage:
  python audit_docx.py report.docx
  python audit_docx.py report.docx --titles
  python audit_docx.py report.docx --metrics
  python audit_docx.py report.docx --toc
"""

import argparse
import re
import sys

try:
    from docx import Document
except ImportError:
    sys.exit("python-docx is required: pip install python-docx")

PUNCT = set('、，。；：""\'\'“”‘’？！（）()《》〈〉【】[]')
SENTENCE_WORDS = ('如何', '是否', '为什么', '什么样', '怎么办', '是什么', '有哪些', '能不能', '扛得住')


def style_level(p):
    name = (p.style.name or '').lower()
    if 'heading 1' in name or '标题 1' in name:
        return 1
    if 'heading 2' in name or '标题 2' in name:
        return 2
    if 'heading 3' in name or '标题 3' in name:
        return 3
    return 0


def number(t):
    m = re.match(r'^(\d+(?:\.\d+)*)\s', t.strip())
    return m.group(1) if m else None


def title_body(t):
    t = t.strip()
    m = re.match(r'^(\d+(?:\.\d+)*)\s+', t)
    return t[m.end():] if m else t


def is_body(p):
    name = (p.style.name or '').lower()
    if not ('body text' in name or 'first paragraph' in name):
        return False
    t = p.text.strip()
    if not t:
        return False
    # 排除表题、图题、图注
    if re.match(r'^(表|图)\s*\d+[-–—]\d+', t):
        return False
    if t.startswith('注：') or t.startswith('注:'):
        return False
    return True


def collect(doc):
    ps = doc.paragraphs
    heads = [(i, style_level(p), p.text.strip()) for i, p in enumerate(ps) if style_level(p)]
    rows = []
    for k, (i, lv, t) in enumerate(heads):
        if lv != 3:
            continue
        n = number(t)
        if not n or n.count('.') != 2:
            continue
        end = len(ps)
        for j, lv2, _ in heads[k + 1:]:
            if lv2 in (1, 2, 3):
                end = j
                break
        body = [ps[j] for j in range(i + 1, end) if is_body(ps[j])]
        rows.append({
            'num': n,
            'title': title_body(t),
            'chars': sum(len(p.text.strip()) for p in body),
            'paras': len(body),
        })
    return rows


def audit_metrics(rows, min_chars=800, min_paras=3, max_paras=6):
    bad = []
    for r in rows:
        flags = []
        if r['chars'] < min_chars:
            flags.append('字数不足')
        if r['paras'] < min_paras:
            flags.append('段落不足')
        if r['paras'] > max_paras:
            flags.append('段落过多')
        if flags:
            bad.append((r, flags))
    print(f"三级标题：{len(rows)}")
    print(f"字数 < {min_chars}：{sum(1 for r in rows if r['chars'] < min_chars)}")
    print(f"段落 < {min_paras}：{sum(1 for r in rows if r['paras'] < min_paras)}")
    print(f"段落 > {max_paras}：{sum(1 for r in rows if r['paras'] > max_paras)}")
    if bad:
        print("\n不达标清单：")
        for r, flags in bad:
            print(f"  {r['num']} {r['title']} | {r['chars']} 字 | {r['paras']} 段 | {'、'.join(flags)}")


def audit_titles(rows):
    bad = []
    for r in rows:
        t = r['title']
        flags = []
        if any(c in PUNCT for c in t):
            flags.append('含标点')
        if any(w in t for w in SENTENCE_WORDS):
            flags.append('句子式')
        if len(t) <= 2:
            flags.append('过短')
        if flags:
            bad.append((r, flags))
    print(f"标题：{len(rows)}")
    print(f"格式异常：{len(bad)}")
    for r, flags in bad:
        print(f"  {r['num']} {r['title']} | {'、'.join(flags)}")

    groups = {}
    for r in rows:
        groups.setdefault(r['num'].rsplit('.', 1)[0], []).append(len(r['title']))
    spread = []
    for g, lens in groups.items():
        if len(lens) >= 2 and max(lens) - min(lens) > 3:
            spread.append((g, lens))
    print(f"\n组内字数差 > 3：{len(spread)}")
    for g, lens in spread:
        print(f"  {g}：{lens}")


def audit_toc(doc):
    def clean(s):
        s = s.replace('\t', ' ')
        s = re.sub(r'\s*[.．·]{2,}\s*[\divxlcdm]+$', '', s)
        s = re.sub(r'\s+[\divxlcdm]+$', '', s)
        return s.strip()

    body = [(style_level(p), p.text.strip()) for p in doc.paragraphs if style_level(p) and p.text.strip() != '目录']
    toc = [(p.style.name, clean(p.text)) for p in doc.paragraphs
           if (p.style.name or '').lower().startswith('toc') and p.text.strip()]
    print(f"正文标题：{len(body)}；目录条目：{len(toc)}")
    ok = len(body) == len(toc)
    for i, ((bl, bt), (ts, tt)) in enumerate(zip(body, toc)):
        if bt != tt:
            ok = False
            print(f"  差异 {i}: {bl} {bt!r} | {ts} {tt!r}")
    print("逐条一致：" + ("是" if ok else "否"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('docx')
    ap.add_argument('--titles', action='store_true')
    ap.add_argument('--metrics', action='store_true')
    ap.add_argument('--toc', action='store_true')
    args = ap.parse_args()

    doc = Document(args.docx)
    rows = collect(doc)

    if args.titles:
        audit_titles(rows)
    elif args.metrics:
        audit_metrics(rows)
    elif args.toc:
        audit_toc(doc)
    else:
        audit_metrics(rows)
        print()
        audit_titles(rows)
        print()
        audit_toc(doc)


if __name__ == '__main__':
    main()
