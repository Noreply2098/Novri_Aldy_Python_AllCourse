"""Uji asap GUI TANPA jendela asli: Tkinter/CustomTkinter diganti stub.

Membangun semua halaman, menjalankan refresh() dengan database nyata, serta
memanggil handler utama. Tujuannya menangkap NameError/AttributeError/salah argumen
pada kode GUI di mesin tanpa layar. BUKAN pengganti uji manual di Windows.
Jalankan:  python tests/smoke_gui_stub.py
"""
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class W:
    """Widget palsu: menerima apa saja."""
    def __init__(self, *a, **k): self._kw = k
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return lambda *a, **k: W()
    def get(self, *a, **k): return ""
    def winfo_exists(self): return True
    def winfo_toplevel(self): return self
    def nametowidget(self, n): return self
    def get_children(self, *a): return []
    def selection(self): return []
    def __iter__(self): return iter(())


class Var:
    def __init__(self, master=None, value=""): self.v = value
    def get(self): return self.v
    def set(self, v): self.v = v
    def trace_add(self, *a, **k): pass


def module(name, **attrs):
    m = types.ModuleType(name)
    m.__dict__.update(attrs)
    sys.modules[name] = m
    return m


ctk_names = ["CTk", "CTkFrame", "CTkLabel", "CTkButton", "CTkEntry", "CTkComboBox", "CTkScrollableFrame",
             "CTkScrollbar", "CTkTextbox", "CTkToplevel", "CTkCheckBox", "CTkRadioButton", "CTkFont"]
module("customtkinter", StringVar=Var, set_appearance_mode=lambda m: None,
       set_default_color_theme=lambda m: None, **{n: W for n in ctk_names})
tk = module("tkinter", TclError=type("TclError", (Exception,), {}), BooleanVar=Var, IntVar=Var, StringVar=Var)
tk.ttk = module("tkinter.ttk", Treeview=W, Style=W)
tk.messagebox = module("tkinter.messagebox", askyesno=lambda *a, **k: True, showerror=lambda *a, **k: print("  [showerror]", a[:2]),
                       showinfo=lambda *a, **k: print("  [showinfo]", a[:2]))
tk.filedialog = module("tkinter.filedialog", asksaveasfilename=lambda **k: "")
module("matplotlib.backends.backend_tkagg", FigureCanvasTkAgg=W)

from database import Database  # noqa: E402
from database.repositories import (KategoriRepository, StatsRepository, UmkmRepository,  # noqa: E402
                                   UserRepository, WilayahRepository)
from modules import demo_data  # noqa: E402
from modules.auth_service import AuthService  # noqa: E402
from modules.context import AppContext  # noqa: E402
from modules.map_service import MapService  # noqa: E402


def make_ctx(tmp):
    db = Database(Path(tmp) / "smoke.db"); db.initialize()
    users, kat = UserRepository(db), KategoriRepository(db)
    ctx = AppContext(db=db, users=users, kategori=kat, wilayah=WilayahRepository(db), umkm=UmkmRepository(db),
                     stats=StatsRepository(db), auth=AuthService(users), map_service=MapService(kat))
    ctx.user = ctx.auth.login("admin", "admin123")
    return ctx


with tempfile.TemporaryDirectory() as tmp:
    ctx = make_ctx(tmp)
    demo_data.load_demo(ctx)
    import app as app_module  # noqa: E402
    from modules.auth import ChangePasswordDialog, LoginFrame  # noqa: E402
    from modules.umkm_dialogs import UmkmDetailDialog, UmkmFormDialog, open_umkm_form  # noqa: E402
    from modules.kategori_page import KategoriDialog  # noqa: E402
    from modules.wilayah_page import WilayahDialog  # noqa: E402

    root = W()
    for role_user in (ctx.user, {**ctx.user, "role": "operator"}):
        ctx.user = role_user
        view = app_module.MainView(root, ctx, lambda: None)
        for key in app_module.PAGES:
            view.navigate(key)
        print(f"MainView OK untuk role {role_user['role']}: {sorted(view.pages)}")
    ctx.user = ctx.auth.login("admin", "admin123")

    LoginFrame(root, ctx.auth, lambda u: None)
    ChangePasswordDialog(root, ctx)
    row = ctx.umkm.search()[0]
    UmkmFormDialog(root, ctx, None, None)
    UmkmFormDialog(root, ctx, row, None)
    open_umkm_form(root, ctx, row, None)
    UmkmDetailDialog(root, ctx, row)
    KategoriDialog(root, ctx, ctx.kategori.all()[0], None)
    WilayahDialog(root, ctx, ctx.wilayah.all()[0], None)
    # handler dasar halaman
    pages = view.pages
    pages["umkm"]._reset(); pages["umkm"].load()
    pages["peta"]._reset(); pages["peta"]._load()
    pages["laporan"]._load()
    pages["dashboard"]._load_demo(); pages["dashboard"]._delete_demo(); pages["dashboard"].refresh()
    print("SMOKE TEST SELESAI TANPA EXCEPTION")
