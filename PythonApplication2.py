import tkinter as tk
from tkinter import messagebox
from game_highway import HighwayGameFrame
from game_drone import DroneGameFrame
from game_pong import PongGameFrame


class RLGamesHubApp(tk.Tk):
    """
    منصة الألعاب الذكية بالتعلم المعزز (RL Games Hub)
    بايثون صافي بدون أي مكتبات خارجية - يعمل فوراً بملء الشاشة.
    إعداد الطالب: خالد يوسف سعد العنسي | GitHub: Khalid-Al-ansi
    """

    def __init__(self):
        super().__init__()
        self.title("RL Games Hub | خالد يوسف سعد العنسي")
        self.geometry("1020x680")
        self.minsize(960, 640)
        self.configure(bg="#070B14")
        try:
            self.state("zoomed")
        except tk.TclError:
            pass

        self.current_frame = None
        self.show_dashboard()

    def _switch_frame(self, new_frame):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = new_frame
        self.current_frame.pack(fill="both", expand=True)

    def show_dashboard(self):
        dash = tk.Frame(self, bg="#070B14")
        self._switch_frame(dash)

        self.canvas = tk.Canvas(dash, bg="#070B14", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.hovered = None
        self.hitboxes = []

        self.canvas.bind("<Configure>", lambda e: self._render())
        self.canvas.bind("<Motion>", self._on_move)
        self.canvas.bind("<Button-1>", self._on_click)
        self.after(50, self._render)

    def _round_rect(self, x1, y1, x2, y2, r=18, **kw):
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1
        ]
        return self.canvas.create_polygon(pts, smooth=True, **kw)

    def _render(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 960)
        h = max(self.canvas.winfo_height(), 640)
        self.hitboxes = []

        # شبكة خلفية هادئة
        for x in range(0, w, 64):
            self.canvas.create_line(x, 0, x, h, fill="#0D1426")
        for y in range(0, h, 64):
            self.canvas.create_line(0, y, w, y, fill="#0D1426")

        # الترويسة (Header)
        pad = 28
        self._round_rect(pad + 5, 23, w - pad + 5, 128, r=20, fill="#03050A", outline="")
        self._round_rect(pad, 18, w - pad, 123, r=20, fill="#111827", outline="#FBBF24", width=2)

        # شعار KA
        lx, ly = pad + 52, 70
        self.canvas.create_oval(lx - 30, ly - 30, lx + 30, ly + 30, fill="#1F2937", outline="#FBBF24", width=3)
        self.canvas.create_text(lx, ly, text="KA", fill="#FDE047", font=("Segoe UI", 17, "bold"))

        # شارة GitHub
        self._round_rect(pad + 98, 50, pad + 308, 90, r=10, fill="#070B14", outline="#06B6D4", width=1)
        self.canvas.create_text(pad + 203, 70, text="GitHub: Khalid-Al-ansi", fill="#22D3EE", font=("Consolas", 11, "bold"))

        # العنوان واسم الطالب
        rx = w - pad - 24
        self.canvas.create_text(rx, 48, text="منصة الألعاب الذكية بالتعلم المعزز", anchor="e", fill="#FDE047", font=("Segoe UI", 19, "bold"))
        self.canvas.create_text(rx, 88, text="إعداد الطالب: خالد يوسف سعد العنسي   |   Q-Learning AI Engine", anchor="e", fill="#E2E8F0", font=("Segoe UI", 11, "bold"))

        # عنوان القسم
        self.canvas.create_text(w - 34, 155, text="اختر لعبة لبدء التدريب والمحاكاة:", anchor="e", fill="#F8FAFC", font=("Segoe UI", 13, "bold"))

        # بطاقات الألعاب الثلاث
        games = [
            {
                "id": "highway",
                "title": "القيادة الذاتية الذكية",
                "sub": "Autonomous Highway AI",
                "desc": "سيارة ذكية تتعلم تفادي العوائق وجمع الوقود الذهبي على طريق سريع مع نمط تحدي 1 ضد 1.",
                "accent": "#06B6D4",
                "cmd": lambda: self._switch_frame(HighwayGameFrame(self, self.show_dashboard)),
            },
            {
                "id": "drone",
                "title": "الطائرة المسيرة الذكية",
                "sub": "Smart Drone AI",
                "desc": "درون بفيزياء جاذبية حقيقية يتعلم توقيت الطيران عبر بوابات الليزر مع نمط تحدي 1 ضد 1.",
                "accent": "#10B981",
                "cmd": lambda: self._switch_frame(DroneGameFrame(self, self.show_dashboard)),
            },
            {
                "id": "pong",
                "title": "تحدي البونغ النيون",
                "sub": "AI Neon Pong",
                "desc": "مضرب ذكي يتعلم صد الكرة وتوقع مسارها مع إمكانية تحدّيه بالماوس أو التدريب الذاتي.",
                "accent": "#A855F7",
                "cmd": lambda: self._switch_frame(PongGameFrame(self, self.show_dashboard)),
            },
        ]

        gap = 24
        cw = (w - 68 - gap * 2) / 3
        top_y, bot_y = 180, h - 88

        for i, g in enumerate(games):
            hov = (self.hovered == g["id"])
            lift = -8 if hov else 0
            x1 = 34 + i * (cw + gap)
            x2 = x1 + cw
            y1 = top_y + lift
            y2 = bot_y + lift
            cx = (x1 + x2) / 2

            # ظل البطاقة
            self._round_rect(x1 + 6, y1 + (14 if hov else 8), x2 + 6, y2 + (14 if hov else 8), r=20, fill="#020408", outline="")
            # جسم البطاقة
            self._round_rect(x1, y1, x2, y2, r=20, fill="#162033" if hov else "#111827", outline=g["accent"], width=3 if hov else 2)

            # دائرة الأيقونة
            iy = y1 + 78
            self.canvas.create_oval(cx - 46, iy - 46, cx + 46, iy + 46, fill="#070B14", outline=g["accent"], width=2)
            self._draw_icon(g["id"], cx, iy)

            # النصوص
            self.canvas.create_text(cx, y1 + 154, text=g["title"], fill="#FFFFFF", font=("Segoe UI", 14, "bold"))
            self.canvas.create_text(cx, y1 + 180, text=g["sub"], fill=g["accent"], font=("Segoe UI", 10, "bold"))
            self.canvas.create_text(cx, y1 + 232, text=g["desc"], fill="#94A3B8", font=("Segoe UI", 10), width=cw - 36, justify="center")

            # زر التشغيل ثلاثي الأبعاد
            bx1, by1, bx2, by2 = x1 + 24, y2 - 64, x2 - 24, y2 - 20
            self._round_rect(bx1, by1 + 4, bx2, by2 + 4, r=12, fill="#92400E", outline="")
            self._round_rect(bx1, by1, bx2, by2, r=12, fill="#FDE047" if hov else "#FBBF24", outline="")
            self.canvas.create_text(cx, (by1 + by2) / 2, text="▶  تشغيل المحاكاة", fill="#070B14", font=("Segoe UI", 11, "bold"))

            self.hitboxes.append((g["id"], x1, y1, x2, y2, g["cmd"]))

        # زر شرح الخوارزمية أسفل اليمين
        fx2, fy2 = w - 34, h - 22
        fx1, fy1 = fx2 - 240, fy2 - 42
        ihov = (self.hovered == "info")
        self._round_rect(fx1, fy1, fx2, fy2, r=12, fill="#1F2937" if ihov else "#111827", outline="#FBBF24", width=2)
        self.canvas.create_text((fx1 + fx2) / 2, (fy1 + fy2) / 2, text="📘 شرح خوارزمية Q-Learning", fill="#FDE047", font=("Segoe UI", 10, "bold"))
        self.hitboxes.append(("info", fx1, fy1, fx2, fy2, self._show_info))

        # نص أسفل اليسار
        self.canvas.create_text(34, h - 42, text="Pure Python • Zero External Dependencies • Project #38", anchor="w", fill="#64748B", font=("Segoe UI", 9, "bold"))

    def _draw_icon(self, kind, cx, cy):
        if kind == "highway":
            self._round_rect(cx - 18, cy - 26, cx + 18, cy + 26, r=8, fill="#06B6D4", outline="#A5F3FC", width=2)
            self.canvas.create_rectangle(cx - 11, cy - 12, cx + 11, cy + 8, fill="#082F49", outline="")
            self.canvas.create_oval(cx - 13, cy - 28, cx - 7, cy - 22, fill="#FDE047", outline="")
            self.canvas.create_oval(cx + 7, cy - 28, cx + 13, cy - 22, fill="#FDE047", outline="")
        elif kind == "drone":
            self.canvas.create_line(cx - 28, cy - 12, cx + 28, cy - 12, fill="#FBBF24", width=4)
            self.canvas.create_oval(cx - 20, cy - 6, cx + 20, cy + 16, fill="#10B981", outline="#A7F3D0", width=2)
            self.canvas.create_oval(cx - 5, cy, cx + 5, cy + 10, fill="#FDE047", outline="")
        else:
            self.canvas.create_rectangle(cx - 28, cy - 18, cx + 28, cy + 18, fill="#0B1120", outline="#A855F7", width=2)
            self.canvas.create_rectangle(cx - 22, cy - 12, cx - 17, cy + 8, fill="#06B6D4", outline="")
            self.canvas.create_rectangle(cx + 17, cy - 8, cx + 22, cy + 12, fill="#FBBF24", outline="")
            self.canvas.create_oval(cx - 5, cy - 5, cx + 5, cy + 5, fill="#E879F9", outline="#FFFFFF")

    def _on_move(self, e):
        found = None
        for cid, x1, y1, x2, y2, _ in self.hitboxes:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                found = cid
                break
        if found != self.hovered:
            self.hovered = found
            self.canvas.config(cursor="hand2" if found else "")
            self._render()

    def _on_click(self, e):
        for _, x1, y1, x2, y2, cmd in self.hitboxes:
            if x1 <= e.x <= x2 and y1 <= e.y <= y2:
                cmd()
                break

    def _show_info(self):
        info = (
            "آلية عمل خوارزمية التعلم المعزز (Q-Learning):\n\n"
            "1. الوكيل (Agent): يراقب الحالة الحالية للبيئة (State).\n"
            "2. الفعل (Action): يختار حركة عبر سياسة Epsilon-Greedy.\n"
            "3. المكافأة (Reward): مكافأة موجبة عند النجاح وعقوبة سالبة عند الاصطدام.\n"
            "4. تحديث جدول Q-Table باستخدام معادلة بلمان:\n"
            "   Q(s,a) ← Q(s,a) + α [ r + γ · max Q(s',a') − Q(s,a) ]\n\n"
            "• Alpha (α): معدل التعلم.\n"
            "• Gamma (γ): عامل الخصم.\n"
            "• Epsilon (ε): نسبة الاستكشاف وتتناقص تدريجياً مع الخبرة."
        )
        messagebox.showinfo("شرح خوارزمية Q-Learning", info)


if __name__ == "__main__":
    app = RLGamesHubApp()
    app.mainloop()