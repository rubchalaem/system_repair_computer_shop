import flet as ft
import requests
import tkinter as tk
from tkinter import filedialog

API_BASE = "http://127.0.0.1:8000"

BG      = "#0A0A0A"
SURFACE = "#161616"
ACCENT  = "#2DD4BF"
DIM     = "#9CA3AF"
DANGER  = "#FB7185"

def api(method, path, body=None, params=None, files=None):
    try:
        url = f"{API_BASE}{path}"
        if   method == "GET":    r = requests.get(url, params=params, timeout=5)
        elif method == "POST":
            if files:            r = requests.post(url, files=files, timeout=10)
            else:                r = requests.post(url, json=body, timeout=5)
        elif method == "PUT":    r = requests.put(url, json=body, timeout=5)
        elif method == "DELETE": r = requests.delete(url, timeout=5)
        return r.status_code, ({} if method == "DELETE" else r.json())
    except Exception as e:
        print("API error:", e)
        return 0, {}

def main(page: ft.Page):
    page.title   = "RepairShop"
    page.bgcolor = BG
    page.padding = 0
    page.window_width  = 420
    page.window_height = 880

    s = {"id": None}  # session

    # ── Pill Button ──────────────────────────────────────────────────
    def pill(label, on_click, bg=ACCENT, fg=BG):
        return ft.Container(
            content=ft.Text(label, weight="bold", color=fg, size=15),
            bgcolor=bg, border_radius=14, height=52,
            alignment=ft.Alignment(0, 0),
            on_click=on_click, ink=True
        )

    # ── Navigate ────────────────────────────────────────────────────
    def go(view):
        page.controls.clear()
        page.add(
            ft.Container(expand=True, bgcolor="#050505",
                         content=ft.Row(
                             [ft.Container(content=view, width=400, bgcolor=BG,
                                           border_radius=30,
                                           clip_behavior=ft.ClipBehavior.ANTI_ALIAS)],
                             alignment=ft.MainAxisAlignment.CENTER,
                             vertical_alignment=ft.CrossAxisAlignment.CENTER,
                             expand=True
                         ))
        )
        page.update()

    # ── LOGIN ────────────────────────────────────────────────────────
    def login():
        u = ft.TextField(label="Username", bgcolor=SURFACE, border_color="#333")
        p = ft.TextField(label="Password", bgcolor=SURFACE, border_color="#333", password=True)
        err = ft.Text("", color=DANGER, size=13)

        def submit(_):
            code, data = api("POST", "/login", {"username": u.value, "password": p.value})
            if code == 200:
                s["id"] = data["user_id"]
                tickets()
            else:
                err.value = "Wrong username or password"
                page.update()

        go(ft.Container(padding=28, content=ft.Column([
            ft.Container(height=60),
            ft.Text("REPAIR HUB", size=40, weight="bold", color="#fff"),
            ft.Text("System Repair Equipment", size=13, color=DIM),
            ft.Container(height=48),
            u, p, err,
            ft.Container(height=16),
            pill("SIGN IN", submit),
            ft.Container(height=40),
        ], spacing=12)))

    # ── TICKET LIST ──────────────────────────────────────────────────
    def tickets():
        rows = []
        code, data = api("GET", "/repairs", params={"user_id": s["id"]})
        if code == 200:
            for r in data:
                clr = ACCENT if r["status"]=="completed" else "#FFD700" if r["status"]=="repairing" else DIM
                cam = ft.Icon(ft.Icons.IMAGE, color=ACCENT, size=13) if r["image_path"] else ft.Container(width=0)
                rows.append(ft.Container(
                    bgcolor=SURFACE, border_radius=14, padding=18, ink=True,
                    on_click=lambda _, rid=r["id"]: detail(rid),
                    content=ft.Row([
                        ft.Column([
                            ft.Row([ft.Text(r["device_name"], weight="600", size=15), cam], spacing=6),
                            ft.Text(r["status"].upper(), size=10, color=clr, weight="bold"),
                        ], expand=True, spacing=3),
                        ft.Icon(ft.Icons.CHEVRON_RIGHT, size=16, color=DIM)
                    ])
                ))

        go(ft.Column([
            ft.AppBar(title=ft.Text("Dashboard"), bgcolor=BG,
                      actions=[ft.IconButton(ft.Icons.LOGOUT, on_click=lambda _: login())]),
            ft.Container(
                expand=True, padding=20,
                content=ft.ListView(controls=rows, spacing=12, expand=True)
            ),
            ft.Container(
                padding=ft.padding.only(right=20, bottom=20),
                alignment=ft.Alignment(1, 1),
                content=ft.FloatingActionButton(
                    icon=ft.Icon(ft.Icons.ADD, color=BG),
                    bgcolor=ACCENT, on_click=lambda _: add()
                )
            )
        ], expand=True))

    # ── ADD TICKET ───────────────────────────────────────────────────
    def add():
        dev  = ft.TextField(label="Device Name",    bgcolor=SURFACE, border_color="#333")
        prob = ft.TextField(label="Problem Details", bgcolor=SURFACE, border_color="#333",
                            multiline=True, min_lines=3)
        # state เก็บ path ของรูปที่เลือก
        photo_state = {"path": None}
        photo_label = ft.Text("No photo selected", color=DIM, size=12)

        def open_file_picker(_):
            # เปิดหน้าต่างเลือกไฟล์แบบ Native ของ Windows
            root = tk.Tk()
            root.withdraw()
            root.wm_attributes("-topmost", True)  # โผล่อยู่บนแอป
            path = filedialog.askopenfilename(
                title="Select Device Photo",
                filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp *.webp"), ("All files", "*.*")]
            )
            root.destroy()
            if path:
                photo_state["path"] = path
                fname = path.replace("\\", "/").split("/")[-1]
                photo_label.value = f"✅ {fname}"
                photo_label.color = ACCENT
                page.update()

        photo_btn = ft.Container(
            bgcolor=SURFACE, border_radius=12, padding=18,
            border=ft.Border(ft.BorderSide(1,"#333"), ft.BorderSide(1,"#333"), ft.BorderSide(1,"#333"), ft.BorderSide(1,"#333")),
            on_click=open_file_picker, ink=True,
            content=ft.Row([
                ft.Icon(ft.Icons.ADD_A_PHOTO, color=ACCENT, size=22),
                ft.Column([
                    ft.Text("📷 Capture / Select Photo", weight="bold", size=14),
                    photo_label
                ], spacing=2)
            ])
        )

        def submit(_):
            if not dev.value:
                dev.error_text = "Required"
                page.update(); return

            img_name = None
            raw = photo_state["path"]
            if raw:
                try:
                    with open(raw, "rb") as f:
                        fname = raw.replace("\\", "/").split("/")[-1]
                        code2, res = api("POST", "/upload-photo", files={"file": (fname, f)})
                        if code2 == 200:
                            img_name = res["filename"]
                except Exception as e:
                    print("Upload err:", e)

            api("POST", "/repairs", {
                "user_id": s["id"], "device_name": dev.value,
                "problem": prob.value, "image_path": img_name
            })
            tickets()

        go(ft.Column([
            ft.AppBar(title=ft.Text("New Ticket"), bgcolor=BG,
                      leading=ft.IconButton(ft.Icons.CLOSE, on_click=lambda _: tickets())),
            ft.Container(padding=20, content=ft.Column([
                dev, prob, photo_btn,
                ft.Container(height=10),
                pill("SUBMIT ORDER", submit),
            ], spacing=18, expand=True))
        ], expand=True))

    # ── DETAIL ───────────────────────────────────────────────────────
    def detail(rid):
        code, r = api("GET", f"/repairs/{rid}")
        if code != 200: return

        dd = ft.Dropdown(
            label="Status", value=r["status"], bgcolor=SURFACE,
            options=[
                ft.dropdown.Option("waiting_parts", "⏳ Waiting Parts"),
                ft.dropdown.Option("repairing",     "🔧 Repairing"),
                ft.dropdown.Option("completed",     "✅ Completed"),
            ]
        )

        def save(_):
            api("PUT", f"/repairs/{rid}", {"status": dd.value})
            tickets()

        def delete(_):
            api("DELETE", f"/repairs/{rid}")
            tickets()

        photo = (
            ft.Image(src=f"{API_BASE}/uploads/{r['image_path']}",
                     width=400, height=200, fit="cover", border_radius=12)
            if r["image_path"] else
            ft.Container(bgcolor=SURFACE, border_radius=12, height=70,
                         content=ft.Row([ft.Icon(ft.Icons.HIDE_IMAGE, color=DIM),
                                         ft.Text("No photo", color=DIM)],
                                        alignment=ft.MainAxisAlignment.CENTER))
        )

        go(ft.Column([
            ft.AppBar(title=ft.Text("Ticket Details"), bgcolor=BG,
                      leading=ft.IconButton(ft.Icons.ARROW_BACK, on_click=lambda _: tickets())),
            ft.Container(padding=20, content=ft.Column([
                photo,
                ft.Container(height=8),
                ft.Text(r["device_name"], size=24, weight="bold"),
                ft.Text(r["problem"], color=DIM),
                ft.Divider(color="#333", height=28),
                dd,
                ft.Container(height=6),
                pill("SAVE CHANGES", save),
                ft.Container(height=4),
                pill("DELETE TICKET", delete, bg=DANGER, fg="#ffffff"),
            ], spacing=12))
        ], expand=True, scroll="auto"))

    login()

if __name__ == "__main__":
    ft.app(target=main)