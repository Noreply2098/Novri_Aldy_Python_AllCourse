import sys, unittest, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import EXPORT_DIR
from modules.map_service import MapServer


class MapServerTest(unittest.TestCase):
    def test_serves_over_http(self):
        EXPORT_DIR.mkdir(exist_ok=True)
        f = EXPORT_DIR / "_uji_server.html"
        f.write_text("<p>halo</p>", encoding="utf-8")
        try:
            url = MapServer.url_for(f.name)
            self.assertTrue(url.startswith("http://127.0.0.1:"))
            self.assertIn("halo", urllib.request.urlopen(url, timeout=5).read().decode())
        finally:
            f.unlink()


if __name__ == "__main__":
    unittest.main()
