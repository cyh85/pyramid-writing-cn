# 金字塔写作 · 中文社科论文

一个面向中文社科论文、结项报告、政策专报的写作技能包。它不生成“看起来像论文”的文字，而是把写作拆成可验收的结构、标题、材料与终验流程。

## 解决什么问题

- 章节层级混乱，标题像句子、像单词、长短不齐。
- 每节只有两三段，论证单元不完整。
- 材料没有出处，数字对不上，文献表与正文脱节。
- 每改一处就复制一个版本，交付目录堆满过程稿。
- 执行者自由发挥，写完不知道是否达标。

## 核心规则

- 层级：章、节、条、款、项。
- 每章 ≥3 节，每节 ≥3 条，每条 ≥800 字、3–6 段。
- 标题是名词性词组，无标点、无主语、组内字数向中位数靠拢。
- 材料优先本地 Zotero，有出处、数字可追溯；新增文献同步参考文献表。
- 执行与监工分离，一批一验收，目录为主轴。

## 安装

把整个目录放进对应工具的 skills 目录：

```text
# Claude Code
~/.claude/skills/pyramid-writing-cn/

# Codex
~/.codex/skills/pyramid-writing-cn/

# OpenCode
~/.config/opencode/skills/pyramid-writing-cn/
```

目录结构：

```text
pyramid-writing-cn/
├── SKILL.md
├── references/
│   ├── structure.md
│   ├── titles.md
│   ├── evidence.md
│   ├── workflow.md
│   └── qa-checklist.md
├── scripts/
│   └── audit_docx.py
└── examples/
    ├── good_titles.md
    └── bad_titles.md
```

## 使用

触发词：金字塔写作、写论文、改论文、报告结构、标题、目录、扩写、压段、Zotero 写作、结项报告。

检查一份 docx：

```bash
python scripts/audit_docx.py "报告.docx"
python scripts/audit_docx.py "报告.docx" --titles
python scripts/audit_docx.py "报告.docx" --metrics
python scripts/audit_docx.py "报告.docx" --toc
```

依赖：

```bash
pip install python-docx
```

## 口径

- 字数：字符数（不计空格），不含标题、表题、图题、图注。
- 段落：正文段落（First Paragraph / Body Text），不含标题、题注、空段。
- 并列结构：同一维度、同一层级、不少于三项。
- 悬空引用：正文有作者-年份，文献表无条目。
- 孤立条目：文献表有条目，正文无引用。

## 许可

MIT License. 见 `LICENSE`。
