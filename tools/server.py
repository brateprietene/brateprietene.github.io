"""Server local pentru teste: ca GitHub Pages, servește /pagina din pagina.html."""
import http.server, os, sys

class H(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        cale = self.path.split('?')[0].split('#')[0]
        if cale != '/' and '.' not in os.path.basename(cale) and os.path.exists('.' + cale + '.html'):
            self.path = cale + '.html' + self.path[len(cale):]
        return super().send_head()
    def log_message(self, *a): pass

http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 8767), H).serve_forever()
