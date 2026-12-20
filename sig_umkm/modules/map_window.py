"""Jendela peta mandiri (dijalankan sebagai proses terpisah oleh MapLauncher).

pywebview membutuhkan main-thread sendiri, sehingga tidak bisa dijalankan
bersamaan dengan loop Tkinter di proses yang sama. Jika pywebview/WebView2
tidak tersedia, peta dibuka di browser bawaan sebagai cadangan.

Pemakaian manual:  python modules/map_window.py <url atau file.html> [judul]
"""
import sys
import webbrowser
from pathlib import Path


def main() -> int:
    if len(sys.argv) < 2:
        print("Pemakaian: map_window.py <url atau file.html> [judul]")
        return 1
    arg = sys.argv[1]
    url = arg if arg.startswith(("http://", "https://")) else Path(arg).resolve().as_uri()
    title = sys.argv[2] if len(sys.argv) > 2 else "Peta Persebaran UMKM"
    try:
        import webview

        webview.create_window(title, url=url, width=1200, height=780, min_size=(800, 500))
        webview.start()
    except Exception:  # noqa: BLE001 - apa pun masalahnya, pakai browser
        webbrowser.open(url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
