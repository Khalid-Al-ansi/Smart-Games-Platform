import tkinter as tk
import random
from q_agent import QLearningAgent


class HighwayGameFrame(tk.Frame):
    """
    القيادة الذاتية الذكية (Autonomous Highway AI)
    يدعم وضع الذكاء فقط + وضع التحدي (أنت ضد الذكاء 1v1) بملء الشاشة.
    """

    def __init__(self, master, on_back):
        super().__init__(master, bg="#070B14")
        self.on_back = on_back
        self.running = True
        self.paused = False
        self.vs_mode = True  # True: أنت ضد الذكاء (1v1) | False: الذكاء فقط

        # أبعاد ساحة اللعب (كبيرة وواضحة)
        self.lanes = 3
        self.ai_lane = 1
        self.human_lane = 1
        self.obstacles_ai = []
        self.obstacles_hu = []
        self.road_offset = 0

        self.ai_score = 0
        self.ai_best = 0
        self.hu_score = 0
        self.hu_best = 0
        self.episode_reward = 0.0
        self.steps = 0

        self.agent = QLearningAgent(
            n_actions=3, alpha=0.22, gamma=0.92,
            epsilon=1.0, epsilon_decay=0.985, epsilon_min=0.02
        )

        self._build_ui()
        self._bind_keys()
        self.reset_ai_env()
        self.reset_hu_env()
        self._game_loop()

    def _build_ui(self):
        # شريط علوي نحيف للأزرار الصغيرة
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
            top, text="", bg="#111827", fg="#E2E8F0",
            font=("Consolas", 10, "bold")
        )
        self.lbl_stats.pack(side="right", padx=10)

        # ساحة اللعبة (تملأ الشاشة بالكامل)
        self.canvas = tk.Canvas(
            self, bg="#0B1120", highlightthickness=2, highlightbackground="#06B6D4"
        )
        self.canvas.pack(fill="both", expand=True, padx=8, pady=2)

        # شريط سفلي نحيف للمعاملات ومنحنى التعلم المصغر
        bot = tk.Frame(self, bg="#111827", height=44)
        bot.pack(fill="x", padx=8, pady=(2, 6))

        tk.Label(bot, text="تحكمك: الأسهم ⬅️ ➡️ أو A / D", bg="#111827", fg="#38BDF8", font=("Segoe UI", 9, "bold")).pack(side="right", padx=10)

        self.chart = tk.Canvas(bot, width=180, height=32, bg="#070B14", highlightthickness=1, highlightbackground="#334155")
        self.chart.pack(side="right", padx=8, pady=4)

        tk.Label(bot, text="Alpha:", bg="#111827", fg="#94A3B8", font=("Segoe UI", 9)).pack(side="left", padx=(10, 2))
        self.alpha_scale = tk.Scale(
            bot, from_=0.05, to=0.80, resolution=0.05, orient="horizontal", length=95,
            bg="#111827", fg="#FBBF24", troughcolor="#070B14", highlightthickness=0, showvalue=True,
            font=("Segoe UI", 8), command=self._update_params
        )
        self.alpha_scale.set(self.agent.alpha)
        self.alpha_scale.pack(side="left", padx=4)

        tk.Label(bot, text="Gamma:", bg="#111827", fg="#94A3B8", font=("Segoe UI", 9)).pack(side="left", padx=(8, 2))
        self.gamma_scale = tk.Scale(
            bot, from_=0.50, to=0.99, resolution=0.01, orient="horizontal", length=95,
            bg="#111827", fg="#FBBF24", troughcolor="#070B14", highlightthickness=0, showvalue=True,
            font=("Segoe UI", 8), command=self._update_params
        )
        self.gamma_scale.set(self.agent.gamma)
        self.gamma_scale.pack(side="left", padx=4)

    def _bind_keys(self):
        self.master.bind("<Left>", lambda e: self._move_human(-1))
        self.master.bind("<Right>", lambda e: self._move_human(1))
        self.master.bind("a", lambda e: self._move_human(-1))
        self.master.bind("d", lambda e: self._move_human(1))
        self.master.bind("A", lambda e: self._move_human(-1))
        self.master.bind("D", lambda e: self._move_human(1))

    def _unbind_keys(self):
        for k in ("<Left>", "<Right>", "a", "d", "A", "D"):
            self.master.unbind(k)

    def _move_human(self, delta):
        if self.vs_mode and not self.paused:
            self.human_lane = max(0, min(self.lanes - 1, self.human_lane + delta))

    def toggle_mode(self):
        self.vs_mode = not self.vs_mode
        if self.vs_mode:
            self.btn_mode.config(text="⚔️ النمط: أنت ضد الذكاء (1v1)", bg="#7C3AED")
            self.reset_hu_env()
        else:
            self.btn_mode.config(text="🤖 النمط: الذكاء فقط", bg="#059669")

    def _update_params(self, _=None):
        self.agent.alpha = float(self.alpha_scale.get())
        self.agent.gamma = float(self.gamma_scale.get())

    def _spawn_wave(self, target_list):
        blocked = random.sample([0, 1, 2], k=random.choice([1, 2]))
        for lane in blocked:
            target_list.append([lane, -60.0, 13.0, False])
        safe = [l for l in [0, 1, 2] if l not in blocked]
        if safe and random.random() < 0.45:
            target_list.append([random.choice(safe), -60.0, 13.0, True])

    def reset_ai_env(self):
        self.ai_lane = 1
        self.obstacles_ai = []
        self.ai_score = 0
        self.episode_reward = 0.0
        self.steps = 0
        self._spawn_wave(self.obstacles_ai)

    def reset_hu_env(self):
        self.human_lane = 1
        self.obstacles_hu = []
        self.hu_score = 0
        self._spawn_wave(self.obstacles_hu)

    def _get_state(self):
        danger = [0, 0, 0]
        for lane, y, _, is_fuel in self.obstacles_ai:
            if not is_fuel and 170 <= y <= 480:
                lvl = 2 if y >= 310 else 1
                if lvl > danger[lane]:
                    danger[lane] = lvl
        return (self.ai_lane, danger[0], danger[1], danger[2])

    def _step_ai(self, action):
        if action == 1 and self.ai_lane > 0:
            self.ai_lane -= 1
        elif action == 2 and self.ai_lane < 2:
            self.ai_lane += 1

        self.steps += 1
        reward = 1.0
        done = False
        py = 430

        rem = []
        for o in self.obstacles_ai:
            o[1] += o[2]
            lane, y, _, is_fuel = o
            if lane == self.ai_lane and (py - 44 <= y <= py + 44):
                if is_fuel:
                    reward += 15.0
                    self.ai_score += 5
                    continue
                else:
                    reward = -50.0
                    done = True
            if y < 560:
                rem.append(o)
            elif not is_fuel:
                self.ai_score += 1
        self.obstacles_ai = rem

        if not self.obstacles_ai or min(o[1] for o in self.obstacles_ai) > 195:
            self._spawn_wave(self.obstacles_ai)
        if self.ai_score > self.ai_best:
            self.ai_best = self.ai_score
        return self._get_state(), reward, done

    def _step_human(self):
        py = 430
        crashed = False
        rem = []
        for o in self.obstacles_hu:
            o[1] += o[2]
            lane, y, _, is_fuel = o
            if lane == self.human_lane and (py - 44 <= y <= py + 44):
                if is_fuel:
                    self.hu_score += 5
                    continue
                else:
                    crashed = True
            if y < 560:
                rem.append(o)
            elif not is_fuel:
                self.hu_score += 1
        self.obstacles_hu = rem
        if crashed:
            self.reset_hu_env()
            return
        if not self.obstacles_hu or min(o[1] for o in self.obstacles_hu) > 195:
            self._spawn_wave(self.obstacles_hu)
        if self.hu_score > self.hu_best:
            self.hu_best = self.hu_score

    def fast_train(self, episodes=250):
        for _ in range(episodes):
            self.reset_ai_env()
            s = self._get_state()
            tot = 0.0
            for _ in range(300):
                a = self.agent.choose_action(s, training=True)
                ns, r, done = self._step_ai(a)
                self.agent.learn(s, a, r, ns, done)
                s = ns
                tot += r
                if done:
                    break
            self.agent.end_episode(tot)
        self.reset_ai_env()
        self._draw_chart()
        self._update_stats()

    def toggle_pause(self):
        self.paused = not self.paused
        self.btn_pause.config(text="▶ استئناف" if self.paused else "⏸ إيقاف")

    def reset_ai(self):
        self.agent.reset()
        self.ai_best = 0
        self.hu_best = 0
        self.reset_ai_env()
        self.reset_hu_env()
        self._draw_chart()
        self._update_stats()

    def _game_loop(self):
        if not self.running:
            return
        if not self.paused:
            self.road_offset = (self.road_offset + 14) % 44
            s = self._get_state()
            a = self.agent.choose_action(s, training=True)
            ns, r, done = self._step_ai(a)
            self.agent.learn(s, a, r, ns, done)
            self.episode_reward += r
            if done or self.steps >= 400:
                self.agent.end_episode(self.episode_reward)
                self.reset_ai_env()
                self._draw_chart()

            if self.vs_mode:
                self._step_human()

            self._draw()
            self._update_stats()
        self.after(40, self._game_loop)

    def _draw_car(self, cx, cy, body_col, glow_col, is_enemy=False):
        # إطارات السيارة
        self.canvas.create_rectangle(cx - 27, cy - 26, cx - 21, cy - 10, fill="#020617", outline="")
        self.canvas.create_rectangle(cx + 21, cy - 26, cx + 27, cy - 10, fill="#020617", outline="")
        self.canvas.create_rectangle(cx - 27, cy + 10, cx - 21, cy + 26, fill="#020617", outline="")
        self.canvas.create_rectangle(cx + 21, cy + 10, cx + 27, cy + 26, fill="#020617", outline="")
        # جسم السيارة
        self.canvas.create_rectangle(cx - 23, cy - 35, cx + 23, cy + 35, fill=body_col, outline=glow_col, width=2)
        # الزجاج الأمامي والخلفي
        self.canvas.create_rectangle(cx - 16, cy - 16, cx + 16, cy + 10, fill="#082F49" if not is_enemy else "#4C0519", outline=glow_col, width=1)
        # مصابيح
        if not is_enemy:
            self.canvas.create_oval(cx - 18, cy - 37, cx - 10, cy - 30, fill="#FEF08A", outline="")
            self.canvas.create_oval(cx + 10, cy - 37, cx + 18, cy - 30, fill="#FEF08A", outline="")
        else:
            self.canvas.create_oval(cx - 18, cy + 30, cx - 10, cy + 37, fill="#FCA5A5", outline="")
            self.canvas.create_oval(cx + 10, cy + 30, cx + 18, cy + 37, fill="#FCA5A5", outline="")

    def _draw_road(self, x1, x2, h, lane_pos, obstacles, title, car_col, car_glow):
        road_w = x2 - x1
        lw = road_w / 3
        scale_y = h / 520.0

        self.canvas.create_rectangle(x1, 0, x2, h, fill="#0F172A", outline="#1E293B", width=3)
        # خطوط المسارات
        for i in range(1, 3):
            lx = x1 + i * lw
            for y in range(-44, h + 44, 44):
                self.canvas.create_line(lx, y + self.road_offset, lx, y + self.road_offset + 22, fill="#334155", width=3)

        # عنوان المسار
        self.canvas.create_rectangle(x1 + 12, 10, x2 - 12, 42, fill="#070B14", outline=car_col, width=1)
        self.canvas.create_text((x1 + x2) / 2, 26, text=title, fill=car_glow, font=("Segoe UI", 11, "bold"))

        # العوائق والوقود
        for lane, y, _, is_fuel in obstacles:
            cx = x1 + lane * lw + lw / 2
            cy = y * scale_y
            if is_fuel:
                self.canvas.create_oval(cx - 15, cy - 15, cx + 15, cy + 15, fill="#FBBF24", outline="#FEF08A", width=2)
                self.canvas.create_text(cx, cy, text="⚡", fill="#070B14", font=("Segoe UI", 11, "bold"))
            else:
                self._draw_car(cx, cy, "#E11D48", "#FDA4AF", is_enemy=True)

        # سيارة اللاعب / الذكاء
        px = x1 + lane_pos * lw + lw / 2
        py = 430 * scale_y
        self._draw_car(px, py, car_col, car_glow, is_enemy=False)

    def _draw(self):
        self.canvas.delete("all")
        w = max(self.canvas.winfo_width(), 900)
        h = max(self.canvas.winfo_height(), 520)

        if self.vs_mode:
            gap = 28
            rw = min(430, (w - gap - 40) // 2)
            start_x = (w - (rw * 2 + gap)) // 2
            # طريق اللاعب (يسار)
            self._draw_road(
                start_x, start_x + rw, h, self.human_lane, self.obstacles_hu,
                f"👤 أنت (الأسهم) | النقاط: {self.hu_score} (أعلى: {self.hu_best})",
                "#06B6D4", "#A5F3FC"
            )
            # طريق الذكاء الاصطناعي (يمين)
            rx = start_x + rw + gap
            self._draw_road(
                rx, rx + rw, h, self.ai_lane, self.obstacles_ai,
                f"🤖 الذكاء الاصطناعي | النقاط: {self.ai_score} (أعلى: {self.ai_best})",
                "#F59E0B", "#FEF08A"
            )
        else:
            rw = min(560, w - 80)
            sx = (w - rw) // 2
            self._draw_road(
                sx, sx + rw, h, self.ai_lane, self.obstacles_ai,
                f"🤖 الذكاء الاصطناعي (Q-Learning) | النقاط: {self.ai_score} (أعلى: {self.ai_best})",
                "#06B6D4", "#A5F3FC"
            )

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
        self.chart.create_line(*pts, fill="#38BDF8", width=2, smooth=True)

    def _handle_back(self):
        self.running = False
        self._unbind_keys()
        self.on_back()