import threading
import unittest
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from vulqora.__main__ import target, scan
from vulqora.lab import DemoHandler

class Redirect(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(302)
        self.send_header("Location", "http://example.invalid/")
        self.end_headers()

class ScannerTests(unittest.TestCase):
    def test_target_boundaries(self):
        for url in ("https://127.0.0.1", "http://example.com", "http://localhost",
                    "http://127.0.0.2", "http://127.0.0.1/foo", "http://127.0.0.1/?x=1",
                    "http://user@127.0.0.1", "http://127.0.0.1:65536", "http://127.0.0.1:0", "http://127.0.0.1/#test"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                target(url)
        self.assertEqual(target("http://127.0.0.1:8765")[1],8765)
        self.assertEqual(target("http://[::1]:8765")[0],"::1")
    def serve(self, handler):
        server=ThreadingHTTPServer(("127.0.0.1",0),handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        return server, f"http://127.0.0.1:{server.server_port}"
    def test_missing_and_hardened(self):
        server,url=self.serve(DemoHandler)
        server.hardened=False
        a=scan(url)
        self.assertEqual(len(a["findings"]),4)
        self.assertTrue(a["complete"])
        server.hardened=True
        b=scan(url)
        self.assertEqual(b["findings"],[])
        self.assertEqual(a["scope"],b["scope"])
        self.assertEqual(a["coverage"],b["coverage"])
    def test_redirect_rejected(self):
        _,url=self.serve(Redirect)
        with self.assertRaises(ValueError):
            scan(url)
if __name__=="__main__":
    unittest.main()
