"""Geocoding gratis lewat Nominatim (OpenStreetMap) + pemeriksaan koneksi internet."""
import json
import socket
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "SIG-UMKM/1.0 (aplikasi desktop pemetaan UMKM Kisaran)"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"


class GeocodingError(Exception):
    """Kesalahan geocoding dengan pesan ramah pengguna."""


def is_online(timeout: float = 2.5) -> bool:
    """Cek koneksi internet dengan membuka koneksi TCP ke server OpenStreetMap."""
    for host in ("nominatim.openstreetmap.org", "tile.openstreetmap.org"):
        try:
            with socket.create_connection((host, 443), timeout=timeout):
                return True
        except OSError:
            continue
    return False


def geocode(query: str, limit: int = 5) -> list[dict]:
    """Cari koordinat dari alamat/nama tempat.

    Hasil diprioritaskan di sekitar Kisaran (viewbox), tetapi tidak dibatasi (bounded=0).
    Mengembalikan list dict: {"nama": str, "lat": float, "lon": float}.
    """
    query = (query or "").strip()
    if not query:
        raise GeocodingError("Teks pencarian kosong.")
    params = {
        "q": query,
        "format": "jsonv2",
        "limit": limit,
        "countrycodes": "id",
        "viewbox": "99.2,3.3,100.1,2.6",  # kiri,atas,kanan,bawah (lon,lat)
        "bounded": 0,
    }
    req = urllib.request.Request(
        f"{NOMINATIM_URL}?{urllib.parse.urlencode(params)}",
        headers={"User-Agent": USER_AGENT, "Accept-Language": "id"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise GeocodingError(f"Layanan geocoding menolak permintaan (HTTP {exc.code}).") from exc
    except (urllib.error.URLError, socket.timeout, TimeoutError, OSError) as exc:
        raise GeocodingError(
            "Tidak dapat terhubung ke layanan geocoding. Periksa koneksi internet, "
            "atau isi koordinat secara manual."
        ) from exc
    except ValueError as exc:
        raise GeocodingError("Respons layanan geocoding tidak dapat dibaca.") from exc

    results = []
    for item in data:
        try:
            results.append(
                {"nama": item.get("display_name", "(tanpa nama)"),
                 "lat": float(item["lat"]), "lon": float(item["lon"])}
            )
        except (KeyError, TypeError, ValueError):
            continue
    return results


def geocode_first_match(queries: list[str]) -> list[dict]:
    """Coba beberapa variasi kueri (rinci -> umum); pakai yang pertama berhasil."""
    last_error = None
    seen = set()
    for q in queries:
        q = q.strip()
        if not q or q in seen:
            continue
        seen.add(q)
        try:
            found = geocode(q)
        except GeocodingError as exc:
            last_error = exc
            break  # masalah koneksi: tidak perlu mencoba variasi lain
        if found:
            return found
    if last_error:
        raise last_error
    return []
