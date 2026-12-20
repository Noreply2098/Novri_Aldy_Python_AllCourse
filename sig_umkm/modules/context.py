"""Objek konteks yang dibagikan ke semua halaman (hindari variabel global)."""
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class AppContext:
    db: Any
    users: Any
    kategori: Any
    wilayah: Any
    umkm: Any
    stats: Any
    auth: Any
    map_service: Any
    user: dict | None = None
    navigate: Callable[[str], None] = field(default=lambda key: None)

    @property
    def is_admin(self) -> bool:
        return bool(self.user and self.user.get("role") == "admin")
