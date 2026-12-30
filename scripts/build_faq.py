#!/usr/bin/env python3
"""FAQ 单一真源生成器。

真源：docs/h5/flowcard.html 中的 const FAQ_DATA = {...}（faqs/v1）
产物：
  - skills/haoka-knowledge/references/faq.md   # 给 AI 读的结构化知识文档
  - skills/haoka-knowledge/references/faq.json # 给脚本/模板消费的结构化数据
  - docs/h5/faq.html                           # 给人看的交互演示页（模板渲染）

用法：
  python scripts/build_faq.py            # 生成三份产物
  python scripts/build_faq.py --check    # 只校验产物与真源一致，不写文件
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render as renderer  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'docs/h5/flowcard.html'
REF_MD = ROOT / 'skills/haoka-knowledge/references/faq.md'
REF_JSON = ROOT / 'skills/haoka-knowledge/references/faq.json'
OUT_HTML = ROOT / 'docs/h5/faq.html'


def load_faq_data():
    text = SOURCE.read_text(encoding='utf-8')
    m = re.search(r'const FAQ_DATA = (\{.*?\});\s*\n', text, re.S)
    if not m:
        raise RuntimeError(f'未在 {SOURCE} 找到 FAQ_DATA')
    data = json.loads(m.group(1))
    if data.get('schema') != 'faqs/v1':
        raise RuntimeError('FAQ_DATA schema 不是 faqs/v1')
    return data


def indent_answer(answer):
    # 用空行分段而非行尾双空格硬换行，避免生成文档出现 trailing whitespace
    return '\n\n'.join(line.strip() for line in str(answer).strip().splitlines() if line.strip())


def build_md(data):
    segments = data.get('segments', [])
    lines = [
        '# 办卡必看 FAQ 知识文档',
        '',
        '> 结构化契约：`faqs/v1` · 单一真源：`docs/h5/flowcard.html` 中的 `FAQ_DATA` · 生成脚本：`scripts/build_faq.py`。',
        '> 本文件给 AI 读取；给人看的交互演示页是 `docs/h5/faq.html`（由 `scripts/render.py` 模板渲染）。',
        '',
        '## 概览',
        '',
        '| 分段 | 来源 | 分组数 | 条数 |',
        '| --- | --- | ---: | ---: |',
    ]
    total = 0
    for seg in segments:
        count = sum(len(g.get('items', [])) for g in seg.get('groups', []))
        total += count
        lines.append(f"| {seg['label']} | `{seg.get('source', '')}` | {len(seg.get('groups', []))} | {count} |")
    lines += [f'| **合计** | — | — | **{total}** |', '']

    for seg in segments:
        lines += [f"## {seg['label']}", '']
        for group in seg.get('groups', []):
            items = group.get('items', [])
            lines += [f"### {group['label']}（{len(items)} 条）", '']
            for item in items:
                lines.append(f"#### {item['id']} · {item['question']}")
                lines.append('')
                lines.append(indent_answer(item['answer']))
                lines.append('')
                src_line = f"> 来源：`{item.get('source', '')}` · ID `{item.get('id', '')}`"
                url = item.get('sourceUrl')
                if url:
                    src_line += f" · [查看原始问题]({url})"
                lines += [src_line, '']
    return '\n'.join(lines).rstrip() + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description='FAQ 单一真源生成器')
    ap.add_argument('--check', action='store_true', help='只校验产物与真源一致')
    args = ap.parse_args(argv)

    data = load_faq_data()
    items = [it for seg in data['segments'] for g in seg['groups'] for it in g['items']]
    products = {
        REF_MD: build_md(data),
        REF_JSON: json.dumps(data, ensure_ascii=False, indent=2) + '\n',
        OUT_HTML: renderer.render('faq.html', data, back_href='../index.html'),
    }
    if args.check:
        for path, expected in products.items():
            if not path.exists() or path.read_text(encoding='utf-8') != expected:
                print(f'MISMATCH: {path}')
                return 1
        print(f'FAQ 产物一致：{len(items)} 条 / {len(products)} 个产物')
        return 0
    for path, content in products.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
        print(f'generated {path.relative_to(ROOT)}')
    print(f'FAQ 生成完成：{len(items)} 条（faq.md + faq.json + faq.html）')
    return 0


if __name__ == '__main__':
    sys.exit(main())
