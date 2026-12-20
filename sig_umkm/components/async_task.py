"""Menjalankan pekerjaan lambat (jaringan) di thread agar GUI tidak membeku.

Hasil dikirim kembali lewat antrean yang dibaca di thread Tkinter (aman thread).
"""
import queue
import threading
import tkinter as tk


def run_async(widget, func, callback, error_callback=None, poll_ms: int = 100) -> None:
    results: queue.Queue = queue.Queue()

    def worker():
        try:
            results.put((True, func()))
        except Exception as exc:  # noqa: BLE001 - diteruskan ke error_callback
            results.put((False, exc))

    threading.Thread(target=worker, daemon=True).start()

    def poll():
        try:
            ok, value = results.get_nowait()
        except queue.Empty:
            try:
                widget.after(poll_ms, poll)
            except tk.TclError:
                pass  # widget sudah ditutup
            return
        try:
            if not widget.winfo_exists():
                return
        except tk.TclError:
            return
        if ok:
            callback(value)
        elif error_callback:
            error_callback(value)

    try:
        widget.after(poll_ms, poll)
    except tk.TclError:
        pass
