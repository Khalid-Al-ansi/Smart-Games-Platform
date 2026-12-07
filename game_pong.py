import tkinter as tk
import random
from q_agent import QLearningAgent


class PongGameFrame(tk.Frame):
    """
    تحدي البونغ النيون (AI Neon Pong) بملء الشاشة
    يدعم اللعب بالماوس ضد الذكاء الاصطناعي أو وضع التدريب الذاتي.
    """

    def __init__(self, master, on_back):
        super().__init__(master, bg="#070B14")
        self.on_back = on_back
        self.running = True
        self.paused = False
        self.human_mode = True

        self.logic_w = 900.0
        self.logic_h = 520.0
        self.paddle_h = 92.0
        self.left_y = 260.0
        self.right_y = 260.0

        self.ball_x = 450.0
        self.ball_y = 260.0
        self.ball_vx = 9.0
        self.ball_vy = 5.0

        self.p_score = 0
        self.ai_score = 0
        self.episode_reward = 0.0
        self.steps = 0

        self.agent = QLearningAgent(
            n_actions=3, alpha=0.25, gamma=0.92,
            epsilon=1.0, epsilon_decay=0.985, epsilon_min=0.02
        )

        self._build_ui()
        self.reset_ball()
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
            top, text="⚡ تدريب (250)", command=lambda: self.fast_train(250),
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

        # ملعب البونغ بملء الشاشة
        self.canvas = tk.Canvas(
            self, bg="#090F1E", highlightthickness=2, highlightbackground="#A855F7", cursor="none"
        )
        self.canvas.pack(fill="both", expand=True, padx=8, pady=2)
        self.canvas.bind("<Motion>", self._on_mouse)

        bot = tk.Frame(self, bg="#111827", height=44)
        bot.pack(fill="x", padx=8, pady=(2, 6))

        tk.Label(bot, text="تحكمك: حرّك الماوس داخل الملعب للتحكم بالمضرب الأزرق", bg="#111827", fg="#38BDF8", font=("Segoe UI", 9, "bold")).pack(side="right", padx=10)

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

    def _on_mouse(self, e):
        if self.human_mode:
            h = max(self.canvas.winfo_height(), 1)
            ly = (e.y / h) * self.logic_h
            self.left_y = max(self.paddle_h / 2, min(self.logic_h - self.paddle_h / 2, ly))

    def toggle_mode(self):
        self.human_mode = not self.human_mode
        if self.human_mode:
            self.btn_mode.config(text="⚔️ النمط: أنت ضد الذكاء (1v1)", bg="#7C3AED")
        else:
            self.btn_mode.config(text="🤖 النمط: تدريب ذاتي", bg="#059669")

    def _update_params(self, _=None):
        self.agent.alpha = float(self.alpha_scale.get())
        self.agent.gamma = float(self.gamma_scale.get())

    def reset_ball(self):
        self.ball_x = self.logic_w / 2
        self.ball_y = random.randint(100, 420)
        self.ball_vx = random.choice([-9.0, 9.0])
        self.ball_vy = random.choice([-5.5, -4.0, 4.0, 5.5])
        self.episode_reward = 0.0
        self.steps = 0

    def _get_state(self):
        diff = max(-5, min(5, int((self.ball_y - self.right_y) // 35)))
        return (diff, 1 if self.ball_vy > 0 else -1, 1 if self.ball_vx > 0 else -1)

    def _step(self, action, auto_left=False):
        hh = self.paddle_h / 2
        if action == 1:
            self.right_y = max(hh, self.right_y - 11.5)
        elif action == 2:
            self.right_y = min(self.logic_h - hh, self.right_y + 11.5)

        if auto_left or not self.human_mode:
            if self.left_y < self.ball_y - 10:
                self.left_y = min(self.logic_h - hh, self.left_y + 10.0)
            elif self.left_y > self.ball_y + 10:
                self.left_y = max(hh, self.left_y - 10.0)

        self.ball_x += self.ball_vx
        self.ball_y += self.ball_vy
        self.steps += 1

        if self.ball_y < 10:
            self.ball_y = 10
            self.ball_vy = abs(self.ball_vy)
        elif self.ball_y > self.logic_h - 10:
            self.ball_y = self.logic_h - 10
            self.ball_vy = -abs(self.ball_vy)

        reward = 0.25 if abs(self.right_y - self.ball_y) < hh else -0.05
        done = False

        if self.ball_x < 42 and self.ball_vx < 0 and abs(self.ball_y - self.left_y) <= hh + 12:
            self.ball_vx = abs(self.ball_vx)
            self.ball_vy = max(-8.0, min(8.0, self.ball_vy + random.uniform(-1.5, 1.5)))

        if self.ball_x > self.logic_w - 42 and self.ball_vx > 0 and abs(self.ball_y - self.right_y) <= hh + 12:
            self.ball_vx = -abs(self.ball_vx)
            self.ball_vy = max(-8.0, min(8.0, self.ball_vy + random.uniform(-1.5, 1.5)))
            reward += 20.0

        if self.ball_x < 0:
            if not auto_left:
                self.ai_score += 1
            reward += 15.0
            done = True
        elif self.ball_x > self.logic_w:
            if not auto_left:
                self.p_score += 1
            reward = -30.0
            done = True

        return self._get_state(), reward, done

    def fast_train(self, episodes=250):
        for _ in range(episodes):
            self.reset_ball()
            s = self._get_state()
            tot = 0.0
            for _ in range(350):
                a = self.agent.choose_action(s, training=True)
                ns, r, done = self._step(a, auto_left=True)
                self.agent.learn(s, a, r, ns, done)
                s = ns
                tot += r
                if done:
                    break
            self.agent.end_episode(tot)
        self.reset_ball()
        self._draw_chart()
        self._update_stats()

    def toggle_pause(self):
        self.paused = not self.paused
        self.btn_pause.config(text="▶ استئناف" if self.paused else "⏸ إيقاف")

    def reset_ai(self):
        self.agent.reset()
        self.p_score = 0
        self.ai_score = 0
        self.reset_ball()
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
            if done or self.steps >= 500:
                self.agent.end_episode(self.episode_reward)
                self.reset_ball()
                self._draw_chart()
            self._draw()
            self._update_stats()
        self.after(22, self._game_loop)

    def _draw(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 900)
        h = max(self.canvas.winfo_height(), 520)
        sx = w / self.logic_w
        sy = h / self.logic_h

        for y in range(12, h, 28):
            self.canvas.create_line(w / 2, y, w / 2, y + 14, fill="#1E293B", width=3)

        self.canvas.create_text(w / 2 - 80, 42, text=f"👤 {self.p_score}", fill="#38BDF8", font=("Segoe UI", 24, "bold"))
        self.canvas.create_text(w / 2 + 80, 42, text=f"{self.ai_score} 🤖", fill="#FBBF24", font=("Segoe UI", 24, "bold"))

        hh = (self.paddle_h / 2) * sy
        self.canvas.create_rectangle(20 * sx, self.left_y * sy - hh, 36 * sx, self.left_y * sy + hh, fill="#06B6D4", outline="#A5F3FC", width=2)
        self.canvas.create_rectangle(w - 36 * sx, self.right_y * sy - hh, w - 20 * sx, self.right_y * sy + hh, fill="#FBBF24", outline="#FEF08A", width=2)

        bx, by = self.ball_x * sx, self.ball_y * sy
        self.canvas.create_oval(bx - 10, by - 10, bx + 10, by + 10, fill="#E879F9", outline="#FFFFFF", width=2)

    def _update_stats(self):
        self.lbl_stats.config(
            text=f"جولات: {self.agent.episodes} | Eps: {self.agent.epsilon:.2f} | حالات: {len(self.agent.q_table)}"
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
        self.chart.create_line(*pts, fill="#C084FC", width=2, smooth=True)

    def _handle_back(self):
        self.running = False
        self.on_back()