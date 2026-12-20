"""Pembuatan peta Folium dari data database dan peluncuran jendela peta."""
import functools
import html
import http.server
import importlib.util
import logging
import os
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

from config import EXPORT_DIR, MAP_CENTER, MAP_ZOOM, MARKER_COLORS, WILAYAH_NAMA
from modules.geocoding_service import is_online

log = logging.getLogger(__name__)
MAP_FILE = EXPORT_DIR / "peta_umkm.html"
MAP_WINDOW_SCRIPT = Path(__file__).with_name("map_window.py")
_ICON_COLORS = set(MARKER_COLORS)


def _e(value) -> str:
    return html.escape("" if value is None else str(value))


def _popup_html(r: dict) -> str:
    demo = (
        "<div style='color:#B91C1C;font-weight:bold;margin-bottom:4px'>DATA DEMO</div>"
        if r.get("is_demo") else ""
    )
    color = MARKER_COLORS.get(r.get("warna"), "#2563EB")
    lokasi = r.get("kecamatan") or ""
    if r.get("kelurahan"):
        lokasi = f"{r['kelurahan']}, {lokasi}"
    rows = [
        ("Pemilik", r.get("nama_pemilik")),
        ("Alamat", r.get("alamat")),
        ("Wilayah", lokasi),
        ("Telepon", r.get("nomor_telepon")),
        ("Berdiri", r.get("tahun_berdiri")),
        ("Koordinat", f"{r['latitude']:.6f}, {r['longitude']:.6f}"),
    ]
    body = "".join(
        f"<tr><td style='color:#64748B;padding-right:8px;vertical-align:top'>{k}</td>"
        f"<td>{_e(v)}</td></tr>"
        for k, v in rows if v not in (None, "")
    )
    desc = (
        f"<p style='margin:6px 0 0;color:#475569'>{_e(r['deskripsi'])}</p>"
        if r.get("deskripsi") else ""
    )
    return (
        "<div style=\"font-family:Segoe UI,Arial,sans-serif;font-size:13px;min-width:220px\">"
        f"{demo}<div style='font-size:15px;font-weight:bold;color:#172B4D'>{_e(r['nama_usaha'])}</div>"
        f"<span style='background:{color};color:#fff;border-radius:10px;padding:1px 8px;"
        f"font-size:11px'>{_e(r.get('kategori'))}</span>"
        f"<table style='margin-top:6px'>{body}</table>{desc}</div>"
    )


def build_offline_html(rows: list[dict], reason: str) -> str:
    """Halaman cadangan bila peta tidak bisa dimuat (tanpa internet / folium tidak ada)."""
    def _coord(r):
        if r.get("latitude") is None or r.get("longitude") is None:
            return ""
        return "%.6f, %.6f" % (r["latitude"], r["longitude"])

    body = "".join(
        "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
        % (_e(r["nama_usaha"]), _e(r.get("kategori")), _e(r.get("kecamatan")), _e(_coord(r)))
        for r in rows
    ) or "<tr><td colspan='4'>Tidak ada data.</td></tr>"
    return f"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>Peta UMKM (mode offline)</title>
