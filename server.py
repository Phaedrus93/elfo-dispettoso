"""Mini server locale per Elfo Pasticcio.

Serve la cartella del sito su http://localhost:8000 e permette alla pagina di
salvare i testi dei biglietti direttamente in biglietti.txt (nessun selettore file).
Ascolta solo su questo computer (127.0.0.1) e scrive solo biglietti.txt.

Avvio: doppio clic su avvia.bat  (oppure: python server.py [--no-browser])
"""
import http.server
import os
import sys
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
NOTES = 'biglietti.txt'
MAX_BYTES = 1_000_000
PORTS = list(range(8000, 8011))


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def _reply(self, code, body=b'', ctype='text/plain; charset=utf-8'):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def _origin_ok(self):
        origin = self.headers.get('Origin')
        if not origin:
            return True
        return origin.split('://', 1)[-1].split(':')[0] in ('localhost', '127.0.0.1')

    def do_GET(self):
        if self.path.split('?')[0] == '/__salva':
            return self._reply(200, b'ok')
        return super().do_GET()

    def do_PUT(self):
        if self.path.split('?')[0] != '/' + NOTES:
            return self._reply(404, b'solo biglietti.txt')
        if not self._origin_ok():
            return self._reply(403, b'origine non consentita')
        try:
            n = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            return self._reply(400, b'lunghezza non valida')
        if n <= 0 or n > MAX_BYTES:
            return self._reply(413, b'dimensione non valida')
        data = self.rfile.read(n)
        try:
            data.decode('utf-8')
        except UnicodeDecodeError:
            return self._reply(400, b'serve UTF-8')
        tmp = NOTES + '.tmp'
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, NOTES)
        return self._reply(200, b'ok')

    def log_message(self, *args):
        pass


def main():
    server = None
    for port in PORTS:
        try:
            server = http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler)
            break
        except OSError:
            continue
    if server is None:
        print('Nessuna porta libera tra 8000 e 8010.')
        sys.exit(1)
    url = 'http://localhost:%d/index.html' % server.server_address[1]
    print('Elfo Pasticcio attivo su ' + url)
    print('Lascia questa finestra aperta mentre correggi i biglietti. Chiudila per spegnere.')
    if '--no-browser' not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
