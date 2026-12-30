#!/usr/bin/env python3
"""零依赖结构化数据 → HTML 模板渲染器。

分层契约：
  - AI / Skill 只输出结构化 JSON（cards/v1、faqs/v1、entries/v1、compliance/v1）；
  - HTML 结构、样式与交互全部由 templates/ 固定；
  - Markdown / README 保持标准语义，不承载任何特效。

用法：
  python scripts/render.py <template> <data.json> <output.html> [--title 标题] [--back ../index.html]

模板占位符（纯字符串替换，不使用正则，避免与数据中的花括号冲突）：
  {{TITLE}}      页面标题
  {{SCHEMA}}     数据契约名（取自 data.schema）
  {{DATA_JSON}}  安全序列化的结构化 JSON（可直接嵌入 <script>）
  {{BACK_HREF}}  返回站点首页的相对链接
  {{GENERATED}}  生成标记（默认空，保证产物可复现）
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / 'templates'

DEFAULT_TITLES = {
    'faqs/v1': '办卡必看 FAQ · 号卡同创助手',
    'cards/v1': '选号助手结果 · 号卡同创助手',
    'entries/v1': '办理与代理入口 · 号卡同创助手',
    'compliance/v1': '合规审核结果 · 号卡同创助手',
}


def safe_json(data):
    """序列化为可安全嵌入 <script> 的 JSON，阻断 </script> 与行分隔符注入。"""
    text = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    return (text.replace('<', '\\u003c')
                .replace('>', '\\u003e')
                .replace('&', '\\u0026')
                .replace('\u2028', '\\u2028')
                .replace('\u2029', '\\u2029'))


def render(template, data, title=None, back_href='../index.html', generated=''):
    """用结构化数据渲染指定模板，返回完整 HTML 字符串。"""
    name = template if template.endswith('.html') else template + '.html'
    tpl_path = TEMPLATES / name
    if not tpl_path.is_file():
        raise FileNotFoundError(f'模板不存在：{tpl_path}')
    tpl = tpl_path.read_text(encoding='utf-8')
    schema = data.get('schema', '') if isinstance(data, dict) else ''
    page_title = title or DEFAULT_TITLES.get(schema, '号卡同创助手')
    values = {
        '{{TITLE}}': page_title,
        '{{SCHEMA}}': schema,
        '{{DATA_JSON}}': safe_json(data),
        '{{BACK_HREF}}': back_href,
        '{{GENERATED}}': generated,
    }
    for key, value in values.items():
        tpl = tpl.replace(key, value)
    return tpl


def main(argv=None):
    ap = argparse.ArgumentParser(description='结构化 JSON → HTML 模板渲染')
    ap.add_argument('template', help='模板名（如 faq 或 faq.html）')
    ap.add_argument('data', help='结构化 JSON 文件路径')
    ap.add_argument('output', help='输出 HTML 文件路径')
    ap.add_argument('--title', default=None, help='页面标题（默认按 schema 推断）')
    ap.add_argument('--back', default='../index.html', help='返回首页的相对链接')
    args = ap.parse_args(argv)

    data = json.loads(Path(args.data).read_text(encoding='utf-8'))
    html = render(args.template, data, title=args.title, back_href=args.back)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')
    print(f'rendered {args.template} ({data.get("schema", "unknown")}) -> {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