<style>body{{font-family:Segoe UI,Arial,sans-serif;background:#F4F6F9;color:#263238;margin:24px}}
.box{{background:#FEF3C7;border:1px solid #F59E0B;border-radius:8px;padding:12px 16px;margin-bottom:16px}}
table{{border-collapse:collapse;width:100%;background:#fff}}th,td{{border:1px solid #E2E8F0;padding:8px;text-align:left}}
th{{background:#172B4D;color:#fff}}</style></head><body>
<h2>Peta Persebaran UMKM - {_e(WILAYAH_NAMA)}</h2>
<div class="box"><b>Peta interaktif tidak dapat ditampilkan.</b> {_e(reason)}<br>
Sambungkan internet lalu tekan kembali tombol <i>Tampilkan Peta</i>. Daftar lokasi tetap tersedia di bawah ini.</div>
<table><tr><th>Nama Usaha</th><th>Kategori</th><th>Kecamatan</th><th>Koordinat (lat, lon)</th></tr>{body}</table>
</body></html>"""


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # tanpa log ke konsol
        pass


class MapServer:
    """Server HTTP lokal (127.0.0.1) untuk folder exports/.

    Peta harus dibuka lewat http://, bukan file://: server tile OpenStreetMap menolak (403)
    permintaan tanpa Referer, dan halaman file:// tidak mengirim Referer.
    """
    _server = None

    @classmethod
    def url_for(cls, filename: str) -> str:
        if cls._server is None:
            handler = functools.partial(_QuietHandler, directory=str(EXPORT_DIR))
            cls._server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
            threading.Thread(target=cls._server.serve_forever, daemon=True).start()
        port = cls._server.server_address[1]
        return f"http://127.0.0.1:{port}/{filename}?t={int(time.time())}"


class MapLauncher:
    """Membuka file HTML peta di jendela pywebview (proses terpisah) atau browser."""

    def __init__(self):
        self._proc = None

    def close(self):
        if self._proc and self._proc.poll() is None:
            try:
                self._proc.terminate()
            except OSError:
                pass
        self._proc = None

    def open(self, html_path: Path, browser: bool = False, title: str = "Peta Persebaran UMKM") -> str:
        self.close()
        uri = MapServer.url_for(Path(html_path).name)
        if browser or importlib.util.find_spec("webview") is None:
            webbrowser.open(uri)
            return "browser"
        kwargs = {}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        self._proc = subprocess.Popen(
            [sys.executable, str(MAP_WINDOW_SCRIPT), uri, title], **kwargs
        )
        return "webview"


class MapService:
    def __init__(self, kategori_repo):
        self.kategori_repo = kategori_repo
        self.launcher = MapLauncher()

    # ---------- pembuatan HTML ----------
    def build(self, rows: list[dict], online: bool, fit: bool = False, center=None,
              zoom=None, temp_marker=None, path: Path = MAP_FILE) -> Path:
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        path = Path(path)
        if not online:
            path.write_text(
                build_offline_html(rows, "Tidak ada koneksi internet (peta memerlukan tile OpenStreetMap)."),
                encoding="utf-8",
            )
            return path
        try:
            import folium
            from folium import plugins
        except ImportError:
            path.write_text(
                build_offline_html(rows, "Library folium belum terpasang (jalankan: pip install folium)."),
                encoding="utf-8",
            )
            return path

        m = folium.Map(location=list(center or MAP_CENTER), zoom_start=zoom or MAP_ZOOM,
                       control_scale=True, tiles="OpenStreetMap")
        # Peta dasar cadangan bila tile OpenStreetMap sedang diblokir/lambat.
        folium.TileLayer(
            tiles="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png",
            attr="&copy; OpenStreetMap contributors &copy; CARTO", subdomains="abcd",
            name="CARTO Positron (cadangan)", show=False,
        ).add_to(m)
        kategori_rows = [dict(k) for k in self.kategori_repo.all()]
        groups, counts = {}, {}
        for k in kategori_rows:
            hexc = MARKER_COLORS.get(k["warna"], "#2563EB")
            fg = folium.FeatureGroup(
                name=f"<span style='color:{hexc}'>&#9679;</span> {_e(k['nama'])}", show=True
            )
            fg.add_to(m)
            groups[k["id"]], counts[k["id"]] = fg, 0

        points = []
        for r in rows:
            if r.get("latitude") is None or r.get("longitude") is None:
                continue
            warna = r.get("warna") if r.get("warna") in _ICON_COLORS else "blue"
            marker = folium.Marker(
                location=[r["latitude"], r["longitude"]],
                popup=folium.Popup(_popup_html(r), max_width=340),
                tooltip=r["nama_usaha"],
                icon=folium.Icon(color=warna, icon="info-sign"),
            )
            marker.add_to(groups.get(r["kategori_id"], m))
            counts[r["kategori_id"]] = counts.get(r["kategori_id"], 0) + 1
            points.append([r["latitude"], r["longitude"]])

        if temp_marker:
            folium.Marker(
                location=[temp_marker["lat"], temp_marker["lon"]],
                popup=folium.Popup(_e(temp_marker.get("nama", "Hasil pencarian")), max_width=300),
                tooltip="Hasil pencarian lokasi",
                icon=folium.Icon(color="black", icon="search"),
            ).add_to(m)

        if fit and points and not center:
            m.fit_bounds(points, padding=(40, 40), max_zoom=17)

        legend_items = "".join(
            f"<div><span style='display:inline-block;width:11px;height:11px;border-radius:50%;"
            f"background:{MARKER_COLORS.get(k['warna'], '#2563EB')};margin-right:6px'></span>"
            f"{_e(k['nama'])} ({counts.get(k['id'], 0)})</div>"
            for k in kategori_rows
        )
        legend = (
            "<div style=\"position:fixed;bottom:24px;left:12px;z-index:9999;background:#fff;"
            "padding:10px 14px;border-radius:8px;box-shadow:0 1px 6px rgba(0,0,0,.3);"
            "font:12px Segoe UI,Arial,sans-serif;color:#263238\">"
            f"<b>Kategori</b> &middot; {len(points)} lokasi{legend_items and '<br>'}{legend_items}</div>"
        )
        m.get_root().html.add_child(folium.Element(legend))
        folium.LayerControl(collapsed=True, position="topright").add_to(m)
        plugins.Fullscreen(position="topleft").add_to(m)
        plugins.Geocoder(collapsed=True, position="topleft", add_marker=True).add_to(m)
        m.save(str(path))
        return path

    # ---------- penampilan (async agar GUI tidak membeku) ----------
    def show(self, widget, rows, fit=False, center=None, zoom=None, temp_marker=None,
             browser=False, on_done=None):
        from tkinter import messagebox

        from components.async_task import run_async

        rows = [dict(r) for r in rows]

        def done(online):
            try:
                path = self.build(rows, bool(online), fit=fit, center=center, zoom=zoom,
                                  temp_marker=temp_marker)
                mode = self.launcher.open(path, browser=browser)
            except Exception as exc:  # noqa: BLE001 - tampilkan ke pengguna
                log.exception("Gagal menampilkan peta")
                messagebox.showerror("Peta", f"Peta gagal ditampilkan:\n{exc}")
                return
            if on_done:
                on_done(bool(online), mode)

        run_async(widget, is_online, done, error_callback=lambda _e: done(False))

    def close(self):
        self.launcher.close()
