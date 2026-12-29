#!/usr/bin/env python3
"""Local dev server for paniniyam with SCL proxy support."""
import http.server, urllib.request, urllib.parse, os, sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
DIR = os.path.dirname(os.path.abspath(__file__))

SCL_BASE = 'https://samsaadhanii.org/cgi-bin/scl'
SCL_TOOLS = {
    'sandhi_splitter': '/MT/prog/sandhi_splitter/sandhi_splitter.cgi',
    'morph': '/MT/prog/morph/morph.cgi',
    'sandhi_join': '/sandhi/sandhi.cgi',
    'noun_gen': '/skt_gen/noun/noun_gen.cgi',
    'verb_gen': '/skt_gen/verb/verb_gen.cgi',
}

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=DIR, **kw)

    def do_GET(self):
        if self.path.startswith('/api/scl?'):
            self._proxy_scl()
        else:
            super().do_GET()

    def _proxy_scl(self):
        qs = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(qs)
        tool = params.get('tool', [''])[0]
        if tool not in SCL_TOOLS:
            self.send_error(400, f'Unknown tool: {tool}')
            return
        # Build POST body (exclude 'tool' param)
        post_params = {k: v[0] for k, v in params.items() if k != 'tool'}
        data = urllib.parse.urlencode(post_params).encode('utf-8')
        url = SCL_BASE + SCL_TOOLS[tool]
        try:
            req = urllib.request.Request(url, data=data, method='POST')
            req.add_header('Content-Type', 'application/x-www-form-urlencoded')
            with urllib.request.urlopen(req, timeout=15) as resp:
                body = resp.read()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(body)
        except Exception as e:
            self.send_error(502, str(e))

print(f'Serving paniniyam at http://localhost:{PORT}')
print(f'SCL proxy active at /api/scl')
http.server.HTTPServer(('', PORT), Handler).serve_forever()
