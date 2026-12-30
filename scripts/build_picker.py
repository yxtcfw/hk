#!/usr/bin/env python3
"""把 skill 的 candidates.json 转成统一 picker/v1 数据，并复用 render.py + templates/picker.html 渲染。

站点与 skill 复用同一页面（templates/picker.html）：
  - 站点模式（--mode site）：内嵌站点真源信息 + 数据快照，供访客人工交互筛选；
  - skill 模式（--mode skill）：由 api_pick.py 的实时候选生成，同样渲染 picker.html。

用法：
  python scripts/build_picker.py <candidates.json> <output.html> [--mode skill|site] [--title 标题] [--back 链接]
  python scripts/build_picker.py <candidates.json> --data-only <picker.json>
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AVATAR = ROOT / 'avatars' / 'expert.png'
AREA_DATA = Path('/home/yx/.workbuddy/skills/hao-card-ai-picker/scripts/area_data.json')
APPLY_URL = 'https://hk.yxtcfw.cn/h5/flowcard.html'

SITE = {
    'home': 'https://hk.yxtcfw.cn/',
    'apply': APPLY_URL,
    'faq': 'https://hk.yxtcfw.cn/h5/faq.html',
    'agent': 'https://haoka.lot-ml.com/plugregper.html?agentid=1541491',
    'platforms': [
        {'label': '172号卡', 'url': 'https://hk.yxtcfw.cn/h5/flowcard.html'},
        {'label': '翼卡云', 'url': 'https://hk.yxtcfw.cn/h5/haoka87.html'},
        {'label': '号易', 'url': 'https://hk.yxtcfw.cn/h5/haomifi.html'},
        {'label': '共创号卡', 'url': 'https://hk.yxtcfw.cn/h5/kakatx.html'},
        {'label': '卡业联盟', 'url': 'https://hk.yxtcfw.cn/h5/lm3.html'},
        {'label': '浩卡联盟', 'url': 'https://hk.yxtcfw.cn/h5/xv1.html'},
    ],
}
EXPERT = {
    'name': '号卡领航员',
    'nameEn': 'Card Pilot',
    'profession': '流量卡选号与合规推广顾问',
    'summary': '号卡同创助手汇集多家正规办卡平台与套餐参数，提供流量卡推荐、资费口径核对与官方办理入口；'
               '同时为零基础代理准备注册与推广教程。本页数据来自实时接口，可直接按地区、年龄、月租、流量、通话人工交互筛选。',
    'tags': ['六大平台入口', '资质合规审核', '51 条办卡 FAQ', '代理推广教程', '结构化输出'],
}


def _split(v) -> list:
    if isinstance(v, list):
        return [str(x) for x in v if x]
    if isinstance(v, str) and v:
        return [x for x in v.split('|') if x]
    return []


def load_areas() -> list:
    """产出 [short, full, cities_list, aliases_list]，与前端 syncCities/alias_map 对齐。"""
    if AREA_DATA.is_file():
        data = json.loads(AREA_DATA.read_text(encoding='utf-8'))
        if isinstance(data, list):
            rows = data
        elif isinstance(data, dict):
            rows = data.get('provinces') or data.get('rows') or []
        else:
            rows = []
        out = []
        for r in rows:
            if isinstance(r, dict):
                out.append([r.get('short') or r.get('name'), r.get('full'),
                            _split(r.get('cities')) or ['全市'], _split(r.get('aliases'))])
            elif isinstance(r, (list, tuple)) and len(r) >= 3:
                short, full = str(r[0]), str(r[1])
                cities = _split(r[2]) or ['全市']
                aliases = _split(r[3]) if len(r) > 3 else []
                out.append([short, full, cities, aliases])
        if out:
            return out
    return []


def alias_map(areas: list) -> dict:
    out = {}
    for row in areas:
        names = set()
        for v in (row[0], row[1], *(row[3] if len(row) > 3 and isinstance(row[3], list) else [])):
            if v:
                names.add(str(v))
        for name in names:
            out[name] = sorted(names)
    return out


def build_item(c: dict) -> dict:
    raw = c.get('raw') if isinstance(c.get('raw'), dict) else {}
    gate = {
        'areaText': c.get('areaText') or '',
        'allowText': ' '.join(str(raw.get(k) or '') for k in ('words', 'keywords', 'regionText')),
        'denyText': ' '.join(str(raw.get(k) or '') for k in
                            ('not_deliver_goods', 'forbiddenArea', 'restrictedArea', 'areaLabel')),
        'forbiddenText': str(raw.get('noCitys') or ''),
        'shipAreas': raw.get('shipAreas') if isinstance(raw.get('shipAreas'), list) else [],
    }
    checks = []
    for k in ('firstChargeChannel', 'contractPeriod', 'packageContract', 'isPhotos', 'isSelectNum'):
        v = raw.get(k)
        if v:
            checks.append(f'{k}:{v}')
    return {
        'id': c.get('id', ''),
        'title': c.get('title') or '',
        'source': c.get('source') or '',
        'sourceName': c.get('sourceName') or '',
        'monthlyFee': c.get('monthlyFee'),
        'generalFlow': c.get('generalFlow'),
        'voiceMinutes': c.get('voiceMinutes'),
        'operator': c.get('operator') or '',
        'ageMin': c.get('ageMin'),
        'ageMax': c.get('ageMax'),
        'areaText': c.get('areaText') or '',
        'areaKind': c.get('areaKind') or '',
        'url': c.get('url') or APPLY_URL,
        'mainPush': bool(c.get('_mainPush')),
        'mainPushLevel': c.get('_mainPushLevel', 0),
        'applySuccess': c.get('_applySuccess'),
        'valueScore': c.get('valueScore'),
        'infoScore': c.get('infoScore'),
        'verdict': '',
        'checks': checks[:4],
        'gate': gate,
    }


def build_payload(candidates_doc: dict, mode: str, title: str | None) -> dict:
    items = [build_item(c) for c in (candidates_doc.get('candidates') or []) if isinstance(c, dict)]
    areas = load_areas()
    avatar = ''
    if AVATAR.is_file():
        avatar = 'data:image/png;base64,' + base64.b64encode(AVATAR.read_bytes()).decode('ascii')
    expert = dict(EXPERT, avatar=avatar)
    q = candidates_doc.get('query') or {}
    return {
        'schema': 'picker/v1',
        'mode': mode,
        'title': title or ('号卡领航员 · 交互式选卡（站点）' if mode == 'site' else '号卡领航员 · 交互式选卡结果'),
        'expert': expert,
        'site': SITE,
        'query': q,
        'areas': areas,
        'hardGateConfig': {'aliases': alias_map(areas)},
        'sourceNote': ('站点数据快照（可交互筛选）' if mode == 'site'
                       else f"Skill 实时取数 · {len(items)} 条候选"),
        'hardHint': '地区与年龄为硬门槛不降级，其余条件默认软降权（可切换严格过滤）',
        'items': items,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='candidates.json -> picker/v1 -> 统一 picker.html')
    ap.add_argument('candidates', help='skill 输出 candidates.json')
    ap.add_argument('output', nargs='?', help='输出 HTML 路径')
    ap.add_argument('--mode', choices=('site', 'skill'), default='skill')
    ap.add_argument('--title', default=None)
    ap.add_argument('--back', default='https://hk.yxtcfw.cn/')
    ap.add_argument('--data-only', default=None, help='只输出 picker/v1 JSON，不渲染 HTML')
    ap.add_argument('--api', default='/api/pick', help='地区筛选 API 端点，空串表示关闭')
    args = ap.parse_args(argv)

    doc = json.loads(Path(args.candidates).read_text(encoding='utf-8'))
    payload = build_payload(doc, args.mode, args.title)
    payload['api'] = {
        'enabled': bool(args.api),
        'endpoint': args.api,
        'note': '地区(省/市)筛选通过 API 参数 Province/City 下推上游接口实时取数',
    }
    if args.data_only:
        out = Path(args.data_only)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'picker/v1 data -> {out} ({len(payload["items"])} items)')
        return 0
    if not args.output:
        raise SystemExit('请提供 output 路径，或使用 --data-only')
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import render
    html = render.render('picker', payload, title=payload['title'], back_href=args.back)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')
    print(f'picker.html({args.mode}) -> {out} ({len(payload["items"])} items)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
