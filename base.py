from pathlib import Path
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
import csv
import io
import json
import os

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#101722;color:#eaf1f9;font:16px/1.6 system-ui}
main{max-width:1120px;margin:auto;padding:40px 24px}header{border-bottom:1px solid #33425b;padding-bottom:24px;margin-bottom:24px}
h1{font-size:clamp(2rem,5vw,3.8rem);line-height:1.04;letter-spacing:-.05em;margin:.3em 0}
h2{line-height:1.2;color:#fff}a{color:#8ce4d0}small,.muted{color:#b4c3d6}
nav,.actions{display:flex;flex-wrap:wrap;gap:14px}section,article{background:#192435;border:1px solid #33425b;border-radius:12px;padding:20px;margin:16px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:16px}
.grid article{margin:0}.scroll{overflow:auto}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:9px;border-bottom:1px solid #34445e}
button,select,input,textarea{font:inherit;padding:8px 12px;border:1px solid #7386a2;border-radius:6px;color:inherit;background:#101722}
button{color:#10221f;background:#8ce4d0;cursor:pointer;font-weight:650}textarea{width:100%;min-height:180px}pre{white-space:pre-wrap;overflow-wrap:anywhere}
img{max-width:100%;height:auto}.pill{color:#8ce4d0;letter-spacing:.11em;text-transform:uppercase;font-size:.8rem}
:focus-visible{outline:3px solid #f1d581;outline-offset:3px}
@media print{body,section,article{background:white;color:#142336}a,h2,.muted,.pill{color:#142336}button,nav,.actions{display:none}main{padding:0}section,article{break-inside:avoid}}
"""

def page(title, subtitle, content):
    return f"""<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title>
<style>{STYLE}</style><main><header><span class="pill">Haitam Khoumri · Portfolio technique</span>
<h1>{escape(title)}</h1><p class="muted">{escape(subtitle)}</p></header>{content}</main></html>"""

def table(headers, rows):
    head = ''.join(f'<th scope="col">{escape(str(value))}</th>' for value in headers)
    body = ''.join('<tr>'+''.join(f'<td>{escape(str(value))}</td>' for value in row)+'</tr>' for row in rows)
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def export(rows, fmt):
    if fmt == 'json':
        return 'application/json', json.dumps(rows, ensure_ascii=False, indent=2)
    stream = io.StringIO()
    if rows:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({key: "'" + val if isinstance(val, str) and val[:1] in ('=', '+', '-', '@', '\t', '\r', '\n') else val
                             for key, val in row.items()})
    return 'text/csv', stream.getvalue()

def serve(app, port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.handle_request(False)

        def do_POST(self):
            self.handle_request(True)

        def handle_request(self, post):
            # Reject cross-origin form submissions and DNS rebinding.
            host = self.headers.get('Host')
            if host not in (f'127.0.0.1:{port}', f'localhost:{port}'):
                self.send_error(403)
                return
            origin = self.headers.get('Origin')
            if post and origin and origin != f'http://{host}':
                self.send_error(403)
                return
            target = urlsplit(self.path)
            params = parse_qs(target.query)
            try:
                if post:
                    size = int(self.headers.get('Content-Length', 0))
                    if not 0 <= size <= 100_000:
                        self.send_error(413)
                        return
                    if self.headers.get_content_type() != 'application/x-www-form-urlencoded':
                        self.send_error(415)
                        return
                    params = parse_qs(self.rfile.read(size).decode(), keep_blank_values=True, max_num_fields=20)
                if target.path == '/health':
                    status, kind, body = 200, 'application/json', '{"status":"ok"}'
                else:
                    status, kind, body = app(target.path, {key: values[-1] for key, values in params.items()}, post)
            except ValueError:
                status, kind, body = 400, 'text/plain', 'Entrée invalide.'
            data = body.encode('utf-8') if isinstance(body, str) else body
            self.send_response(status)
            self.send_header('Content-Type', kind + ('; charset=utf-8' if isinstance(body, str) else ''))
            self.send_header('Content-Length', str(len(data)))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Cache-Control', 'no-store')
            if kind == 'text/csv':
                self.send_header('Content-Disposition', 'attachment; filename="audit.csv"')
            self.end_headers()
            self.wfile.write(data)

    with ThreadingHTTPServer((os.environ.get('BIND_ADDRESS', '127.0.0.1'), port), Handler) as server:
        server.serve_forever()

def route(view, port):
    if '__main__' == view.__module__:
        serve(view, int(os.environ.get('PORT', port)))
