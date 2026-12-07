# A stand-in for Caddy and the gate: serves a built site, adds X-Reader on
# /staff/ pages, and can answer them with a redirect to sign-in.
import http.server, sys, os, functools
MODE = {'reader': 'person', 'redirect': False}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith('/__mode/'):
            _, _, k, v = self.path.split('/', 3)
            MODE[k] = (v == 'true') if k == 'redirect' else v
            self.send_response(204); self.end_headers(); return
        if self.path.startswith('/staff') and MODE['redirect']:
            self.send_response(302); self.send_header('Location', '/login-stand-in/'); self.end_headers(); return
        return super().do_GET()
    def end_headers(self):
        if self.path.startswith('/staff'):
            # As the gate does: no-cache, so every visit asks the gate again.
            self.send_header('Cache-Control', 'private, no-cache')
            if MODE['reader']:
                self.send_header('X-Reader', MODE['reader'])
        super().end_headers()
root = sys.argv[1]
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[2])), functools.partial(H, directory=root)).serve_forever()
