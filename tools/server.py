"""Server local pentru teste: ca GitHub Pages, servește /pagina din pagina.html."""
import http.server, os, sys

class H(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        cale = self.path.split('?')[0].split('#')[0]
        if cale != '/' and '.' not in os.path.basename(cale) and os.path.exists('.' + cale + '.html'):
            self.path = cale + '.html' + self.path[len(cale):]
        return super().send_head()
    def send_error(self, code, message=None, explain=None):
        # ca GitHub Pages: orice adresă inexistentă primește 404.html, cu codul 404
        if code == 404 and os.path.exists('404.html'):
            corp = open('404.html', 'rb').read()
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(corp)))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(corp)
            return
        super().send_error(code, message, explain)
    def log_message(self, *a): pass

class Srv(http.server.ThreadingHTTPServer):
    request_queue_size = 128  # implicit 5: testele în paralel pierdeau conexiuni pe Mac


Srv(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 8767), H).serve_forever()
