#!/usr/bin/env python3
"""serve.py [port]: the run folder at /, the app's code and data at /kit/. This Mac only. Stop it when done."""
import http.server, json, os, sys
P = os.getcwd(); K = os.path.abspath(os.path.expanduser(json.load(open('panel.json')).get('kit_dir', '.')))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, p):
        p = p.split('?')[0].split('#')[0]; base, p = (K, p[5:]) if p.startswith('/kit/') else (P, p[1:]); f = os.path.abspath(os.path.join(base, p))
        return f if f == base or f.startswith(base + os.sep) else os.path.join(P, 'not-served')
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', int((sys.argv[1:] or ['8791'])[0])), H).serve_forever()
