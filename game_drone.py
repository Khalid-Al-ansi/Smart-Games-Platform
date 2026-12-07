import tkinter as tk
import random
from q_agent import QLearningAgent


class DroneGameFrame(tk.Frame):
    """
    الطائرة المسيرة الذكية (Smart Drone AI)
    يدعم وضع الذكاء فقط + وضع التحدي (أنت ضد الذكاء 1v1) في ساحة ملء الشاشة.
    """

    def __init__(self, master, on_back):
        super().__init__(master, bg="#070B14")
        self.on_back = on_back
        self.running = True
        self.paused = False
        self.vs_mode = True  # True: أنت ضد الذكاء (Space أو ماوس) | False: الذكاء فقط

        self.ai_y = 260.0
        self.ai_vel = 0.0
        self.hu_y = 260.0
        self.hu_vel = 0.0
        self.hu_alive = True

        self.gravity = 1.05
        self.thrust = -9.2
        self.gate_w = 56
        self.gate_gap = 145
        self.gate_speed = 6.5
        self.gates = []

        self.ai_score = 0
        self.ai_best = 0
        self.hu_score = 0
        self.hu_best = 0
        self.episode_reward = 0.0
        self.steps = 0

        self.agent = QLearningAgent(
            n_actions=2, alpha=0.25, gamma=0.95,
            epsilon=1.0, epsilon_decay=0.985, epsilon_min=0.01
        )

        self._build_ui()
        self._bind_keys()
        self.reset_env()
        self._game_loop()

    def _build_ui(self):
        top = tk.Frame(self, bg="#111827", height=46)
        top.pack(fill="x", padx=8, pady=(6, 4))

        tk.Button(
            top, text="⟵ رجوع", command=self._handle_back,
            bg="#1F2937", fg="#FDE047", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, pady=4, cursor="hand2"
        ).pack(side="left", padx=4, pady=6)

        self.btn_mode = tk.Button(
            top, text="⚔️ النمط: أنت ضد الذكاء (1v1)", command=self.toggle_mode,
            bg="#7C3AED", fg="#FFFFFF", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, pady=4, cursor="hand2"
        )
        self.btn_mode.pack(side="left", padx=4, pady=6)

        tk.Button(
            top, text="⚡ تدريب (300)", command=lambda: self.fast_train(300),
            bg="#FBBF24", fg="#070B14", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, pady=4, cursor="hand2"
        ).pack(side="left", padx=4, pady=6)

        self.btn_pause = tk.Button(
            top, text="⏸ إيقاف", command=self.toggle_pause,
            bg="#2563EB", fg="#FFFFFF", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, pady=4, cursor="hand2"
        )
        self.btn_pause.pack(side="left", padx=4, pady=6)

        tk.Button(
            top, text="🔄 تصفير", command=self.reset_ai,
            bg="#DC2626", fg="#FFFFFF", font=("Segoe UI", 9, "bold"),
            relief="flat", padx=10, pady=4, cursor="hand2"
        ).pack(side="left", padx=4, pady=6)

        self.lbl_stats = tk.Label(
            top, text="", bg="#111827", fg="#E2E8F0", font=("Consolas", 10, "bold")
        )
        self.lbl_stats.pack(side="right", padx=10)

        # ساحة الطيران بملء الشاشة
        self.canvas = tk.Canvas(
            self, bg="#090F1E", highlightthickness=2, highlightbackground="#10B981"
        )
        self.canvas.pack(fill="both", expand=True, padx=8, pady=2)
        self.canvas.bind("<Button-1>", lambda e: self._human_jump())

        # شريط سفلي نحيف
        bot = tk.Frame(self, bg="#111827", height=44)
        bot.pack(fill="x", padx=8, pady=(2, 6))

        tk.Label(bot, text="تحكمك (الدرون الأزرق): زر المسافة Space أو كليك بالماوس", bg="#111827", fg="#38BDF8", font=("Segoe UI", 9, "bold")).pack(side="right", padx=10)

        self.chart = tk.Canvas(bot, width=180, height=32, bg="#070B14", highlightthickness=1, highlightbackground="#334155")
        self.chart.pack(side="right", padx=8, pady=4)

        tk.Label(bot, text="Alpha:", bg="#111827", fg="#94A3B8", font=("Segoe UI", 9)).pack(side="left", padx=(10, 2))
        self.alpha_scale = tk.Scale(
            bot, from_=0.05, to=0.80, resolution=0.05, orient="horizontal", length=95,
            bg="#111827", fg="#FBBF24", troughcolor="#070B14", highlightthickness=0,
            font=("Segoe UI", 8), command=self._update_params
        )
        self.alpha_scale.set(self.agent.alpha)
        self.alpha_scale.pack(side="left", padx=4)

        tk.Label(bot, text="Gamma:", bg="#111827", fg="#94A3B8", font=("Segoe UI", 9)).pack(side="left", padx=(8, 2))
        self.gamma_scale = tk.Scale(
            bot, from_=0.50, to=0.99, resolution=0.01, orient="horizontal", length=95,
            bg="#111827", fg="#FBBF24", troughcolor="#070B14", highlightthickness=0,
            font=("Segoe UI", 8), command=self._update_params
        )
        self.gamma_scale.set(self.agent.gamma)
        self.gamma_scale.pack(side="left", padx=4)

    def _bind_keys(self):
        self.master.bind("<space>", lambda e: self._human_jump())
        self.master.bind("<Up>", lambda e: self._human_jump())

    def _unbind_keys(self):
        self.master.unbind("<space>")
        self.master.unbind("<Up>")

    def _human_jump(self):
        if self.vs_mode and not self.paused:
            if not self.hu_alive:
                self.hu_alive = True
                self.hu_y = 260.0
                self.hu_score = 0
            self.hu_vel = self.thrust

    def toggle_mode(self):
        self.vs_mode = not self.vs_mode
        if self.vs_mode:
            self.btn_mode.config(text="⚔️ النمط: أنت ضد الذكاء (1v1)", bg="#7C3AED")
            self.hu_alive = True
            self.hu_y = 260.0
            self.hu_vel = 0.0
        else:
            self.btn_mode.config(text="🤖 النمط: الذكاء فقط", bg="#059669")

    def _update_params(self, _=None):
        self.agent.alpha = float(self.alpha_scale.get())
        self.agent.gamma = float(self.gamma_scale.get())

    def reset_env(self):
        self.ai_y = 260.0
        self.ai_vel = 0.0
        self.hu_y = 260.0
        self.hu_vel = 0.0
        self.hu_alive = True
        self.gates = []
        self.ai_score = 0
        self.hu_score = 0
        self.episode_reward = 0.0
        self.steps = 0
        self._spawn_gate(520)
        self._spawn_gate(820)

    def _spawn_gate(self, x_pos):
        gap_y = random.randint(120, 400)
        self.gates.append([float(x_pos), float(gap_y), False, False])

    def _next_gate(self):
        for g in self.gates:
            if g[0] + self.gate_w > 130:
                return g
        return self.gates[0]

    def _get_state(self):
        g = self._next_gate()
        dy = max(-6, min(6, int((g[1] - self.ai_y) // 35)))
        dx = max(0, min(5, int((g[0] - 150) // 65)))
        vb = 1 if self.ai_vel > 2 else (-1 if self.ai_vel < -2 else 0)
        return (dy, dx, vb)

    def _step(self, action, train_only=False):
        if action == 1:
            self.ai_vel = self.thrust
        else:
            self.ai_vel += self.gravity
        self.ai_vel = max(-11.0, min(11.0, self.ai_vel))
        self.ai_y += self.ai_vel
        self.steps += 1

        if self.vs_mode and not train_only and self.hu_alive:
            self.hu_vel = max(-11.0, min(11.0, self.hu_vel + self.gravity))
            self.hu_y += self.hu_vel
            if self.hu_y < 18 or self.hu_y > 502:
                self.hu_alive = False

        reward = 0.5
        done = False
        if self.ai_y < 18 or self.ai_y > 502:
            return self._get_state(), -50.0, True

        for g in self.gates:
            g[0] -= self.gate_speed
            gx, gy, ai_pass, hu_pass = g
            # تصادم الذكاء الاصطناعي
            if 150 + 16 > gx and 150 - 16 < gx + self.gate_w:
                if self.ai_y - 12 < gy - self.gate_gap / 2 or self.ai_y + 12 > gy + self.gate_gap / 2:
                    reward = -50.0
                    done = True
            if not ai_pass and gx + self.gate_w < 150:
                g[2] = True
                self.ai_score += 1
                reward += 20.0

            # تصادم اللاعب
            if self.vs_mode and not train_only and self.hu_alive:
                if 230 + 16 > gx and 230 - 16 < gx + self.gate_w:
                    if self.hu_y - 12 < gy - self.gate_gap / 2 or self.hu_y + 12 > gy + self.gate_gap / 2:
                        self.hu_alive = False
                if not hu_pass and gx + self.gate_w < 230:
                    g[3] = True
                    self.hu_score += 1
                    if self.hu_score > self.hu_best:
                        self.hu_best = self.hu_score

        self.gates = [g for g in self.gates if g[0] + self.gate_w > -20]
        if len(self.gates) < 3:
            last_x = max(g[0] for g in self.gates) if self.gates else 600
            self._spawn_gate(max(760, last_x + 290))

        if self.ai_score > self.ai_best:
            self.ai_best = self.ai_score
        return self._get_state(), reward, done

    def fast_train(self, episodes=300):
        for _ in range(episodes):
            self.reset_env()
            s = self._get_state()
            tot = 0.0
            for _ in range(450):
                a = self.agent.choose_action(s, training=True)
                ns, r, done = self._step(a, train_only=True)
                self.agent.learn(s, a, r, ns, done)
                s = ns
                tot += r
                if done:
                    break
            self.agent.end_episode(tot)
        self.reset_env()
        self._draw_chart()
        self._update_stats()

    def toggle_pause(self):
        self.paused = not self.paused
        self.btn_pause.config(text="▶ استئناف" if self.paused else "⏸ إيقاف")

    def reset_ai(self):
        self.agent.reset()
        self.ai_best = 0
        self.hu_best = 0
        self.reset_env()
        self._draw_chart()
        self._update_stats()

    def _game_loop(self):
        if not self.running:
            return
        if not self.paused:
            s = self._get_state()
            a = self.agent.choose_action(s, training=True)
            ns, r, done = self._step(a)
            self.agent.learn(s, a, r, ns, done)
            self.episode_reward += r
            if done or self.steps >= 700:
                self.agent.end_episode(self.episode_reward)
                self.reset_env()
                self._draw_chart()
            self._draw()
            self._update_stats()
        self.after(30, self._game_loop)

    def _draw_drone(self, x, y, body_col, glow_col, label):
        # مراوح الدرون
        self.canvas.create_line(x - 26, y - 12, x + 26, y - 12, fill="#FBBF24", width=3)
        self.canvas.create_oval(x - 32, y - 16, x - 14, y - 8, fill="#1E293B", outline=glow_col, width=1)
        self.canvas.create_oval(x + 14, y - 16, x + 32, y - 8, fill="#1E293B", outline=glow_col, width=1)
        # جسم الدرون
        self.canvas.create_oval(x - 18, y - 11, x + 18, y + 11, fill=body_col, outline=glow_col, width=2)
        self.canvas.create_oval(x + 3, y - 4, x + 11, y + 4, fill="#FEF08A", outline="")
        self.canvas.create_text(x, y - 24, text=label, fill=glow_col, font=("Segoe UI", 9, "bold"))

    def _draw(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 900)
        h = max(self.canvas.winfo_height(), 520)
        sx = w / 900.0
        sy = h / 520.0

        # شبكة خلفية
        for gx in range(0, w, 60):
            self.canvas.create_line(gx, 0, gx, h, fill="#111C33")
        for gy in range(0, h, 60):
            self.canvas.create_line(0, gy, w, gy, fill="#111C33")

        # بوابات الليزر
        for gx, gy, _, _ in self.gates:
            x1 = gx * sx
            x2 = (gx + self.gate_w) * sx
            top_h = (gy - self.gate_gap / 2) * sy
            bot_y = (gy + self.gate_gap / 2) * sy
            self.canvas.create_rectangle(x1, 0, x2, top_h, fill="#BE123C", outline="#FDA4AF", width=2)
            self.canvas.create_rectangle(x1, bot_y, x2, h, fill="#BE123C", outline="#FDA4AF", width=2)

        # درون الذكاء الاصطناعي
        self._draw_drone(150 * sx, self.ai_y * sy, "#10B981", "#A7F3D0", f"🤖 AI ({self.ai_score})")

        # درون اللاعب (في وضع 1v1)
        if self.vs_mode:
            if self.hu_alive:
                self._draw_drone(230 * sx, self.hu_y * sy, "#06B6D4", "#A5F3FC", f"👤 أنت ({self.hu_score})")
            else:
                self.canvas.create_text(
                    w / 2, 34, text="اضغط Space أو كليك للعودة للسباق ضد الذكاء!",
                    fill="#38BDF8", font=("Segoe UI", 12, "bold")
                )

    def _update_stats(self):
        self.lbl_stats.config(
            text=f"AI أعلى: {self.ai_best} | أنت أعلى: {self.hu_best} | جولات: {self.agent.episodes} | Eps: {self.agent.epsilon:.2f}"
        )

    def _draw_chart(self):
        self.chart.delete("all")
        d = self.agent.reward_history
        if len(d) < 2:
            return
        w, h = 180, 32
        mn, mx = min(d), max(d)
        span = max(mx - mn, 1.0)
        pts = []
        for i, v in enumerate(d):
            x = 4 + (i / (len(d) - 1)) * (w - 8)
            y = h - 4 - ((v - mn) / span) * (h - 8)
            pts.extend([x, y])
        self.chart.create_line(*pts, fill="#34D399", width=2, smooth=True)

    def _handle_back(self):
        self.running = False
        self._unbind_keys()
        self.on_back()