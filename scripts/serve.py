#!/usr/bin/env python3
"""统一选卡页本地服务：托管 picker.html + 提供 /api/pick 地区筛选 API。

站点与 skill 复用同一页面（templates/picker.html）与同一 API 契约：
  GET /api/pick?province=河北&city=张家口&age=30&maxFee=29&minFlow=&minVoice=&operator=
  -> 调用 skill 的 api_pick.py 管线，把 Province/City 作为上游参数下推接口，
     返回权威地区/年龄硬门槛筛选后的 picker/v1 items 及实际请求参数。

启动（仅绑定 127.0.0.1）：
  python scripts/serve.py --page <picker.html> [--port 8765]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = Path(__file__).resolve().parent
API_PICK = Path('/home/yx/.workbuddy/skills/hao-card-ai-picker/scripts/api_pick.py')
sys.path.insert(0, str(SCRIPTS))
import build_picker  # noqa: E402


def run_pipeline(params: dict) -> dict:
    """调用 skill 的 api_pick.py，返回 picker/v1 片段与实际上游请求参数。"""
    province = (params.get('province') or ['全国'])[0].strip() or '全国'
    city = (params.get('city') or ['全市'])[0].strip() or '全市'
    cmd = [sys.executable, str(API_PICK),
           '--province', province, '--city', city,
           '--max-pages', '2', '--template-size', '3']
    for key, flag in (('age', '--age'), ('maxFee', '--max-fee'),
                      ('minFlow', '--min-flow'), ('minVoice', '--min-voice'),
                      ('operator', '--operator'), ('sources', '--sources')):
        vals = params.get(key)
        if vals and vals[0].strip():
            cmd += [flag, vals[0].strip()]
    with tempfile.TemporaryDirectory(prefix='picker-api-') as td:
        cmd += ['--out-dir', td]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if proc.returncode != 0:
            return {'schema': 'picker/v1', 'items': [], 'error': proc.stderr.strip()[-500:]}
        cand = json.loads((Path(td) / 'candidates.json').read_text(encoding='utf-8'))
    doc = build_picker.build_payload(cand, 'skill', None)
    upstream = []
    for r in cand.get('sourceReports') or []:
        if r.get('requestParams'):
            upstream.append({'source': r['source'], 'areaEvidence': r.get('areaEvidence'),
                             'requestParams': r['requestParams'], 'upstreamFetched': r.get('upstreamFetched'),
                             'candidates': r.get('candidates'), 'errors': r.get('errors')})
    return {
        'schema': 'picker/v1',
        'items': doc['items'],
        'query': cand.get('query') or {},
        'counts': cand.get('counts') or {},
        'cleaningStats': cand.get('cleaningStats') or {},
        'upstreamRequests': upstream,
        'generatedAt': cand.get('generatedAt') or '',
        'sourceNote': f"API 参数实时取数 · {len(doc['items'])} 条候选",
    }


class Handler(BaseHTTPRequestHandler):
    page_path: Path
    allow_api: bool = True

    def log_message(self, fmt, *args):
        sys.stderr.write('[picker-serve] ' + (fmt % args) + '\n')

    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        route = parsed.path
        if route in ('/api/pick', '/api/flowcard/list'):
            if not self.allow_api:
                self._send(403, b'{"error":"api disabled"}', 'application/json; charset=utf-8')
                return
            params = parse_qs(parsed.query)
            try:
                data = run_pipeline(params)
                self._send(200, json.dumps(data, ensure_ascii=False).encode('utf-8'),
                           'application/json; charset=utf-8')
            except Exception as exc:
                self._send(500, json.dumps({'schema': 'picker/v1', 'items': [],
                                            'error': f'{type(exc).__name__}: {exc}'},
                                           ensure_ascii=False).encode('utf-8'),
                           'application/json; charset=utf-8')
            return
        if route in ('/', '/picker.html', '/index.html'):
            if not self.page_path.is_file():
                self._send(404, b'picker page not found', 'text/plain; charset=utf-8')
                return
            self._send(200, self.page_path.read_bytes(), 'text/html; charset=utf-8')
            return
        self._send(404, b'not found', 'text/plain; charset=utf-8')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='统一选卡页 + /api/pick 地区筛选服务')
    ap.add_argument('--page', default=None, help='picker.html 路径（默认自动渲染）')
    ap.add_argument('--port', type=int, default=8765)
    ap.add_argument('--no-api', action='store_true', help='关闭 /api/pick（纯静态演示）')
    args = ap.parse_args(argv)
    page = Path(args.page).expanduser().resolve() if args.page else None
    if page is None:
        out = ROOT / 'docs' / 'h5' / 'picker.html'
        payload = build_picker.build_payload({'candidates': [], 'query': {}}, 'site', None)
        payload['api'] = {'enabled': not args.no_api, 'endpoint': '/api/pick',
                          'note': '地区筛选通过 API 参数 Province/City 下推上游接口'}
        import render
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render.render('picker', payload, title=payload['title'], back_href='../index.html'),
                       encoding='utf-8')
        page = out
    Handler.page_path = page
    Handler.allow_api = not args.no_api
    srv = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    print(f'picker server: http://127.0.0.1:{args.port}/picker.html  (api={not args.no_api})', flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
