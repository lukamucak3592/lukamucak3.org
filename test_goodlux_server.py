import importlib.util
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen

spec = importlib.util.spec_from_file_location('goodlux_server', 'goodlux-cloudrun-server.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class SmokeTest(unittest.TestCase):
    def test_health(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), module.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen(f'http://127.0.0.1:{server.server_port}/healthz', timeout=3) as r:
                self.assertEqual(r.status, 200)
                self.assertEqual(json.load(r)['status'], 'ok')
        finally:
            server.shutdown()
            server.server_close()

if __name__ == '__main__':
    unittest.main()
